-- SQL05: Fix a trigger
-- Check the checker runs after your answer. Do not edit.
BEGIN TRANSACTION;
INSERT dbo.payment (payment_id, claim_id, paid_date, paid) VALUES (980001, 3004, '20261201', 1.00), (980002, 3008, '20261201', 1.00), (980003, 3012, '20261201', 1.00);
DECLARE @paid INT = (SELECT COUNT(*) FROM dbo.claim WHERE claim_id IN (3004, 3008, 3012) AND status = 'PAID');
ROLLBACK TRANSACTION;
DROP TRIGGER IF EXISTS dbo.trg_drill_payment;
SELECT CASE WHEN @paid = 3 THEN 1 ELSE 0 END AS ok, CONCAT(@paid, ' of 3 claims marked PAID by one insert') AS detail;
