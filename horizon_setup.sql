-- HorizonDB workload schema for the same transaction test used against Azure Flexible Server.
-- Run this in the HorizonDB database before starting the workload.

DROP TABLE IF EXISTS payment_txn;
DROP TABLE IF EXISTS account_lookup;

CREATE TABLE account_lookup (
    account_id bigint PRIMARY KEY,
    balance numeric(12,2) NOT NULL DEFAULT 0
);

CREATE TABLE payment_txn (
    txn_id bigserial PRIMARY KEY,
    account_id bigint NOT NULL REFERENCES account_lookup(account_id),
    amount numeric(12,2) NOT NULL,
    txn_type char(1) NOT NULL,
    region_id smallint NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now()
);

-- Populate account_lookup with one million accounts so the workload's random account IDs hit existing rows.
-- This matches the same random range used by the workload driver.

INSERT INTO account_lookup (account_id, balance)
SELECT i, 0::numeric(12,2)
FROM generate_series(1, 1000000) AS t(i);

-- Optional: create a dedicated test role for HorizonDB workload execution.
-- Adjust the password and role name as needed for your deployment.

-- DROP ROLE IF EXISTS test_pgbench;
-- CREATE ROLE test_pgbench WITH LOGIN PASSWORD 'NewTempPass123!';
-- GRANT CONNECT ON DATABASE test_failover TO test_pgbench;
-- GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA public TO test_pgbench;
-- ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT, INSERT, UPDATE ON TABLES TO test_pgbench;
