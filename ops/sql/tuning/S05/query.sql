-- S05 measured call
SELECT COUNT(*) AS claims FROM dbo.claim WHERE dbo.fn_net_amount(billed, provider_id) > 700;
