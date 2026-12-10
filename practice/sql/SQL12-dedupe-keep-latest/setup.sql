-- SQL12: Remove duplicates and keep the latest
-- Setup the checker runs before your answer. Do not edit.
DROP TABLE IF EXISTS dbo.drill_status;
CREATE TABLE dbo.drill_status (row_id INT NOT NULL PRIMARY KEY, claim_ref VARCHAR(20) NOT NULL, status VARCHAR(12) NOT NULL, updated_at DATETIME2(0) NOT NULL);
INSERT dbo.drill_status (row_id, claim_ref, status, updated_at)
SELECT claim_id, claim_ref, status, DATEADD(MINUTE, claim_id % 7, '20261201') FROM dbo.claim WHERE claim_id <= 300
UNION ALL
SELECT 1000 + claim_id, claim_ref, 'REVIEW', DATEADD(MINUTE, 10 - claim_id % 13, '20261201') FROM dbo.claim WHERE claim_id <= 300 AND claim_id % 3 = 0;
