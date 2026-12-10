-- S01 tuned: a date range the index on service_date can seek
SELECT COUNT(*) AS claims FROM dbo.claim WHERE service_date >= '20250601' AND service_date < '20250701';
