-- SQL04: A running total
-- reference answer
SELECT claim_id, service_date, billed,
       SUM(billed) OVER (ORDER BY service_date, claim_id ROWS UNBOUNDED PRECEDING) AS running_billed
FROM dbo.drill_member_claim ORDER BY service_date, claim_id;
