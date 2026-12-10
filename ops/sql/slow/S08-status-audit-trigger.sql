-- S08 audit of claim status changes
-- Pattern: a trigger that assumes one row
-- Kind: practice
CREATE OR ALTER TRIGGER dbo.trg_claim_status
ON dbo.claim
AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    DECLARE @claim_id INT, @old VARCHAR(12), @new VARCHAR(12);
    SELECT @claim_id = i.claim_id, @new = i.status FROM inserted AS i;
    SELECT @old = d.status FROM deleted AS d WHERE d.claim_id = @claim_id;
    IF @old <> @new
        INSERT dbo.claim_audit (claim_id, old_status, new_status) VALUES (@claim_id, @old, @new);
END;
