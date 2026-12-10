-- recon-etl staging tables, written for SQLite here and SQL Server in ops/sql
CREATE TABLE IF NOT EXISTS stg_claim (claim_ref TEXT PRIMARY KEY, member_id TEXT NOT NULL, billed REAL NOT NULL);
CREATE TABLE IF NOT EXISTS stg_payment (payment_id TEXT PRIMARY KEY, claim_ref TEXT NOT NULL, paid REAL NOT NULL);
