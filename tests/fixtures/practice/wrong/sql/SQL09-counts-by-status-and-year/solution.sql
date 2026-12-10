-- SQL09: Pivot counts
-- a plausible wrong answer, kept to prove the checker fails it
SELECT status, COUNT(*) AS y2024, COUNT(*) AS y2025, COUNT(*) AS y2026 FROM dbo.claim GROUP BY status;
