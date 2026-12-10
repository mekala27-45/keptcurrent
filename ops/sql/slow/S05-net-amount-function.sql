-- S05 net amount function
-- Pattern: a scalar function in a filter
-- Kind: practice
CREATE OR ALTER FUNCTION dbo.fn_net_amount (@billed DECIMAL(12,2), @provider_id INT)
RETURNS DECIMAL(12,2)
AS
BEGIN
    DECLARE @fee DECIMAL(12,2) = (SELECT CASE WHEN specialty = 'radiology' THEN 12.50 ELSE 5.00 END
                                  FROM dbo.provider WHERE provider_id = @provider_id);
    RETURN @billed * 0.8 - @fee;
END;
