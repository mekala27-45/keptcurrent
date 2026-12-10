-- S02 tuned: the parameter has the type of the column, so the index on member_code can seek
CREATE OR ALTER PROCEDURE dbo.claims_for_member
    @member_code VARCHAR(12)
AS
BEGIN
    SET NOCOUNT ON;
    SELECT claim_ref, service_date, billed, status FROM dbo.claim WHERE member_code = @member_code ORDER BY claim_ref;
END;
