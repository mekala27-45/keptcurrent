-- S10 post a payment
-- Pattern: a transaction left open on error
-- Kind: practice
CREATE OR ALTER PROCEDURE dbo.post_payment
    @payment_id INT,
    @claim_id INT,
    @paid_text VARCHAR(20)
AS
BEGIN
    BEGIN TRANSACTION;
    UPDATE dbo.claim SET status = 'PAID', updated_at = SYSUTCDATETIME() WHERE claim_id = @claim_id;
    INSERT dbo.payment (payment_id, claim_id, paid_date, paid)
    VALUES (@payment_id, @claim_id, CAST(SYSUTCDATETIME() AS DATE), CAST(@paid_text AS DECIMAL(12,2)));
    COMMIT TRANSACTION;
END;
