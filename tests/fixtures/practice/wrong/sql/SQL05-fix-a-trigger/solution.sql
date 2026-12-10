-- SQL05: Fix a trigger
-- a plausible wrong answer, kept to prove the checker fails it
CREATE OR ALTER TRIGGER dbo.trg_drill_payment
ON dbo.payment
AFTER INSERT
AS
BEGIN
    SET NOCOUNT ON;
    UPDATE dbo.claim SET status = 'PAID' WHERE claim_id = (SELECT MAX(claim_id) FROM inserted);
END;
