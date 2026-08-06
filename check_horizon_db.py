import psycopg2
import sys

def main():
    host = 'horizonjfap.bc5cc41d7408.eastus.horizondb.azure.com'
    port = 5432
    user = 'REDACTED_USER'
    password = 'REDACTED_PASSWORD'

    try:
        conn = psycopg2.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            dbname='postgres',
            sslmode='require'
        )
    except Exception as ex:
        print('ERROR: could not connect:', ex)
        return 1

    try:
        with conn.cursor() as cur:
            cur.execute("SELECT datname FROM pg_database WHERE datname = %s", ('horizon_failover',))
            found = cur.fetchone() is not None
            print(f'DB_EXISTS={found}')
            if not found:
                return 0

            cur.execute(
                "SELECT table_schema, table_name FROM information_schema.tables "
                "WHERE table_catalog = %s AND table_schema NOT IN ('pg_catalog', 'information_schema') "
                "ORDER BY table_schema, table_name",
                ('horizon_failover',)
            )
            rows = cur.fetchall()
            print(f'TABLES_FOUND={len(rows)}')
            if rows:
                for schema, name in rows:
                    print(f'{schema}.{name}')
            else:
                print('NO_TABLES')
    except Exception as ex:
        print('ERROR: query failed:', ex)
        return 1
    finally:
        conn.close()

    return 0

if __name__ == '__main__':
    sys.exit(main())
