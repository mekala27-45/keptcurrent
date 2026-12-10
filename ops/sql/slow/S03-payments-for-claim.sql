-- S03 payments for one claim
-- Pattern: a missing index: payment has no index on claim_id
-- Kind: worked
SELECT COUNT(*) AS payments, SUM(paid) AS paid FROM dbo.payment WHERE claim_id = 4242;
