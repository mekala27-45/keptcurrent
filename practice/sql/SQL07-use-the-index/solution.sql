-- SQL07: Make a filter able to use an index
-- reference answer
SELECT claim_id, claim_ref FROM dbo.claim WHERE claim_ref LIKE 'CLM-00000012%';
