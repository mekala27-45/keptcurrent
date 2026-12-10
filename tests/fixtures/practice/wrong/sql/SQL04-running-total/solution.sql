-- SQL04: A running total
-- a plausible wrong answer, kept to prove the checker fails it
SELECT claim_id, service_date, billed, SUM(billed) OVER (ORDER BY service_date) AS running_billed
FROM dbo.drill_member_claim ORDER BY service_date, claim_id;
