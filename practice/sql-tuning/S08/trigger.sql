-- S08 answer: audit every changed row
CREATE OR ALTER TRIGGER dbo.trg_claim_status
ON dbo.claim
AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    INSERT dbo.claim_audit (claim_id, old_status, new_status)
    SELECT i.claim_id, d.status, i.status
    FROM inserted AS i
    JOIN deleted AS d ON d.claim_id = i.claim_id
    WHERE d.status <> i.status;
END;
