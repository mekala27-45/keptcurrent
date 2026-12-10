-- S06 result to compare: claims the procedure closed
SELECT COUNT(*) AS closed FROM dbo.claim WHERE status = 'CLOSED';
