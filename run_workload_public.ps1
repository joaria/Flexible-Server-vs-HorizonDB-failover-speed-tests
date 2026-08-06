$env:PGPASSWORD='REDACTED_PASSWORD'
$env:PGSSLMODE='require'
python C:\github\HorizonTests\run_workload.py --host flex.postgres.database.azure.com --port 5432 --user REDACTED_USER --dbname test_failover --time 60 --clients 4 --progress 10 --password 'REDACTED_PASSWORD'
Remove-Item Env:PGPASSWORD,Env:PGSSLMODE -ErrorAction SilentlyContinue
