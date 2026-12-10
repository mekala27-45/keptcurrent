-- SQL07: Make a filter able to use an index
-- a plausible wrong answer, kept to prove the checker fails it
SELECT claim_id, claim_ref FROM dbo.claim WHERE LEFT(claim_ref, 12) = 'CLM-00000012';
