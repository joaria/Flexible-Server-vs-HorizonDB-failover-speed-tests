\set acct random(1,1000000)
\set amt random(1,500)

BEGIN;

INSERT INTO payment_txn
(
    account_id,
    amount,
    txn_type,
    region_id
)
VALUES
(
    :acct,
    :amt,
    'D',
    1
);

UPDATE account_lookup
SET balance = balance + :amt
WHERE account_id = :acct;

COMMIT;