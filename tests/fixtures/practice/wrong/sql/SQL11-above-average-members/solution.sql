-- SQL11: Compare with an average
-- a plausible wrong answer, kept to prove the checker fails it
SELECT member_id, SUM(billed) AS billed_2025 FROM dbo.claim WHERE member_id BETWEEN 1 AND 2000
GROUP BY member_id HAVING SUM(billed) > (SELECT AVG(billed) FROM dbo.claim);
