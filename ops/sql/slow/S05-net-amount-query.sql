-- S05 query that uses the function
-- Pattern: a scalar function in a filter
-- Kind: practice
SELECT COUNT(*) AS claims FROM dbo.claim WHERE dbo.fn_net_amount(billed, provider_id) > 700;
