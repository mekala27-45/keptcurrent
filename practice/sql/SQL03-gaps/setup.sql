-- SQL03: Find gaps in a sequence
-- Setup the checker runs before your answer. Do not edit.
DROP TABLE IF EXISTS dbo.drill_batch;
CREATE TABLE dbo.drill_batch (batch_no INT NOT NULL PRIMARY KEY);
INSERT dbo.drill_batch (batch_no)
SELECT TOP (300) ROW_NUMBER() OVER (ORDER BY (SELECT NULL)) FROM sys.all_objects;
DELETE FROM dbo.drill_batch WHERE batch_no IN (17, 18, 19, 120, 201, 202, 203, 204, 250);
