-- SQL12: Remove duplicates and keep the latest
-- a plausible wrong answer, kept to prove the checker fails it
DELETE FROM dbo.drill_status WHERE row_id NOT IN (SELECT MAX(row_id) FROM dbo.drill_status GROUP BY claim_ref);
SELECT claim_ref, status FROM dbo.drill_status;
