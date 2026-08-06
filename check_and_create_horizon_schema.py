import psycopg2
import sys

FLEX_HOST = 'flex.postgres.database.azure.com'
FLEX_PORT = 5432
FLEX_USER = 'REDACTED_USER'
FLEX_PASSWORD = 'REDACTED_PASSWORD'
FLEX_DB = 'test_failover'

HORIZON_HOST = 'horizonjfap.bc5cc41d7408.eastus.horizondb.azure.com'
HORIZON_PORT = 5432
HORIZON_USER = 'REDACTED_USER'
HORIZON_PASSWORD = 'REDACTED_PASSWORD'
HORIZON_DB = 'horizon_failover'

DDL_FILE = 'horizon_setup.sql'

TABLES = ['account_lookup', 'payment_txn']


def get_table_schema(conn, table_name):
    with conn.cursor() as cur:
        cur.execute(
            "SELECT column_name, data_type, is_nullable, column_default "
            "FROM information_schema.columns "
            "WHERE table_name = %s "
            "ORDER BY ordinal_position",
            (table_name,)
        )
        return cur.fetchall()


def print_schema(prefix, conn):
    print(f'=== {prefix} schema ===')
    for table in TABLES:
        rows = get_table_schema(conn, table)
        print(f'TABLE: {table}')
        if not rows:
            print('  MISSING')
        else:
            for r in rows:
                print('  ', r)
        print()


def run():
    try:
        flex_conn = psycopg2.connect(
            host=FLEX_HOST,
            port=FLEX_PORT,
            user=FLEX_USER,
            password=FLEX_PASSWORD,
            dbname=FLEX_DB,
            sslmode='require'
        )
    except Exception as ex:
        print('ERROR: cannot connect to flex server:', ex)
        return 1

    try:
        horizon_conn = psycopg2.connect(
            host=HORIZON_HOST,
            port=HORIZON_PORT,
            user=HORIZON_USER,
            password=HORIZON_PASSWORD,
            dbname=HORIZON_DB,
            sslmode='require'
        )
    except Exception as ex:
        print('ERROR: cannot connect to horizon server:', ex)
        return 1

    try:
        print_schema('Flex test_failover', flex_conn)
        print_schema('Horizon horizon_failover', horizon_conn)

        print('Applying horizon_setup.sql to horizon_failover...')
        with open(DDL_FILE, 'r', encoding='utf-8') as ddlfile:
            ddl = ddlfile.read()
        with horizon_conn.cursor() as cur:
            cur.execute(ddl)
        horizon_conn.commit()
        print('Schema applied.')

        print_schema('Horizon horizon_failover after apply', horizon_conn)
    except Exception as ex:
        print('ERROR during schema apply or verification:', ex)
        return 1
    finally:
        flex_conn.close()
        horizon_conn.close()

    return 0

if __name__ == '__main__':
    sys.exit(run())
