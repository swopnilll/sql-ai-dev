---
title: "Table triggers, and how to select an embedding maintenance method"
lede: The simplest way to react to a change is inside the table itself. A trigger. This lesson uses one to empty the embedding when the text changes. Then it puts all the methods of this section in one table, because the exam asks you to select one for a need.
quiz:
  - q: "Which type of trigger adds an action after the original statement?"
    options:
      - "AFTER (also written FOR)"
      - "INSTEAD OF"
    answer: 0
    why: "INSTEAD OF replaces the statement. AFTER runs after it."
  - q: "Which special table has the new version of the rows in an UPDATE trigger?"
    options:
      - "inserted"
      - "deleted"
      - "updated"
    answer: 0
    why: "inserted = new values. deleted = old values. There is no table 'updated'."
  - q: "What does IF UPDATE(review) test in a trigger?"
    options:
      - "That the statement updated the column review"
      - "That the table has a column review"
      - "That the review is not NULL"
    answer: 0
    why: "It is true when the column was in the SET of the statement (or in an INSERT)."
  - q: "A row is deleted. Must the trigger make a new embedding?"
    options:
      - "No. The row is gone"
      - "Yes"
    answer: 0
    why: "Only INSERT and UPDATE of the text need an embedding."
  - q: "After an INSERT of a new row, what is in the vector column before the procedure runs?"
    options:
      - "NULL"
      - "A vector of zeros"
      - "The embedding of the last row"
    answer: 0
    why: "It is empty already, so the insert trigger only runs the procedure."
  - q: "Why does the trigger not run in an endless loop when the procedure updates the vector column?"
    options:
      - "IF UPDATE(review) is false for that update, so the trigger does nothing"
      - "Triggers run only one time each day"
      - "The procedure turns the trigger off"
    answer: 0
    why: "The second UPDATE changes the embedding, not the review."
---

# Table Triggers, and How to Select an Embedding Maintenance Method

## 1. The missing link

The procedure of an earlier lesson fills each row `WHERE embedding
IS NULL AND review IS NOT NULL`. So one thing is still necessary:
**when the text changes, the embedding must become NULL**.

```check
{
  "tag": "Predict",
  "q": "You want the database itself to empty the embedding each time an application updates the column review. The update must still occur. Do you want an action that runs IN PLACE OF the update, or AFTER it?",
  "options": [
    "In place of it",
    "After it",
    "Before the table is made"
  ],
  "answer": 1,
  "hints": ["Then the review is not updated, unless the trigger does the update itself.", null, "A trigger belongs to a table that exists."],
  "why": "You want the update AND one more action. That is an AFTER trigger. An INSTEAD OF trigger replaces the statement."
}
```

| Trigger type | Effect |
|---|---|
| **`AFTER`** (the same as **`FOR`**) | Runs an additional action **after** the insert, update or delete |
| **`INSTEAD OF`** | **Replaces** the insert, update, delete or merge. The original statement does not run |

Inside a trigger, two special tables exist:

| Table | Has |
|---|---|
| **`inserted`** | The **new** version of the rows (INSERT and UPDATE) |
| **`deleted`** | The **old** version of the rows (DELETE and UPDATE) |

## 2. The update trigger

![An animated picture. Step 1: the application updates the column review. Step 2: the AFTER UPDATE trigger runs. Step 3: IF UPDATE(review) is true. Step 4: the trigger sets the embedding to NULL for the ids in the table inserted. Step 5: it runs the procedure that fills empty embeddings, which is a second UPDATE, so the trigger runs again. Step 6: this time review was not updated, the test is false, and the trigger stops.](chg-8-trigger-loop.svg)

```sql
CREATE TRIGGER dbo.trg_Reviews_Update
ON dbo.Reviews
AFTER UPDATE
AS
BEGIN
    IF UPDATE(review)                          -- only when the text changed
    BEGIN
        UPDATE dbo.Reviews
        SET embedding = NULL
        WHERE id IN (SELECT id FROM inserted); -- the rows of this statement

        EXEC dbo.UpdateReviewEmbeddings;       -- fills the empty embeddings
    END
END;
```

```check
{
  "tag": "Exam style",
  "q": "The trigger has no IF UPDATE(review). It always sets embedding = NULL and runs the procedure. The procedure updates the embedding column of dbo.Reviews. What happens?",
  "options": [
    "It works the same",
    "The update by the procedure fires the trigger again, which empties the embedding again and runs the procedure again: a loop",
    "The trigger is deleted"
  ],
  "answer": 1,
  "hints": ["The procedure runs an UPDATE on the same table. What does an UPDATE fire?", null, "A trigger is not deleted by its own action."],
  "why": "An action of a trigger on its own table can fire the trigger again. The test on the column stops it: the procedure changes the embedding, not the review."
}
```

```check
{
  "tag": "Exam style",
  "q": "An UPDATE statement changes the review of 50 rows. The trigger must empty the embedding of exactly those 50 rows. Which condition?",
  "options": [
    "WHERE id IN (SELECT id FROM inserted)",
    "WHERE id = @@IDENTITY",
    "No WHERE clause"
  ],
  "answer": 0,
  "hints": [null, "That is one value, of the last identity insert.", "Then all the rows of the table lose their embedding, and all must be paid again."],
  "why": "A trigger runs one time for a statement, not one time for a row. The table inserted has all the rows of the statement."
}
```

```check
{
  "tag": "Exam style",
  "q": "A developer uses INSTEAD OF UPDATE in place of AFTER UPDATE, with the same body. An application updates a review. What is the result?",
  "options": [
    "The review is updated and the embedding is made again",
    "The review is NOT updated, because the trigger replaced the statement",
    "A syntax error"
  ],
  "answer": 1,
  "hints": ["The body of the trigger changes only the embedding.", null, "INSTEAD OF UPDATE is valid."],
  "why": "INSTEAD OF runs the trigger in place of the statement. The original update never occurs."
}
```

## 3. Insert and delete

```sql
CREATE TRIGGER dbo.trg_Reviews_Insert
ON dbo.Reviews
AFTER INSERT
AS
BEGIN
    EXEC dbo.UpdateReviewEmbeddings;     -- the new row has embedding = NULL already
END;
```

| Statement | What the trigger must do |
|---|---|
| `INSERT` | Run the procedure. The embedding is NULL already |
| `UPDATE` of the text | Set the embedding to NULL, then run the procedure |
| `UPDATE` of a different column | **Nothing** |
| `DELETE` | **Nothing**. The row and its vector are gone |

## 4. All the methods, in one table

| Method | Where | Gives or does | Select it when |
|---|---|---|---|
| **Table trigger** | In the database | Runs T-SQL in the same transaction, **immediately** | A simple reaction in T-SQL, with no other service |
| **Change tracking** | In the database | **That** a row changed (key, version). Lightweight | A job needs the keys of the changed rows |
| **Change data capture** | In the database | The change **with old and new data** | History or audit in SQL |
| **Change event streaming** | Out to Azure Event Hubs | Each change as an **event**, near real time | Many consumers outside the database, no polling |
| **Azure Functions** + SQL trigger binding | Outside | **Your code** runs on a change. Needs change tracking | Custom logic, developers |
| **Azure Logic Apps** | Outside | A **no-code** workflow. Needs a `rowversion` column, and polls | A simple action, no programmers |

```check
{
  "tag": "Exam style",
  "q": "Embedding maintenance for one table. Requirements: all in T-SQL, no Azure service other than the model, and the embedding must be emptied in the same transaction as the change of the text. Which method?",
  "options": [
    "An AFTER UPDATE table trigger",
    "Azure Logic Apps",
    "Change event streaming"
  ],
  "answer": 0,
  "hints": [null, "That is a service outside the database, and it polls.", "That sends events out to Event Hubs."],
  "why": "In the database, in T-SQL, in the same transaction: a trigger."
}
```

```check
{
  "tag": "Exam style",
  "q": "Embedding maintenance for a table with 5,000 text changes each minute at busy hours. The write statements of the application must stay fast, and the embeddings can be some minutes late. Which design?",
  "options": [
    "A trigger that calls the model for each statement",
    "Change tracking, and a job that processes the changed keys each few minutes",
    "A logic app with a 1 second interval"
  ],
  "answer": 1,
  "hints": ["Then each write of the application waits for a call to the model.", null, "Polling each second, with a designer workflow for each row, is expensive and slow at this volume."],
  "why": "A trigger runs inside the transaction of the application, so slow work in it makes each write slow. Change tracking adds very little, and the job does the slow work later, in batches."
}
```

## 5. In a real application

The ordering app uses a small version of the trigger: it only
**marks** the row. The slow part runs outside the transaction.

```sql
CREATE TRIGGER dbo.trg_Products_Text
ON dbo.Products
AFTER UPDATE
AS
BEGIN
    IF UPDATE(Description) OR UPDATE(Name)
        UPDATE dbo.Products
        SET embedding = NULL
        WHERE ProductID IN (SELECT ProductID FROM inserted);
END;
-- a scheduled job runs EXEC dbo.UpdateProductEmbeddings each few minutes
```

A customer who saves a product does not wait for a model. If the
model has a problem, the save still works, and the embedding is made
at the next run.

```check
{
  "tag": "Exam style",
  "q": "A trigger on dbo.Products calls the embedding model directly. One afternoon the model deployment is unavailable for 10 minutes. What do the users of the application see when they save a product?",
  "options": [
    "Nothing. Triggers are separate from the statement",
    "The save is slow or fails, because the trigger is part of the transaction of the UPDATE",
    "The product is saved with a wrong embedding"
  ],
  "answer": 1,
  "hints": ["A trigger runs inside the transaction of the statement that fired it.", null, "The call fails. It does not return a wrong vector."],
  "why": "An error in a trigger rolls back the statement. Keep the trigger small: mark the row, and let a job call the model."
}
```

> [!WARNING]
> **Exam traps**
>
> - **`AFTER`** = **`FOR`** = an additional action after the
>   statement. **`INSTEAD OF`** = replaces it.
> - **`inserted`** = new rows. **`deleted`** = old rows.
> - A trigger runs **one time for a statement**, with all its rows.
> - **`IF UPDATE(column)`**: react only to a change of that column,
>   and **prevent a loop**.
> - Text changed → **embedding = NULL** → the procedure fills it.
> - `INSERT`: the embedding is NULL already. `DELETE`: nothing to
>   do.
> - A trigger is **in the transaction**: slow work in it makes each
>   write slow.
> - Select a method: **T-SQL, immediate** → trigger. **Keys** →
>   change tracking. **History with data** → CDC. **Real time, many
>   consumers** → CES. **Code** → Functions. **No code** → Logic
>   Apps.

## Key takeaways

- A trigger is the reaction inside the table.
- AFTER adds. INSTEAD OF replaces.
- Test the column, or the trigger reacts to its own work.
- Six methods. Read the need: where, how fast, with or without
  data, with or without code.
