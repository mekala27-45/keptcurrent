-- S08 check: a status change on ten claims must leave ten audit rows
BEGIN TRANSACTION;
DECLARE @before INT = (SELECT COUNT(*) FROM dbo.claim_audit);
UPDATE dbo.claim SET status = 'REVIEW' WHERE claim_id BETWEEN 1001 AND 1010;
DECLARE @after INT = (SELECT COUNT(*) FROM dbo.claim_audit);
ROLLBACK TRANSACTION;
SELECT CASE WHEN @after - @before = 10 THEN 1 ELSE 0 END AS ok, CONCAT(@after - @before, ' audit rows for 10 changed claims') AS detail;
