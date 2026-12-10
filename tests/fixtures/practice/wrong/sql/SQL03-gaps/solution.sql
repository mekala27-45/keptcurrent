-- SQL03: Find gaps in a sequence
-- a plausible wrong answer, kept to prove the checker fails it
SELECT batch_no + 1 AS gap_start, batch_no + 1 AS gap_end FROM dbo.drill_batch AS b
WHERE NOT EXISTS (SELECT 1 FROM dbo.drill_batch AS n WHERE n.batch_no = b.batch_no + 1) AND batch_no < (SELECT MAX(batch_no) FROM dbo.drill_batch);
