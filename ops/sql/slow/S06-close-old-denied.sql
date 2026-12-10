-- S06 close old denied claims
-- Pattern: a cursor that should be one statement
-- Kind: practice
CREATE OR ALTER PROCEDURE dbo.close_old_denied
AS
BEGIN
    SET NOCOUNT ON;
    DECLARE @claim_id INT;
    DECLARE old_denied CURSOR LOCAL FAST_FORWARD FOR
        SELECT claim_id FROM dbo.claim WHERE status = 'DENIED' AND service_date < '20240301';
    OPEN old_denied;
    FETCH NEXT FROM old_denied INTO @claim_id;
    WHILE @@FETCH_STATUS = 0
    BEGIN
        UPDATE dbo.claim SET status = 'CLOSED', updated_at = SYSUTCDATETIME() WHERE claim_id = @claim_id;
        FETCH NEXT FROM old_denied INTO @claim_id;
    END;
    CLOSE old_denied;
    DEALLOCATE old_denied;
END;
