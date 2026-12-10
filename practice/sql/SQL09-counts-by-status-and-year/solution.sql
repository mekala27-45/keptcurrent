-- SQL09: Pivot counts
-- reference answer
SELECT status,
       SUM(CASE WHEN YEAR(service_date) = 2024 THEN 1 ELSE 0 END) AS y2024,
       SUM(CASE WHEN YEAR(service_date) = 2025 THEN 1 ELSE 0 END) AS y2025,
       SUM(CASE WHEN YEAR(service_date) = 2026 THEN 1 ELSE 0 END) AS y2026
FROM dbo.claim WHERE claim_id <= 400000 GROUP BY status;
