-- S03 before: no index on payment.claim_id
DROP INDEX IF EXISTS ix_payment_claim ON dbo.payment;
