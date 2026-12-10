-- SQL08: Top N per group
-- reference answer
SELECT provider_id, claim_id, billed FROM (
    SELECT provider_id, claim_id, billed,
           ROW_NUMBER() OVER (PARTITION BY provider_id ORDER BY billed DESC, claim_id) AS rn
    FROM dbo.claim WHERE provider_id BETWEEN 2 AND 11
) AS r WHERE rn <= 3;
