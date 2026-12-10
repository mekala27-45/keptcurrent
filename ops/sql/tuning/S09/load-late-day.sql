-- S09 setup: statistics stop updating, then a late batch day arrives
ALTER DATABASE kclab SET AUTO_UPDATE_STATISTICS OFF;
DELETE FROM dbo.claim WHERE claim_id > 400000;
INSERT dbo.claim (claim_id, claim_ref, member_id, member_code, provider_id, service_date, billed, status)
SELECT 400000 + claim_id, CONCAT('CLM-L', RIGHT('000000000' + CAST(claim_id AS VARCHAR(10)), 9)), member_id, member_code,
       provider_id, '20261201', billed, 'RECEIVED'
FROM dbo.claim WHERE claim_id <= 60000;
