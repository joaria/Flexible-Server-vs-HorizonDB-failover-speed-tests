import psycopg2
import socket
import urllib.request

def get_external_ip():
    try:
        with urllib.request.urlopen('https://api.ipify.org', timeout=10) as resp:
            return resp.read().decode('utf-8').strip()
    except Exception:
        return None

HOST = 'flex.postgres.database.azure.com'
PORT = 5432
USERS = ['REDACTED_USER', 'REDACTED_USER@flex']
PASSWORD = 'REDACTED_PASSWORD'
DBS = ['test_failover', 'postgres']
SSLMODES = ['require', 'verify-ca', 'verify-full', 'allow', 'prefer', 'disable']

print('External IP:', get_external_ip())
print('Local hostname:', socket.gethostname())
print('Target host:', HOST)
print('Target port:', PORT)
print('Password: [REDACTED]')
print('Usernames:', USERS)
print('Databases:', DBS)
print('SSL modes:', SSLMODES)
print('---')

for user in USERS:
    for db in DBS:
        for sslmode in SSLMODES:
            try:
                conn = psycopg2.connect(
                    host=HOST,
                    port=PORT,
                    user=user,
                    password=PASSWORD,
                    dbname=db,
                    sslmode=sslmode,
                    connect_timeout=10,
                )
                cur = conn.cursor()
                cur.execute('SELECT current_user, inet_client_addr(), inet_server_addr(), version();')
                row = cur.fetchone()
                print(f'SUCCESS user={user} db={db} sslmode={sslmode} ->', row)
                conn.close()
            except Exception as ex:
                msg = str(ex).replace('\n', ' ').strip()
                print(f'FAIL user={user} db={db} sslmode={sslmode} -> {msg}')
