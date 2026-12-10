-- SQL04: A running total
-- Setup the checker runs before your answer. Do not edit.
DROP TABLE IF EXISTS dbo.drill_member_claim;
CREATE TABLE dbo.drill_member_claim (claim_id INT NOT NULL PRIMARY KEY, service_date DATE NOT NULL, billed DECIMAL(12,2) NOT NULL);
INSERT dbo.drill_member_claim (claim_id, service_date, billed)
SELECT claim_id, service_date, billed FROM dbo.claim WHERE member_id = 777
UNION ALL
SELECT 1000000 + claim_id, service_date, billed + 1 FROM dbo.claim WHERE member_id = 777 AND claim_id % 2 = 0;
