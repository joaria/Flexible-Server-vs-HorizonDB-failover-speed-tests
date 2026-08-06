import psycopg2
import sys

FLEX_HOST = 'flex.postgres.database.azure.com'
FLEX_PORT = 5432
FLEX_USER = 'REDACTED_USER'
FLEX_PASSWORD = 'REDACTED_PASSWORD'
FLEX_DB = 'test_failover'
FLEX_SSLMODE = 'allow'

HORIZON_HOST = 'horizonjfap.bc5cc41d7408.eastus.horizondb.azure.com'
HORIZON_PORT = 5432
HORIZON_USER = 'REDACTED_USER'
HORIZON_PASSWORD = 'REDACTED_PASSWORD'
HORIZON_DB = 'horizon_failover'
HORIZON_SSLMODE = 'require'

TABLES_TO_COMPARE = ['account_lookup', 'payment_txn']


def fetch_table_columns(conn, table_name):
    with conn.cursor() as cur:
        cur.execute(
            "SELECT column_name, data_type, is_nullable, column_default, character_maximum_length, numeric_precision, numeric_scale "
            "FROM information_schema.columns "
            "WHERE table_name = %s "
            "ORDER BY ordinal_position",
            (table_name,)
        )
        return cur.fetchall()


def fetch_tables(conn):
    with conn.cursor() as cur:
        cur.execute(
            "SELECT table_schema, table_name "
            "FROM information_schema.tables "
            "WHERE table_schema NOT IN ('information_schema', 'pg_catalog') "
            "AND table_type='BASE TABLE' "
            "ORDER BY table_schema, table_name"
        )
        return cur.fetchall()


def connect(host, port, user, password, dbname, sslmode):
    return psycopg2.connect(
        host=host,
        port=port,
        user=user,
        password=password,
        dbname=dbname,
        sslmode=sslmode,
        connect_timeout=10,
    )


def print_rows(label, rows):
    print(f'--- {label} ---')
    if not rows:
        print('  [none]')
    for row in rows:
        print('  ' + ', '.join(str(x) if x is not None else 'NULL' for x in row))


def compare_tables(flex_tables, horizon_tables):
    flex_set = set(flex_tables)
    horizon_set = set(horizon_tables)
    only_flex = sorted(flex_set - horizon_set)
    only_horizon = sorted(horizon_set - flex_set)
    if only_flex or only_horizon:
        print('TABLE differences:')
        if only_flex:
            print('  Only in flex:', only_flex)
        if only_horizon:
            print('  Only in horizon:', only_horizon)
    else:
        print('TABLES MATCH')


def compare_columns(table, flex_cols, horizon_cols):
    print(f'--- comparing columns for {table} ---')
    if flex_cols == horizon_cols:
        print('  COLUMNS MATCH')
        return
    flex_map = {row[0]: row[1:] for row in flex_cols}
    horizon_map = {row[0]: row[1:] for row in horizon_cols}
    flex_names = set(flex_map)
    horizon_names = set(horizon_map)
    for name in sorted(flex_names - horizon_names):
        print(f' Only in flex: {name}')
    for name in sorted(horizon_names - flex_names):
        print(f' Only in horizon: {name}')
    for name in sorted(flex_names & horizon_names):
        if flex_map[name] != horizon_map[name]:
            print(f' DIFF {name}:')
            print(f'    flex    = {flex_map[name]}')
            print(f'    horizon = {horizon_map[name]}')


def main():
    try:
        flex_conn = connect(FLEX_HOST, FLEX_PORT, FLEX_USER, FLEX_PASSWORD, FLEX_DB, FLEX_SSLMODE)
    except Exception as ex:
        print('ERROR connecting to flex:', ex)
        return 1

    try:
        horizon_conn = connect(HORIZON_HOST, HORIZON_PORT, HORIZON_USER, HORIZON_PASSWORD, HORIZON_DB, HORIZON_SSLMODE)
    except Exception as ex:
        print('ERROR connecting to horizon:', ex)
        flex_conn.close()
        return 1

    try:
        flex_tables = fetch_tables(flex_conn)
        horizon_tables = fetch_tables(horizon_conn)
        print_rows('flex tables', flex_tables)
        print_rows('horizon tables', horizon_tables)
        compare_tables(flex_tables, horizon_tables)

        for table in TABLES_TO_COMPARE:
            flex_cols = fetch_table_columns(flex_conn, table)
            horizon_cols = fetch_table_columns(horizon_conn, table)
            compare_columns(table, flex_cols, horizon_cols)
    finally:
        flex_conn.close()
        horizon_conn.close()
    return 0

if __name__ == '__main__':
    sys.exit(main())
