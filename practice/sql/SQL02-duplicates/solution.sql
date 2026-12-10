-- SQL02: Find duplicates
-- reference answer
SELECT payment_id, COUNT(*) AS copies FROM dbo.drill_feed GROUP BY payment_id HAVING COUNT(*) > 1;
