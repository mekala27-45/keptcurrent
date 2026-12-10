-- keptcurrent SQL lab: generated rows, the same rows every time. Enough rows for plans to matter.
-- Provider 1 holds about 40 percent of the claims, so a plan cached for a small provider hurts it.
SET NOCOUNT ON;
USE kclab;
GO
WITH n AS (
    SELECT TOP (400000) ROW_NUMBER() OVER (ORDER BY (SELECT NULL)) AS i
    FROM sys.all_objects a CROSS JOIN sys.all_objects b CROSS JOIN sys.all_objects c
)
SELECT i INTO #n FROM n;
CREATE UNIQUE CLUSTERED INDEX cx ON #n (i);

INSERT dbo.provider (provider_id, provider_code, name, specialty, state_code)
SELECT i, CONCAT('PRV', RIGHT('0000' + CAST(i AS VARCHAR(10)), 4)), CONCAT(N'Provider ', i),
       CHOOSE(1 + i % 5, 'primary care', 'cardiology', 'radiology', 'dermatology', 'orthopedics'),
       CHOOSE(1 + i % 4, 'NJ', 'NY', 'PA', 'CT')
FROM #n WHERE i <= 2000;

INSERT dbo.member (member_id, member_code, plan_code, birth_year, state_code)
SELECT i, CONCAT('M', RIGHT('000000' + CAST(i AS VARCHAR(10)), 6)),
       CHOOSE(1 + i % 3, 'GOLD', 'SILVER', 'BRONZE'), 1940 + i % 70, CHOOSE(1 + i % 4, 'NJ', 'NY', 'PA', 'CT')
FROM #n WHERE i <= 50000;

INSERT dbo.claim (claim_id, claim_ref, member_id, member_code, provider_id, service_date, billed, status)
SELECT i,
       CONCAT('CLM-', RIGHT('0000000000' + CAST(i AS VARCHAR(10)), 10)),
       1 + (i * 7919) % 50000,
       CONCAT('M', RIGHT('000000' + CAST(1 + (i * 7919) % 50000 AS VARCHAR(10)), 6)),
       CASE WHEN i % 5 < 2 THEN 1 ELSE 2 + (i * 104729) % 1999 END,
       DATEADD(DAY, (i * 37) % 1096, '2024-01-01'),
       CAST(20 + (i * 131) % 98000 / 100.0 AS DECIMAL(12,2)),
       CHOOSE(1 + i % 4, 'RECEIVED', 'ADJUDICATED', 'PAID', 'DENIED')
FROM #n;

INSERT dbo.payment (payment_id, claim_id, paid_date, paid)
SELECT i, 1 + (i * 15485863) % 400000, DATEADD(DAY, (i * 13) % 1096, '2024-01-15'),
       CAST(10 + (i * 97) % 90000 / 100.0 AS DECIMAL(12,2))
FROM #n WHERE i <= 350000;

DROP TABLE #n;
UPDATE STATISTICS dbo.claim WITH FULLSCAN;
UPDATE STATISTICS dbo.payment WITH FULLSCAN;
GO
