-- S02 claims for one member, the procedure
-- Pattern: a hidden type conversion: the NVARCHAR parameter forces a conversion of the VARCHAR column
-- Kind: worked
CREATE OR ALTER PROCEDURE dbo.claims_for_member
    @member_code NVARCHAR(12)
AS
BEGIN
    SET NOCOUNT ON;
    SELECT claim_ref, service_date, billed, status FROM dbo.claim WHERE member_code = @member_code ORDER BY claim_ref;
END;
