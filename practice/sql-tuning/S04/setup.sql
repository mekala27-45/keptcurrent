-- S04 answer: a covering index for the provider query
CREATE INDEX ix_claim_provider_cover ON dbo.claim (provider_id, service_date) INCLUDE (billed);
