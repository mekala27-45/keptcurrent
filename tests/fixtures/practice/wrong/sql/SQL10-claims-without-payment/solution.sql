-- SQL10: Rows with no match
-- a plausible wrong answer, kept to prove the checker fails it
SELECT COUNT(*) AS unpaid FROM dbo.claim AS c LEFT JOIN dbo.payment AS p ON p.claim_id = c.claim_id
WHERE c.provider_id = 2 AND p.paid = 0;
