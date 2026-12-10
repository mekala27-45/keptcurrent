-- SQL10: Rows with no match
-- reference answer
SELECT COUNT(*) AS unpaid FROM dbo.claim AS c
WHERE c.provider_id = 2 AND NOT EXISTS (SELECT 1 FROM dbo.payment AS p WHERE p.claim_id = c.claim_id);
