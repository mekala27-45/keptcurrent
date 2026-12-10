-- S05 answer: the fee is joined, not looked up per row; the cast keeps the function's rounding
SELECT COUNT(*) AS claims FROM dbo.claim AS c JOIN dbo.provider AS p ON p.provider_id = c.provider_id WHERE CAST(c.billed * 0.8 - CASE WHEN p.specialty = 'radiology' THEN 12.50 ELSE 5.00 END AS DECIMAL(12,2)) > 700;
