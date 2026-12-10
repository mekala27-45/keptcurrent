-- SQL05: Fix a trigger
-- reference answer
CREATE OR ALTER TRIGGER dbo.trg_drill_payment
ON dbo.payment
AFTER INSERT
AS
BEGIN
    SET NOCOUNT ON;
    UPDATE c SET status = 'PAID', updated_at = SYSUTCDATETIME()
    FROM dbo.claim AS c
    JOIN inserted AS i ON i.claim_id = c.claim_id;
END;
