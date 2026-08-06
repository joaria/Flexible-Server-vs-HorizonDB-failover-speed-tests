$env:PGPASSWORD='REDACTED_PASSWORD'
$env:PGSSLMODE='require'
python C:\github\HorizonTests\run_workload.py --host horizonjfap.bc5cc41d7408.eastus.horizondb.azure.com --port 5432 --user 'REDACTED_USER' --dbname horizon_failover --time 600 --clients 4 --progress 10 --log-file C:\github\HorizonTests\horizon_workload_failover_log.txt
Remove-Item Env:PGPASSWORD,Env:PGSSLMODE -ErrorAction SilentlyContinue
