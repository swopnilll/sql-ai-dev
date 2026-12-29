---
title: "Error handling with TRY…CATCH"
lede: "A statement fails in the middle of a job. Does the rest run? Is half of the change saved? Who is told? TRY…CATCH, THROW and a rollback answer the three questions. The exam asks what is caught, what THROW and RAISERROR do, and how to keep a transaction all or nothing."
quiz:
  - q: "A statement in a TRY block raises an error of severity 16. What runs next?"
    options:
      - "The next statement of the TRY block"
      - "The first statement of the CATCH block"
      - "Nothing, the batch stops"
    answer: 1
    why: "Control jumps to CATCH. The rest of the TRY block does not run."
  - q: "What does THROW; with no arguments do, in a CATCH block?"
    options:
      - "It raises error 50000"
      - "It raises the original error again"
      - "It clears the error"
    answer: 1
    why: "The same error number, message and line go to the caller."
  - q: "What is the lowest error number that you can use in THROW?"
    options:
      - "1"
      - "50000"
      - "100000"
    answer: 1
    why: "Numbers below 50000 are for the system. A user-defined error is 50000 or higher."
  - q: "Why do you test @@TRANCOUNT > 0 before ROLLBACK in a CATCH block?"
    options:
      - "ROLLBACK with no open transaction is an error itself"
      - "ROLLBACK is slow"
      - "@@TRANCOUNT starts the rollback"
    answer: 0
    why: "The error can come before BEGIN TRANSACTION, or the transaction can be rolled back already."
  - q: "What does SET XACT_ABORT ON do?"
    options:
      - "It hides the errors"
      - "A run-time error rolls back the full transaction"
      - "It starts a transaction automatically"
    answer: 1
    why: "With OFF, many errors undo only the statement that failed, and the transaction stays open."
  - q: "Which one puts values in a message with %s and %d?"
    options:
      - "THROW"
      - "RAISERROR"
      - "ERROR_MESSAGE()"
    answer: 1
    why: "RAISERROR formats in the printf style. THROW takes a finished message text."
---

# Error Handling with TRY…CATCH

## 1. The problem: a statement fails

The ordering app places an order in two steps: take one item from the
stock, then insert the order item.

```check
{
  "tag": "Predict",
  "q": "BEGIN TRANSACTION; UPDATE Stock (works); INSERT OrderItems (fails: duplicate key); COMMIT; There is no error handling, and the settings are the defaults. What is in the database after it?",
  "options": [
    "Nothing changed. The transaction was rolled back",
    "The stock is reduced, and there is no order item",
    "The stock is reduced, and the order item is inserted"
  ],
  "answer": 1,
  "hints": ["A duplicate key error undoes only the statement that failed. Nobody said ROLLBACK.", null, "The INSERT failed. Its row is not there."],
  "why": "By default, this kind of error ends the statement, not the transaction. The batch goes on, COMMIT runs, and half of the change is saved. You need code that reacts to the error."
}
```

## 2. TRY…CATCH

```sql
BEGIN TRY
    SELECT 1 / 0;                      -- error 8134
    PRINT 'This line does not run';
END TRY
BEGIN CATCH
    PRINT 'An error occurred';
END CATCH;
```

![Two runs of the same code. With no error, the TRY block runs and the CATCH block is skipped. With an error in statement 2, statement 3 never runs and control jumps to the CATCH block.](err-1-try-catch-flow.svg)

The `CATCH` block must come directly after `END TRY`. If it finishes with no
new error, the code after `END CATCH` runs: the error was **handled**, and
the caller sees nothing.

### What is caught

![A scale of error severity. 0 to 10 is information and CATCH does not run. 11 to 19 is errors and they are caught. 20 to 25 is fatal, the connection closes and the error is not caught. A syntax error and a missing table are caught only one level up.](err-2-what-is-caught.svg)

```check
{
  "tag": "Exam style",
  "q": "BEGIN TRY  SELECT * FROM dbo.TableThatDoesNotExist;  END TRY  BEGIN CATCH  PRINT 'caught';  END CATCH;  The table does not exist. What happens?",
  "options": [
    "'caught' is printed",
    "The error goes to the client. This CATCH block does not run",
    "The statement returns no rows"
  ],
  "answer": 1,
  "hints": ["A name that cannot be resolved is not caught at the same level.", null, "A missing table is an error, not an empty result."],
  "why": "Compile errors and missing objects are not caught by a TRY…CATCH in the same batch. Put the statement in a procedure and call it with EXEC inside TRY: then the CATCH one level up gets the error."
}
```

## 3. What went wrong: the error functions

Inside `CATCH`, six functions describe the error.

| Function | Returns | Example |
|---|---|---|
| `ERROR_NUMBER()` | The number | 2627 = duplicate key, 8134 = divide by zero |
| `ERROR_MESSAGE()` | The full text | |
| `ERROR_SEVERITY()` | The severity, 0 to 25 | 16 |
| `ERROR_STATE()` | The state number | |
| `ERROR_LINE()` | The line of the error | |
| `ERROR_PROCEDURE()` | The procedure or trigger | `NULL` in an ad hoc batch |

```sql
BEGIN CATCH
    INSERT INTO dbo.ErrorLog (ErrorTime, ErrorNumber, ErrorProcedure, ErrorLine, ErrorMessage)
    VALUES (SYSDATETIME(), ERROR_NUMBER(),
            ISNULL(ERROR_PROCEDURE(), 'Ad hoc query'), ERROR_LINE(), ERROR_MESSAGE());

    THROW;                                  -- then tell the caller
END CATCH;
```

Outside a `CATCH` block, all six return **`NULL`**. So **log first, then
`THROW`**: `THROW` leaves the block.

```check
{
  "tag": "Exam style",
  "q": "A procedure must write each error to dbo.ErrorLog, and the application must also get the error. In which order are the two steps in the CATCH block?",
  "options": [
    "INSERT into dbo.ErrorLog, then THROW",
    "THROW, then INSERT into dbo.ErrorLog",
    "The order makes no difference"
  ],
  "answer": 0,
  "hints": [null, "THROW leaves the CATCH block. The INSERT after it never runs.", "It does: nothing after THROW runs."],
  "why": "THROW sends control to the caller. All work, such as the log row, must be done before it."
}
```

## 4. Transactions: all or nothing

![Place an order in two steps. With no error handling, the failed insert is undone but the COMMIT still runs: half a change is saved. With TRY…CATCH and ROLLBACK, the stock is back at 10: all or nothing.](err-3-transaction.svg)

```sql
BEGIN TRY
    BEGIN TRANSACTION;

    UPDATE dbo.Products SET Stock = Stock - 1 WHERE ProductID = 680;
    INSERT INTO dbo.OrderItems (OrderID, ProductID, Qty) VALUES (5001, 680, 1);

    COMMIT TRANSACTION;
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0
        ROLLBACK TRANSACTION;

    THROW;
END CATCH;
```

`@@TRANCOUNT` is the number of open transactions of the connection. The
test is necessary for three reasons:

| Why the test | |
|---|---|
| The error came **before** `BEGIN TRANSACTION` | No transaction is open |
| Some errors roll back the transaction **before** `CATCH` runs | It is closed already |
| `ROLLBACK` with no open transaction | A new error: *The ROLLBACK TRANSACTION request has no corresponding BEGIN TRANSACTION* |

```check
{
  "tag": "Exam style",
  "q": "A CATCH block has only ROLLBACK TRANSACTION; and then THROW;. A parameter check at the top of the TRY block, before BEGIN TRANSACTION, raises an error. What does the caller get?",
  "options": [
    "The error of the parameter check",
    "A different error: ROLLBACK TRANSACTION request has no corresponding BEGIN TRANSACTION",
    "No error"
  ],
  "answer": 1,
  "hints": ["THROW never runs. The ROLLBACK before it fails.", null, "An error in a CATCH block goes to the caller."],
  "why": "No transaction is open, so ROLLBACK raises its own error and hides the real one. Write IF @@TRANCOUNT > 0 before ROLLBACK."
}
```

## 5. Raise your own error: THROW

```sql
IF @Quantity <= 0
    THROW 50001, 'Quantity must be greater than zero.', 1;
```

| Argument | Rule |
|---|---|
| Error number | **50000 or higher** |
| Message | A finished text. No `%s` formatting |
| State | A small number that you choose, to mark the place in the code |
| Severity | Not an argument. It is always **16** |

| Form | Does |
|---|---|
| `THROW 50001, 'text', 1;` | Raises a new error |
| `THROW;` | Raises the **current error again**. Only in a `CATCH` block |

The statement before `THROW` must end with a **semicolon**.

```check
{
  "tag": "Exam style",
  "q": "A procedure must refuse a negative quantity with its own error, which the application can recognize by its number. Which statement is correct?",
  "options": [
    "THROW 50001, 'Quantity must be greater than zero.', 1;",
    "THROW 8134, 'Quantity must be greater than zero.', 1;",
    "THROW 'Quantity must be greater than zero.';"
  ],
  "answer": 0,
  "hints": [null, "8134 is a system error number. Yours must be 50000 or higher.", "THROW takes three arguments, or none."],
  "why": "Number (50000 or higher), message, state."
}
```

## 6. RAISERROR

```sql
RAISERROR('Insufficient stock for product "%s". Available: %d, Requested: %d',
          16,              -- severity
          1,               -- state
          @ProductName, @CurrentStock, @RequestedQty);
```

| | `THROW` | `RAISERROR` |
|---|---|---|
| Recommended for new code | **Yes** | For formatted messages and old code |
| Severity | Always 16 | **You choose** |
| Message with `%s`, `%d` | No | **Yes** |
| Raise the current error again | `THROW;` | No. You must build it from the error functions |
| Error number | You give it, 50000 or higher | 50000 for a text message |
| Jumps to `CATCH` | Always | Only with severity **11 or higher** |

```check
{
  "tag": "Exam style",
  "q": "Inside a TRY block: RAISERROR('Stock is low', 10, 1); What happens?",
  "options": [
    "Control jumps to the CATCH block",
    "The message is sent, and the next statement of the TRY block runs",
    "The connection closes"
  ],
  "answer": 1,
  "hints": ["Severity 10 is information, not an error.", null, "That is severity 20 and higher."],
  "why": "Severity 0 to 10 is a message for the client. TRY…CATCH reacts to severity 11 and higher."
}
```

## 7. Nested procedures

![An error passes up through three levels. The inner procedure only re-throws. The outer procedure, which started the transaction, rolls it back, logs the error and re-throws. The application gets the original error.](err-4-nested.svg)

```sql
CREATE PROCEDURE dbo.InnerProcedure AS
BEGIN TRY
    UPDATE dbo.AnotherTable SET Column2 = 'Value';
END TRY
BEGIN CATCH
    THROW;                       -- no ROLLBACK here
END CATCH;
```

The level that **began** the transaction is the level that **rolls it
back**. A `ROLLBACK` in the inner procedure ends the transaction of the
outer procedure too, and the outer code then runs with no transaction.

## 8. SET XACT_ABORT ON

| `XACT_ABORT` | A run-time error in a transaction |
|---|---|
| `OFF` (the default) | Often undoes **only the statement**. The transaction stays open |
| `ON` | Rolls back the **full transaction** and stops the batch |

```sql
SET XACT_ABORT ON;

BEGIN TRY
    BEGIN TRANSACTION;
    EXEC dbo.ReduceStock  @ProductID = 680;
    EXEC dbo.AddOrderItem @OrderID = 5001, @ProductID = 680;
    COMMIT TRANSACTION;
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0
        ROLLBACK TRANSACTION;
    EXEC dbo.LogError;
    THROW;
END CATCH;
```

The two work together: `XACT_ABORT ON` makes sure that no error leaves half
a transaction, and `TRY…CATCH` lets you log and clean up. It is the
recommended start of a stored procedure that changes data in more than one
step.

```check
{
  "tag": "Exam style",
  "q": "A stored procedure runs three UPDATE statements in one transaction and has no TRY…CATCH. The second UPDATE fails on a CHECK constraint, and the first and third are committed. You can add ONE line. Which one makes the procedure all or nothing?",
  "options": [
    "SET XACT_ABORT ON; at the start",
    "SET NOCOUNT ON; at the start",
    "PRINT ERROR_MESSAGE(); at the end"
  ],
  "answer": 0,
  "hints": [null, "That stops the 'rows affected' messages. It has no effect on errors.", "Outside a CATCH block, ERROR_MESSAGE() is NULL, and printing changes nothing."],
  "why": "With XACT_ABORT ON, the constraint error rolls back the full transaction and stops the batch. No TRY…CATCH is necessary for that."
}
```

> [!WARNING]
> **Exam traps**
>
> - An error in `TRY` → the **rest of `TRY` does not run**.
> - Caught: severity **11 to 19**. Not caught: 0 to 10, 20 and higher,
>   **compile errors** and missing objects at the same level.
> - The `ERROR_…()` functions work **only in `CATCH`**. Outside: `NULL`.
> - **Log, then `THROW`**.
> - **`IF @@TRANCOUNT > 0`** before `ROLLBACK`.
> - `THROW`: number **50000 or higher**, severity always **16**, `THROW;`
>   re-raises.
> - `RAISERROR`: `%s` / `%d`, you choose the severity. Severity 10 does
>   **not** go to `CATCH`.
> - A `CATCH` with no `THROW` **hides** the error from the caller.
> - `XACT_ABORT` is **`OFF`** by default: a failed statement does not undo
>   the transaction.
> - The level that begins the transaction rolls it back.

Next: [the same facts on one page](16-error-handling-exam-summary.md).
