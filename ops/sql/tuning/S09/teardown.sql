-- S09 teardown: remove the late day and turn statistics back on
DELETE FROM dbo.claim WHERE claim_id > 400000;
ALTER DATABASE kclab SET AUTO_UPDATE_STATISTICS ON;
UPDATE STATISTICS dbo.claim WITH FULLSCAN;
