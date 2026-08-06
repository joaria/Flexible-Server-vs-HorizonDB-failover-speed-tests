import psycopg2
import psycopg2.errors

HOST = 'flex.postgres.database.azure.com'
PORT = 5432
DBNAME = 'postgres'
PASSWORD = 'REDACTED_PASSWORD'

users = ['REDACTED_USER@flex', 'REDACTED_USER', 'test_pgbench@flex', 'test_pgbench']

for user in users:
    print(f'--- Testing user={user!r} ---')
    try:
        conn = psycopg2.connect(
            host=HOST,
            port=PORT,
            dbname=DBNAME,
            user=user,
            password=PASSWORD,
            sslmode='require',
            connect_timeout=10,
        )
        with conn.cursor() as cur:
            cur.execute('SELECT current_user, inet_client_addr(), inet_server_addr();')
            print(cur.fetchone())
        conn.close()
    except Exception as exc:
        print(type(exc).__name__, exc)
    print('')
