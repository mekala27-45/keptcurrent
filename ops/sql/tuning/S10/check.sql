-- S10 check: a payment that fails must leave no open transaction and no half done change
DECLARE @status_before VARCHAR(12) = (SELECT status FROM dbo.claim WHERE claim_id = 2004);
BEGIN TRY
    EXEC dbo.post_payment @payment_id = 990001, @claim_id = 2004, @paid_text = 'twelve dollars';
END TRY
BEGIN CATCH
END CATCH;
DECLARE @open INT = @@TRANCOUNT;
DECLARE @status_after VARCHAR(12) = (SELECT status FROM dbo.claim WHERE claim_id = 2004);
IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
SELECT CASE WHEN @open = 0 AND @status_after = @status_before THEN 1 ELSE 0 END AS ok,
       CONCAT('open transactions after the error: ', @open, '; status ', @status_before, ' then ', @status_after) AS detail;
