-- SQL06: Replace a cursor
-- reference answer
INSERT dbo.drill_provider_total (provider_id, claims, billed)
SELECT provider_id, COUNT(*), SUM(billed) FROM dbo.claim WHERE provider_id BETWEEN 1 AND 200 GROUP BY provider_id;
SELECT provider_id, claims, billed FROM dbo.drill_provider_total;
