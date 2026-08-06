$env:PGPASSWORD='REDACTED_PASSWORD'
$env:PGSSLMODE='require'
& 'C:\Program Files\PostgreSQL\18\bin\psql.exe' 'host=horizonjfap.bc5cc41d7408.eastus.horizondb.azure.com port=5432 user=REDACTED_USER dbname=postgres sslmode=require' -c 'SELECT version();'
$rc=$LASTEXITCODE
Remove-Item Env:PGPASSWORD -ErrorAction SilentlyContinue
Remove-Item Env:PGSSLMODE -ErrorAction SilentlyContinue
exit $rc
