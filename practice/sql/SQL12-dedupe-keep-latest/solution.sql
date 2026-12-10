-- SQL12: Remove duplicates and keep the latest
-- reference answer
WITH ranked AS (
    SELECT row_id, ROW_NUMBER() OVER (PARTITION BY claim_ref ORDER BY updated_at DESC, row_id DESC) AS rn FROM dbo.drill_status
)
DELETE FROM dbo.drill_status WHERE row_id IN (SELECT row_id FROM ranked WHERE rn > 1);
SELECT claim_ref, status FROM dbo.drill_status;
