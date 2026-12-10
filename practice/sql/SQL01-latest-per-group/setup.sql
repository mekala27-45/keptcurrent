-- SQL01: Latest row per group
-- Setup the checker runs before your answer. Do not edit.
DROP TABLE IF EXISTS dbo.drill_payment;
CREATE TABLE dbo.drill_payment (payment_id INT NOT NULL PRIMARY KEY, claim_id INT NOT NULL, paid_date DATE NOT NULL, paid DECIMAL(12,2) NOT NULL);
INSERT dbo.drill_payment (payment_id, claim_id, paid_date, paid)
SELECT payment_id, claim_id, paid_date, paid FROM dbo.payment WHERE claim_id BETWEEN 1 AND 500
UNION ALL
SELECT 900000 + payment_id, claim_id, DATEADD(DAY, 20, paid_date), CAST(paid / 2 AS DECIMAL(12,2)) FROM dbo.payment WHERE claim_id BETWEEN 1 AND 500 AND claim_id % 3 = 0
UNION ALL
SELECT 950000 + payment_id, claim_id, DATEADD(DAY, 20, paid_date), CAST(paid / 4 AS DECIMAL(12,2)) FROM dbo.payment WHERE claim_id BETWEEN 1 AND 500 AND claim_id % 9 = 0;
