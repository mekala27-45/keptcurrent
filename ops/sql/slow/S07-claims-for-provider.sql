-- S07 claims for a provider, the procedure
-- Pattern: a procedure hurt by a cached plan: provider 1 holds 40 percent of claims
-- Kind: practice
CREATE OR ALTER PROCEDURE dbo.claims_for_provider
    @provider_id INT
AS
BEGIN
    SET NOCOUNT ON;
    SELECT claim_ref, service_date, billed FROM dbo.claim WHERE provider_id = @provider_id ORDER BY service_date;
END;
