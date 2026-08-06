$PGPASSWORD = 'REDACTED_PASSWORD'
$env:PGPASSWORD = $PGPASSWORD
$env:PGSSLMODE = 'require'
$psql = 'C:\Program Files\PostgreSQL\18\bin\psql.exe'
& $psql -h 'flex.postgres.database.azure.com' -U 'REDACTED_USER@flex' -d 'test_failover' -c 'SELECT 1;' -v ON_ERROR_STOP=1
$rc = $LASTEXITCODE
Remove-Item Env:PGPASSWORD -ErrorAction SilentlyContinue
Remove-Item Env:PGSSLMODE -ErrorAction SilentlyContinue
exit $rc
