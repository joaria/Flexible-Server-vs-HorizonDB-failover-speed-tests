# Flexible Server vs HorizonDB failover speed tests

This repository documents and bundles the artifacts used to compare Azure PostgreSQL Flexible Server failover time vs HorizonDB during an active transactional workload.

Test Results (summary)
- Flexible Server (Azure PostgreSQL Flexible Server): measured outage ~32 seconds during an active transactional workload.
- HorizonDB: measured outage ~10 seconds and an observed recovery window of ~20 seconds in the same workload. See `flexdb_failover_summary.docx` for full logs and methodology.

Contents
- `flexdb_failover_summary.docx` — test results and short conclusion (updated after runs).
- `run_workload.py` — workload driver that runs concurrent transactional clients.
- `horizon_setup.sql` — schema and seed data for the `horizon_failover` database.
- `apply_horizon_setup.py` — helper to apply the Horizon schema and seed data.
- `compare_schemas.py`, `troubleshoot_flex_connection.py` — auxiliary scripts used during testing.
- PowerShell wrappers in the workspace for running tests against each server (e.g. `run_workload_test.ps1`, `horizon_run_workload_test.ps1`).

Prerequisites
- Python 3.11 (or 3.8+) and `pip`.
- `psql` (PostgreSQL client) for manual SQL checks.
- Network access to two managed servers:
  - Azure PostgreSQL Flexible Server (example host: `flex.postgres.database.azure.com`)
  - HorizonDB instance (example host: `horizonjfap.bc5cc41d7408.eastus.horizondb.azure.com`)
- A user account for tests (example username: `<username>`) and a password. Adjust user/host values below to match your environment.

Install Python requirements

```bash
python -m pip install -r requirements.txt
```

Quick setup

1. Create the two target servers in your Azure subscription (or your HorizonDB tenant):
   - Create an Azure PostgreSQL Flexible Server and note the hostname, admin user, and password.
   - Provision the HorizonDB instance and note hostname, admin user, and password.

2. Open required firewall rules / VNet access so both your test runner machine and the servers can connect.

3. Create the test databases and test user (example names used in tests):

```bash
# Flexible server (replace HOST, USER, PASS as needed)
psql -h flex.postgres.database.azure.com -U postgres -c "CREATE DATABASE test_failover;"
psql -h flex.postgres.database.azure.com -U postgres -c "CREATE ROLE <username> WITH LOGIN PASSWORD '<Password>';"
psql -h flex.postgres.database.azure.com -U postgres -d test_failover -c "GRANT ALL PRIVILEGES ON DATABASE test_failover TO <username>;"

# HorizonDB (example)
psql -h horizonjfap.bc5cc41d7408.eastus.horizondb.azure.com -U postgres -c "CREATE DATABASE horizon_failover;"
psql -h horizonjfap.bc5cc41d7408.eastus.horizondb.azure.com -U postgres -c "CREATE ROLE <username> WITH LOGIN PASSWORD '<Password>';"
psql -h horizonjfap.bc5cc41d7408.eastus.horizondb.azure.com -U postgres -d horizon_failover -c "GRANT ALL PRIVILEGES ON DATABASE horizon_failover TO <username>;"
```

4. Apply schema and seed data

- For HorizonDB the repository includes `horizon_setup.sql` and `apply_horizon_setup.py`. Use either `psql -f horizon_setup.sql` or run the helper:

```bash
python apply_horizon_setup.py --host horizonjfap.bc5cc41d7408.eastus.horizondb.azure.com \
  --port 5432 --user <username> --password '<Password>' --dbname horizon_failover
```

- For Flexible Server, apply the same schema (adjust file if needed) to `test_failover`:

```bash
psql -h flex.postgres.database.azure.com -U <username> -d test_failover -f horizon_setup.sql
```

5. Verify data

```bash
psql -h flex.postgres.database.azure.com -U <username> -d test_failover -c "select count(*) from account_lookup;"
psql -h horizonjfap.bc5cc41d7408.eastus.horizondb.azure.com -U <username> -d horizon_failover -c "select count(*) from account_lookup;"
```

Running the transactional workload

Use the `run_workload.py` driver present in this workspace. Example commands used during testing:

```bash
# Flexible server run (10 minutes)
python run_workload.py --host flex.postgres.database.azure.com --port 5432 --user <username> \
  --password '<Password>' --dbname test_failover --sslmode require --time 600 --clients 16 \
  --progress 30 --log-file workload_failover_log.txt

# HorizonDB run (10 minutes)
python run_workload.py --host horizonjfap.bc5cc41d7408.eastus.horizondb.azure.com --port 5432 --user <username> \
  --password '<Password>' --dbname horizon_failover --sslmode allow --time 600 --clients 16 \
  --progress 30 --log-file horizon_workload_failover_log.txt
```

Notes
- The `--max-retries` flag controls how the driver treats reconnects (`0` = unlimited). The driver logs `OperationalError` events and reconnect attempts to the `--log-file`.
- Use the included PowerShell wrappers to run the same commands on Windows more easily.

Appendix / Results
- The Word document `flexdb_failover_summary.docx` contains the measured outage / recovery times and the one-paragraph conclusion comparing the two systems. Open it with Word or a compatible viewer.

Contributing
- If you add automated analysis scripts for log parsing or benchmarking, please add them to the `tools/` folder and update this README.

License
- MIT
