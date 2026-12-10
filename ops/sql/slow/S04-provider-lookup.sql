-- S04 claims for one provider with dates and amounts
-- Pattern: a key lookup: the provider index lacks the selected columns
-- Kind: practice
SELECT service_date, billed FROM dbo.claim WHERE provider_id = 77 ORDER BY service_date;
