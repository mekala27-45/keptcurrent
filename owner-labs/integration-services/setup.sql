-- Owner lab: Integration Services. Creates the lab database, the staging table and the target.
-- Generated data only. Run once with: sqlcmd -S "(localdb)\MSSQLLocalDB" -i setup.sql
IF DB_ID('kcowner') IS NULL CREATE DATABASE kcowner;
GO
USE kcowner;
GO
DROP TABLE IF EXISTS dbo.claim_stage;
DROP TABLE IF EXISTS dbo.claim;
GO
CREATE TABLE dbo.claim_stage (
    claim_id     INT           NOT NULL,
    member_id    VARCHAR(8)    NOT NULL,
    provider_id  VARCHAR(6)    NOT NULL,
    service_date DATE          NOT NULL,
    amount       DECIMAL(10,2) NOT NULL,
    status       VARCHAR(12)   NOT NULL
);
CREATE TABLE dbo.claim (
    claim_id     INT           NOT NULL PRIMARY KEY,
    member_id    VARCHAR(8)    NOT NULL,
    provider_id  VARCHAR(6)    NOT NULL,
    service_date DATE          NOT NULL,
    amount       DECIMAL(10,2) NOT NULL,
    status       VARCHAR(12)   NOT NULL,
    loaded_at    DATETIME2(0)  NOT NULL
);
GO
