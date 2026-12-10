-- S06 answer: one statement
CREATE OR ALTER PROCEDURE dbo.close_old_denied
AS
BEGIN
    SET NOCOUNT ON;
    UPDATE dbo.claim SET status = 'CLOSED', updated_at = SYSUTCDATETIME()
    WHERE status = 'DENIED' AND service_date < '20240301';
END;
