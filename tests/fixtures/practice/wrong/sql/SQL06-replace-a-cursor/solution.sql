-- SQL06: Replace a cursor
-- a plausible wrong answer, kept to prove the checker fails it
INSERT dbo.drill_provider_total (provider_id, claims, billed)
SELECT provider_id, COUNT(*), SUM(billed) FROM dbo.claim WHERE provider_id < 200 GROUP BY provider_id;
SELECT provider_id, claims, billed FROM dbo.drill_provider_total;
