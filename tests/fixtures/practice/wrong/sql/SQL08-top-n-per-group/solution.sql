-- SQL08: Top N per group
-- a plausible wrong answer, kept to prove the checker fails it
SELECT TOP (30) provider_id, claim_id, billed FROM dbo.claim WHERE provider_id BETWEEN 2 AND 11 ORDER BY billed DESC;
