$env:PGPASSWORD='NewTempPass123!'
$env:PGSSLMODE='require'
python C:\github\HorizonTests\run_workload.py --host flex.postgres.database.azure.com --port 5432 --user 'REDACTED_USER' --dbname test_failover --time 15 --clients 2 --progress 5
Remove-Item Env:PGPASSWORD,Env:PGSSLMODE -ErrorAction SilentlyContinue
