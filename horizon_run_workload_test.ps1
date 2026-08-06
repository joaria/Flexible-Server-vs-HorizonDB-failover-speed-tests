$env:PGPASSWORD='REDACTED_PASSWORD'
$env:PGSSLMODE='require'
python C:\github\HorizonTests\run_workload.py --host horizonjfap.bc5cc41d7408.eastus.horizondb.azure.com --port 5432 --user 'REDACTED_USER' --dbname horizon_failover --time 15 --clients 2 --progress 5
Remove-Item Env:PGPASSWORD,Env:PGSSLMODE -ErrorAction SilentlyContinue
