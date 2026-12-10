# House style for procedures

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Every procedure in this lab follows these rules. The practice checkers test them.

1. `SET NOCOUNT ON` first, so no row counts go back to the caller.
2. `SET XACT_ABORT ON`, so any error rolls back the whole transaction.
3. The work sits in `BEGIN TRY ... END TRY`; the `BEGIN CATCH` block rolls back if `@@TRANCOUNT > 0` and then `THROW`s, so the caller sees the original error.
4. A transaction is opened and committed in the same procedure, and is never left open.
5. Parameters have the type of the column they are compared with.
6. One statement per file, a header comment that says what it is, uppercase keywords.

```sql
CREATE OR ALTER PROCEDURE dbo.example
    @claim_id INT
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;
    BEGIN TRY
        BEGIN TRANSACTION;
        UPDATE dbo.claim SET status = 'PAID' WHERE claim_id = @claim_id;
        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        THROW;
    END CATCH;
END;
```
