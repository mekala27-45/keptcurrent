-- SQL06: Replace a cursor
-- Setup the checker runs before your answer. Do not edit.
DROP TABLE IF EXISTS dbo.drill_provider_total;
CREATE TABLE dbo.drill_provider_total (provider_id INT NOT NULL PRIMARY KEY, claims INT NOT NULL, billed DECIMAL(14,2) NOT NULL);
