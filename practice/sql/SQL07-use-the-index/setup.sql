-- SQL07: Make a filter able to use an index
-- Setup the checker runs before your answer. Do not edit.
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = 'ix_drill_claim_ref') CREATE INDEX ix_drill_claim_ref ON dbo.claim (claim_ref);
