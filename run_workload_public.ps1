$env:PGPASSWORD='<Password>'
$env:PGSSLMODE='require'
python C:\github\HorizonTests\run_workload.py --host flex.postgres.database.azure.com --port 5432 --user <username> --dbname test_failover --time 60 --clients 4 --progress 10 --password '<Password>'
Remove-Item Env:PGPASSWORD,Env:PGSSLMODE -ErrorAction SilentlyContinue
