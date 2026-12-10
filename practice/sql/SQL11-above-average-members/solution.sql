-- SQL11: Compare with an average
-- reference answer
WITH t AS (
    SELECT member_id, SUM(billed) AS billed_2025 FROM dbo.claim
    WHERE member_id BETWEEN 1 AND 2000 AND service_date >= '20250101' AND service_date < '20260101'
    GROUP BY member_id
)
SELECT member_id, billed_2025 FROM t WHERE billed_2025 > (SELECT AVG(billed_2025) FROM t);
