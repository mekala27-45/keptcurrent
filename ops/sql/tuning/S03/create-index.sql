-- S03 tuned: an index on claim_id that carries the paid amount
CREATE INDEX ix_payment_claim ON dbo.payment (claim_id) INCLUDE (paid);
