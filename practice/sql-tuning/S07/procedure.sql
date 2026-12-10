-- S07 answer: compile for the value given, since one provider holds 40 percent of claims
CREATE OR ALTER PROCEDURE dbo.claims_for_provider
    @provider_id INT
AS
BEGIN
    SET NOCOUNT ON;
    SELECT claim_ref, service_date, billed FROM dbo.claim WHERE provider_id = @provider_id ORDER BY service_date
    OPTION (RECOMPILE);
END;
