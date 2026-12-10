-- SQL01: Latest row per group
-- reference answer
SELECT claim_id, paid_date, paid FROM (
    SELECT claim_id, paid_date, paid,
           ROW_NUMBER() OVER (PARTITION BY claim_id ORDER BY paid_date DESC, payment_id DESC) AS rn
    FROM dbo.drill_payment
) AS ranked WHERE rn = 1;
