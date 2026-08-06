import argparse
import os
import random
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

import psycopg2
import psycopg2.extras

WORKLOAD_SQL = """
INSERT INTO payment_txn (account_id, amount, txn_type, region_id)
VALUES (%s, %s, 'D', 1);

UPDATE account_lookup
SET balance = balance + %s
WHERE account_id = %s;
"""


def parse_args():
    parser = argparse.ArgumentParser(
        description='Run a concurrent PostgreSQL write workload like workload.sql.'
    )
    parser.add_argument('--host', default=os.getenv('PGHOST', 'flex.postgres.database.azure.com'))
    parser.add_argument('--port', default=os.getenv('PGPORT', '5432'))
    parser.add_argument('--user', default=os.getenv('PGUSER', 'REDACTED_USER'))
    parser.add_argument('--dbname', default=os.getenv('PGDATABASE', 'test_failover'))
    parser.add_argument('--password', default=os.getenv('PGPASSWORD'))
    parser.add_argument('--sslmode', default=os.getenv('PGSSLMODE', 'require'))
    parser.add_argument('--clients', type=int, default=4, help='Number of concurrent worker threads.')
    parser.add_argument('--time', type=int, default=60, help='Duration of the workload in seconds.')
    parser.add_argument('--progress', type=int, default=10, help='Progress interval in seconds.')
    parser.add_argument('--max-retries', type=int, default=0, help='Retry count for transient connection errors. 0 means retry until the workload ends.')
    parser.add_argument('--log-file', help='Optional file to append timestamped progress and results.')
    return parser.parse_args()


def build_conninfo(args):
    if not args.password:
        raise ValueError('Password is required. Set PGPASSWORD or pass --password.')
    return (
        f"host={args.host} port={args.port} user={args.user} dbname={args.dbname} "
        f"password={args.password} sslmode={args.sslmode}"
    )


def open_connection(conninfo):
    return psycopg2.connect(conninfo)


def execute_workload(conn):
    with conn.cursor() as cur:
        cur.execute('BEGIN')
        acct = random.randint(1, 1000000)
        amt = random.randint(1, 500)
        cur.execute(
            'INSERT INTO payment_txn (account_id, amount, txn_type, region_id) VALUES (%s, %s, %s, %s)',
            (acct, amt, 'D', 1),
        )
        cur.execute(
            'UPDATE account_lookup SET balance = balance + %s WHERE account_id = %s',
            (amt, acct),
        )
        cur.execute('COMMIT')


class Stats:
    def __init__(self):
        self.lock = threading.Lock()
        self.transactions = 0
        self.errors = 0
        self.duration = 0.0

    def record(self, elapsed, success=True):
        with self.lock:
            if success:
                self.transactions += 1
                self.duration += elapsed
            else:
                self.errors += 1


def log_line(log_file, message):
    timestamp = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime())
    line = f"{timestamp} {message}"
    print(line)
    if log_file:
        with open(log_file, 'a', encoding='utf-8') as fp:
            fp.write(line + '\n')


def worker(worker_id, conninfo, stop_at, stats, max_retries, log_file):
    conn = None
    recovering = False
    retries = 0
    try:
        log_line(log_file, f"worker {worker_id} starting")
        while True:
            try:
                conn = open_connection(conninfo)
                log_line(log_file, f"worker {worker_id} connected")
                break
            except Exception as exc:
                log_line(log_file, f"worker {worker_id} initial connect failed: {exc}")
                if max_retries > 0 and retries >= max_retries:
                    log_line(log_file, f"worker {worker_id} giving up on initial connect after {max_retries} retries")
                    return
                retries += 1
                time.sleep(1)
        while time.time() < stop_at:
            start = time.perf_counter()
            try:
                execute_workload(conn)
                stats.record(time.perf_counter() - start, success=True)
                if recovering:
                    log_line(log_file, f"worker {worker_id} recovered after {retries} retries")
                    recovering = False
                    retries = 0
            except psycopg2.OperationalError as exc:
                stats.record(0.0, success=False)
                log_line(log_file, f"worker {worker_id} OperationalError: {exc}")
                recovering = True
                if conn:
                    try:
                        conn.close()
                    except Exception:
                        pass
                retries = 0
                while (max_retries == 0 or retries < max_retries) and time.time() < stop_at:
                    try:
                        conn = open_connection(conninfo)
                        log_line(log_file, f"worker {worker_id} reconnected after {retries+1} retries")
                        recovering = False
                        retries = 0
                        break
                    except Exception as exc2:
                        retries += 1
                        log_line(log_file, f"worker {worker_id} reconnect attempt {retries} failed: {exc2}")
                        time.sleep(1)
                if max_retries > 0 and retries >= max_retries:
                    log_line(log_file, f"worker {worker_id} giving up after {max_retries} retries")
                    return
            except Exception as exc:
                stats.record(0.0, success=False)
                log_line(log_file, f"worker {worker_id} error: {exc}")
                conn.rollback()
    finally:
        if conn:
            conn.close()


def main():
    args = parse_args()
    conninfo = build_conninfo(args)
    stats = Stats()
    stop_at = time.time() + args.time

    log_line(args.log_file, 'Running workload with settings:')
    log_line(args.log_file, f'  host={args.host} port={args.port} user={args.user} dbname={args.dbname}')
    log_line(args.log_file, f'  clients={args.clients} duration={args.time}s sslmode={args.sslmode}')

    with ThreadPoolExecutor(max_workers=args.clients) as executor:
        futures = [executor.submit(worker, i, conninfo, stop_at, stats, args.max_retries, args.log_file) for i in range(args.clients)]
        last_report = time.time()
        try:
            while time.time() < stop_at:
                time.sleep(1)
                if time.time() - last_report >= args.progress:
                    with stats.lock:
                        message = (
                            f"progress tx={stats.transactions} errors={stats.errors} "
                            f"avg_latency={(stats.duration / stats.transactions if stats.transactions else 0):.3f}s"
                        )
                        log_line(args.log_file, message)
                    last_report = time.time()
        except KeyboardInterrupt:
            log_line(args.log_file, 'Interrupted, waiting for workers to stop...')
        finally:
            for future in futures:
                future.result()

    log_line(args.log_file, 'Workload complete')
    log_line(args.log_file, f"transactions={stats.transactions} errors={stats.errors}")
    if stats.transactions:
        log_line(args.log_file, f"average tx latency={stats.duration / stats.transactions:.3f}s")


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        sys.exit(1)
