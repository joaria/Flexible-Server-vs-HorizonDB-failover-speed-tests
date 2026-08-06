$env:PGPASSWORD='<Password>'
$env:PGSSLMODE='require'
python C:\github\HorizonTests\run_workload.py --host horizonjfap.bc5cc41d7408.eastus.horizondb.azure.com --port 5432 --user <username> --dbname horizon_failover --time 60 --clients 4 --progress 10 --password '<Password>'
Remove-Item Env:PGPASSWORD,Env:PGSSLMODE -ErrorAction SilentlyContinue
