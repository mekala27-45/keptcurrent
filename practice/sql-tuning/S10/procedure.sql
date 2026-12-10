-- S10 answer: the house style, so an error rolls the whole payment back
CREATE OR ALTER PROCEDURE dbo.post_payment
    @payment_id INT,
    @claim_id INT,
    @paid_text VARCHAR(20)
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;
    BEGIN TRY
        BEGIN TRANSACTION;
        UPDATE dbo.claim SET status = 'PAID', updated_at = SYSUTCDATETIME() WHERE claim_id = @claim_id;
        INSERT dbo.payment (payment_id, claim_id, paid_date, paid)
        VALUES (@payment_id, @claim_id, CAST(SYSUTCDATETIME() AS DATE), CAST(@paid_text AS DECIMAL(12,2)));
        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        THROW;
    END CATCH;
END;
