-- S09 claims of one late batch day
-- Pattern: stale statistics: a day loaded after the statistics were built
-- Kind: practice
SELECT claim_ref, member_code, billed FROM dbo.claim WHERE service_date = '20261201';
