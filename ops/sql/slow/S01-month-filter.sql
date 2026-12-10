-- S01 claims in a month
-- Pattern: a predicate that cannot use an index: YEAR() and MONTH() wrap the column
-- Kind: worked
SELECT COUNT(*) AS claims FROM dbo.claim WHERE YEAR(service_date) = 2025 AND MONTH(service_date) = 6;
