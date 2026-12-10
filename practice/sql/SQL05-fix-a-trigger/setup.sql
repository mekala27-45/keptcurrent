-- SQL05: Fix a trigger
-- Setup the checker runs before your answer. Do not edit.
CREATE OR ALTER TRIGGER dbo.trg_drill_payment
ON dbo.payment
AFTER INSERT
AS
BEGIN
    SET NOCOUNT ON;
    DECLARE @claim_id INT = (SELECT TOP (1) claim_id FROM inserted);
    UPDATE dbo.claim SET status = 'PAID' WHERE claim_id = @claim_id;
END;
