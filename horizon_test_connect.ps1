$PGPASSWORD = 'REDACTED_PASSWORD'
$env:PGPASSWORD = $PGPASSWORD
$env:PGSSLMODE = 'require'
$psql = 'C:\Program Files\PostgreSQL\18\bin\psql.exe'
& $psql -h 'horizonjfap.bc5cc41d7408.eastus.horizondb.azure.com' -U 'REDACTED_USER' -d 'horizon_failover' -c 'SELECT 1;' -v ON_ERROR_STOP=1
$rc = $LASTEXITCODE
Remove-Item Env:PGPASSWORD -ErrorAction SilentlyContinue
Remove-Item Env:PGSSLMODE -ErrorAction SilentlyContinue
exit $rc
