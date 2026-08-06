import psycopg2
import sys

HORIZON_HOST = 'horizonjfap.bc5cc41d7408.eastus.horizondb.azure.com'
HORIZON_PORT = 5432
HORIZON_USER = 'REDACTED_USER'
HORIZON_PASSWORD = 'REDACTED_PASSWORD'
HORIZON_DB = 'horizon_failover'
DDL_FILE = 'horizon_setup.sql'


def main():
    try:
        with open(DDL_FILE, 'r', encoding='utf-8') as f:
            ddl = f.read()
    except Exception as ex:
        print('ERROR: unable to read DDL file:', ex)
        return 1

    try:
        conn = psycopg2.connect(
            host=HORIZON_HOST,
            port=HORIZON_PORT,
            user=HORIZON_USER,
            password=HORIZON_PASSWORD,
            dbname=HORIZON_DB,
            sslmode='require'
        )
    except Exception as ex:
        print('ERROR: cannot connect to HorizonDB:', ex)
        return 1

    try:
        with conn.cursor() as cur:
            cur.execute(ddl)
        conn.commit()
        print('SUCCESS: schema applied and data loaded into horizon_failover')
    except Exception as ex:
        conn.rollback()
        print('ERROR: failed to apply schema:', ex)
        return 1
    finally:
        conn.close()

    return 0

if __name__ == '__main__':
    sys.exit(main())
