-- SQL03: Find gaps in a sequence
-- reference answer
SELECT batch_no + 1 AS gap_start, next_no - 1 AS gap_end FROM (
    SELECT batch_no, LEAD(batch_no) OVER (ORDER BY batch_no) AS next_no FROM dbo.drill_batch
) AS s WHERE next_no > batch_no + 1;
