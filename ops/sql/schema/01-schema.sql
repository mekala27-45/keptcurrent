-- keptcurrent SQL lab: schema. Generated data only; no real identifier of any kind.
SET NOCOUNT ON;
IF DB_ID('kclab') IS NULL CREATE DATABASE kclab;
GO
USE kclab;
GO
DROP TABLE IF EXISTS dbo.claim_audit, dbo.payment, dbo.claim, dbo.member, dbo.provider;
GO
CREATE TABLE dbo.provider (
    provider_id   INT          NOT NULL CONSTRAINT pk_provider PRIMARY KEY,
    provider_code VARCHAR(10)  NOT NULL,
    name          NVARCHAR(80) NOT NULL,
    specialty     VARCHAR(30)  NOT NULL,
    state_code    CHAR(2)      NOT NULL
);
CREATE TABLE dbo.member (
    member_id   INT         NOT NULL CONSTRAINT pk_member PRIMARY KEY,
    member_code VARCHAR(12) NOT NULL,
    plan_code   VARCHAR(10) NOT NULL,
    birth_year  SMALLINT    NOT NULL,
    state_code  CHAR(2)     NOT NULL
);
CREATE TABLE dbo.claim (
    claim_id     INT           NOT NULL CONSTRAINT pk_claim PRIMARY KEY,
    claim_ref    VARCHAR(20)   NOT NULL,
    member_id    INT           NOT NULL CONSTRAINT fk_claim_member REFERENCES dbo.member (member_id),
    member_code  VARCHAR(12)   NOT NULL,
    provider_id  INT           NOT NULL CONSTRAINT fk_claim_provider REFERENCES dbo.provider (provider_id),
    service_date DATE          NOT NULL,
    billed       DECIMAL(12,2) NOT NULL,
    status       VARCHAR(12)   NOT NULL,
    updated_at   DATETIME2(0)  NOT NULL CONSTRAINT df_claim_updated DEFAULT SYSUTCDATETIME()
);
CREATE TABLE dbo.payment (
    payment_id INT           NOT NULL CONSTRAINT pk_payment PRIMARY KEY,
    claim_id   INT           NOT NULL,
    paid_date  DATE          NOT NULL,
    paid       DECIMAL(12,2) NOT NULL
);
CREATE TABLE dbo.claim_audit (
    audit_id   INT IDENTITY(1,1) NOT NULL CONSTRAINT pk_claim_audit PRIMARY KEY,
    claim_id   INT          NOT NULL,
    old_status VARCHAR(12)  NULL,
    new_status VARCHAR(12)  NOT NULL,
    changed_at DATETIME2(0) NOT NULL CONSTRAINT df_audit_changed DEFAULT SYSUTCDATETIME()
);
CREATE INDEX ix_claim_service_date ON dbo.claim (service_date);
CREATE INDEX ix_claim_member_code ON dbo.claim (member_code);
CREATE INDEX ix_claim_provider ON dbo.claim (provider_id);
GO
