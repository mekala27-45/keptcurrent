-- SQL01: Latest row per group
-- a plausible wrong answer, kept to prove the checker fails it
SELECT claim_id, MAX(paid_date) AS paid_date, MAX(paid) AS paid FROM dbo.drill_payment GROUP BY claim_id;
