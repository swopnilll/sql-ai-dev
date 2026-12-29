---
title: "Error handling: the exam summary"
lede: "TRY…CATCH, the error functions, THROW and RAISERROR, transactions and XACT_ABORT on one page, with the standard pattern and the traps."
mins: 5
quiz:
  - q: "Which error does a TRY…CATCH in the same batch NOT catch?"
    options:
      - "Divide by zero"
      - "A duplicate key"
      - "A syntax error"
    answer: 2
    why: "The batch does not compile, so the TRY block never starts. Severity 20 and higher, and severity 10 and lower, are also not caught."
  - q: "What does ERROR_MESSAGE() return outside a CATCH block?"
    options:
      - "The last error of the session"
      - "NULL"
      - "An empty string"
    answer: 1
    why: "The six error functions have a value only inside CATCH."
  - q: "Which severity does THROW 50001, 'text', 1 raise?"
    options:
      - "10"
      - "16"
      - "The value of the third argument"
    answer: 1
    why: "Always 16. The third argument is the state."
  - q: "XACT_STATE() returns -1 in a CATCH block. What can you do?"
    options:
      - "COMMIT"
      - "Only ROLLBACK"
      - "Continue with more changes"
    answer: 1
    why: "-1 is an open transaction that cannot be committed. 1 is committable, 0 is no transaction."
  - q: "A CATCH block logs the error and has no THROW. What does the application see?"
    options:
      - "The original error"
      - "Error 50000"
      - "No error. The call looks successful"
    answer: 2
    why: "An error that CATCH handles is gone. Add THROW; to send it on."
  - q: "What is the default of XACT_ABORT?"
    options:
      - "OFF"
      - "ON"
      - "ON in a stored procedure, OFF in a batch"
    answer: 0
    why: "OFF. Write SET XACT_ABORT ON at the start of a procedure that changes data in more than one step."
---

# Error handling: the exam summary

The pictures and the questions are in
[the lesson before this one](15-error-handling.md).

## The standard pattern

```sql
SET XACT_ABORT ON;

BEGIN TRY
    BEGIN TRANSACTION;
    -- the statements that change data
    COMMIT TRANSACTION;
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0
        ROLLBACK TRANSACTION;        -- 1. undo

    EXEC dbo.LogError;               -- 2. log, with the ERROR_…() functions

    THROW;                           -- 3. tell the caller
END CATCH;
```

## TRY…CATCH

| | |
|---|---|
| An error in `TRY` | Control jumps to `CATCH`. The rest of `TRY` does not run |
| No error | `CATCH` is skipped |
| `CATCH` ends with no `THROW` | The error is handled. The caller sees **no error** |
| Caught | Severity **11 to 19** |
| Not caught | Severity 0 to 10 (information) |
| Not caught | Severity 20 and higher that closes the connection |
| Not caught at the same level | **Compile errors**: syntax, a missing object. Caught one level up, around `EXEC` |

## The error functions (only in CATCH)

| Function | Returns |
|---|---|
| `ERROR_NUMBER()` | The number: 2627 duplicate key, 8134 divide by zero, 1205 deadlock |
| `ERROR_MESSAGE()` | The full text |
| `ERROR_SEVERITY()` | 0 to 25 |
| `ERROR_STATE()` | The state |
| `ERROR_LINE()` | The line |
| `ERROR_PROCEDURE()` | The procedure or trigger. `NULL` in an ad hoc batch |

Outside `CATCH`: all `NULL`.

## THROW and RAISERROR

```sql
THROW 50001, 'Quantity must be greater than zero.', 1;      -- number, message, state
THROW;                                                      -- the current error again
RAISERROR('Stock %d, requested %d', 16, 1, @Stock, @Qty);   -- message, severity, state, values
```

| | `THROW` | `RAISERROR` |
|---|---|---|
| For new code | **Recommended** | Formatted messages, old code |
| Error number | 50000 or higher, you give it | 50000 for a text message |
| Severity | Always **16** | You choose |
| `%s`, `%d` in the message | No | **Yes** |
| Re-raise the current error | **`THROW;`** | No |
| Goes to `CATCH` | Always | Severity 11 and higher only |
| Semicolon before it | **Required** | No |

## Transactions

| | |
|---|---|
| `@@TRANCOUNT` | The number of open transactions. 0 = none |
| `IF @@TRANCOUNT > 0 ROLLBACK` | Always, in `CATCH` |
| `ROLLBACK` with no transaction | An error itself, and it hides the real one |
| `XACT_STATE()` | 1 = open, can commit. 0 = none. **-1 = open, only `ROLLBACK`** |
| `XACT_ABORT OFF` (default) | Many errors undo only the failed statement |
| `XACT_ABORT ON` | A run-time error rolls back the full transaction and stops the batch |
| Nested procedures | The level that begins the transaction rolls it back. The inner level uses `THROW;` only |

## Which one for the scenario

| The question says | Use |
|---|---|
| "The rest of the batch must not run after an error" | `TRY…CATCH` |
| "Write the error to a table" | The `ERROR_…()` functions in `CATCH`, **before** `THROW` |
| "The application must also get the error" | `THROW;` at the end of `CATCH` |
| "Raise a business rule error with its own number" | `THROW 50001, '…', 1;` |
| "A message with values put in it" | `RAISERROR` with `%s` / `%d` |
| "A warning that must not stop the code" | `RAISERROR` with severity 10 or lower |
| "All statements or none" | A transaction + `ROLLBACK` in `CATCH`, and `SET XACT_ABORT ON` |
| "ROLLBACK request has no corresponding BEGIN TRANSACTION" | Add `IF @@TRANCOUNT > 0` |
| "The error is not caught" | A compile error or a missing object: catch one level up |
| "The procedure reports success but the data is wrong" | A `CATCH` with no `THROW` |

## Traps

| # | The trap | The fact |
|---|---|---|
| 1 | "After the error, the next statement of `TRY` runs" | Control jumps to `CATCH`. |
| 2 | "`TRY…CATCH` catches all errors" | Not compile errors, not severity 20 and higher, not 10 and lower. |
| 3 | `ERROR_NUMBER()` after `END CATCH` | `NULL`. |
| 4 | `THROW;` then the log `INSERT` | The `INSERT` never runs. |
| 5 | `ROLLBACK` with no test | Fails when no transaction is open. |
| 6 | `THROW 500, …` | The number must be 50000 or higher. |
| 7 | "`THROW` lets you set the severity" | Always 16. `RAISERROR` lets you. |
| 8 | "`THROW` formats `%s`" | `RAISERROR` does. |
| 9 | `RAISERROR(…, 10, 1)` in `TRY` | No jump to `CATCH`. |
| 10 | "A failed statement rolls back the transaction" | Not with `XACT_ABORT OFF`, the default. |
| 11 | `ROLLBACK` in the inner procedure | It ends the transaction of the caller too. |
| 12 | A `CATCH` that only prints | The caller gets no error. |
