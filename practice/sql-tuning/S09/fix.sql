-- S09 answer: refresh the statistics after the late load
UPDATE STATISTICS dbo.claim WITH FULLSCAN;
