-- SQL02: Find duplicates
-- Setup the checker runs before your answer. Do not edit.
DROP TABLE IF EXISTS dbo.drill_feed;
CREATE TABLE dbo.drill_feed (payment_id INT NOT NULL, claim_id INT NOT NULL, paid DECIMAL(12,2) NOT NULL);
INSERT dbo.drill_feed (payment_id, claim_id, paid)
SELECT payment_id, claim_id, paid FROM dbo.payment WHERE payment_id <= 1000
UNION ALL SELECT payment_id, claim_id, paid FROM dbo.payment WHERE payment_id % 97 = 0 AND payment_id <= 1000
UNION ALL SELECT payment_id, claim_id, paid FROM dbo.payment WHERE payment_id % 291 = 0 AND payment_id <= 1000;
