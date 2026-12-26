---
title: "Store the embeddings"
lede: The table has an empty vector column, and the model can give a vector for each row. This lesson fills the column in batches, with a loop that stops by itself. The exam shows this loop with one part wrong, or with one part empty.
quiz:
  - q: "The rows exist. Which statement puts a value in the new vector column of each row?"
    options:
      - "INSERT"
      - "UPDATE ... SET"
      - "ALTER TABLE"
    answer: 1
    why: "INSERT adds new rows. UPDATE changes a column of rows that exist."
  - q: "Which condition prevents a second call to the model for rows that are done?"
    options:
      - "WHERE embedding IS NULL"
      - "WHERE embedding IS NOT NULL"
      - "WHERE id > 0"
    answer: 0
    why: "Only rows with no embedding are processed."
  - q: "Which clause limits one UPDATE to 10 rows?"
    options:
      - "UPDATE TOP (10)"
      - "LIMIT 10"
      - "FETCH FIRST 10"
    answer: 0
    why: "UPDATE TOP (n) table SET ..."
  - q: "What does @@ROWCOUNT give?"
    options:
      - "The number of rows in the table"
      - "The number of rows that the last statement changed or returned"
      - "The number of batches"
    answer: 1
    why: "Read it immediately after the statement. The next statement changes it."
  - q: "The loop is WHILE @rows > 0, and @rows is declared with the value 0. What happens?"
    options:
      - "The loop runs one time"
      - "The loop never runs"
      - "An error"
    answer: 1
    why: "The first test is false. Start with a value that is more than 0."
  - q: "Why do you put the loop in a stored procedure?"
    options:
      - "To run it again with one command, or from a schedule"
      - "A loop is only permitted in a procedure"
      - "It makes the model faster"
    answer: 0
    why: "New rows arrive later. The procedure fills only the empty ones."
---

# Store the Embeddings

## 1. UPDATE, not INSERT

```check
{
  "tag": "Predict",
  "q": "The table dbo.Reviews has 105 rows and a new, empty column embedding vector(1536). You want the embedding of each review in that column. A developer writes INSERT INTO dbo.Reviews (embedding) SELECT AI_GENERATE_EMBEDDINGS(...) FROM dbo.Reviews. What is the result, if it runs?",
  "options": [
    "The 105 rows get their embedding",
    "105 NEW rows, with an embedding and no review. The 105 original rows stay empty",
    "The column is deleted"
  ],
  "answer": 1,
  "hints": ["What does INSERT do to the number of rows?", null, "INSERT does not change the structure of a table."],
  "why": "The rows exist. To put a value in a column of an existing row, use UPDATE ... SET."
}
```

```sql
UPDATE dbo.Reviews
SET embedding = AI_GENERATE_EMBEDDINGS(review USE MODEL EmbeddingModel)
WHERE id = 1;
```

## 2. The loop

![An animated loop in the stored procedure. Step 1: select only the rows with a review and no embedding. Step 2: UPDATE TOP (10) takes a batch. Step 3: the embedding model gives one vector for each row. Step 4: @@ROWCOUNT gives the number of rows that changed. Step 5: more than zero, wait and repeat. Zero, stop.](search-3-store-loop.svg)

```sql
CREATE OR ALTER PROCEDURE dbo.UpdateReviewEmbeddings
AS
BEGIN
    DECLARE @rows int = 1;                 -- more than 0, so the loop starts

    WHILE @rows > 0
    BEGIN
        UPDATE TOP (10) dbo.Reviews
        SET embedding = AI_GENERATE_EMBEDDINGS(review USE MODEL EmbeddingModel)
        WHERE embedding IS NULL            -- not done yet
          AND review IS NOT NULL;          -- there is a text to embed

        SET @rows = @@ROWCOUNT;            -- immediately after the UPDATE

        WAITFOR DELAY '00:00:04';
    END;
END;
```

Each part has one task:

| Part | Task |
|---|---|
| `WHERE embedding IS NULL` | Do not pay again for rows that are done. A job that stopped continues from there |
| `AND review IS NOT NULL` | Do not call the model with no text |
| `UPDATE TOP (10)` | A small batch, so no time-out and no limit error |
| `@@ROWCOUNT` | The number of rows that the `UPDATE` changed |
| `WHILE @rows > 0` | Stop when a pass changes no row |

```check
{
  "tag": "Exam style",
  "q": "Complete the statement so that each pass processes a maximum of 50 rows: UPDATE ____ dbo.Products SET embedding = AI_GENERATE_EMBEDDINGS(Description USE MODEL EmbeddingModel) WHERE embedding IS NULL;",
  "options": [
    "TOP (50)",
    "LIMIT 50",
    "FIRST 50"
  ],
  "answer": 0,
  "hints": [null, "LIMIT is not T-SQL.", "That is not T-SQL."],
  "why": "UPDATE TOP (n). The parentheses are necessary in an UPDATE."
}
```

```check
{
  "tag": "Exam style",
  "q": "A developer removes 'WHERE embedding IS NULL' from the loop, but keeps UPDATE TOP (10) and WHILE @rows > 0. What happens?",
  "options": [
    "The loop is faster",
    "Each pass updates 10 rows again, @@ROWCOUNT is always 10, and the loop never stops",
    "The loop stops after one pass"
  ],
  "answer": 1,
  "hints": ["Faster, and to which end?", null, "@@ROWCOUNT is 10, so the condition stays true."],
  "why": "The filter has two tasks: it prevents repeated calls, AND it makes the count go to 0. With no filter, there is always a row to update."
}
```

## 3. Two traps with @@ROWCOUNT

![An animation of 105 rows in batches of 10. Passes 1 to 10 give @@ROWCOUNT 10. Pass 11 gives 5. Pass 12 gives 0 and the loop stops. Wrong: the variable starts at 0, so the first test is false and the loop never runs. Correct: a start value that is more than 0.](search-4-rowcount-run.svg)

```check
{
  "tag": "Exam style",
  "q": "A procedure has: DECLARE @rows int = 0; WHILE @rows > 0 BEGIN UPDATE TOP (10) ... ; SET @rows = @@ROWCOUNT; END. It completes with no error in less than one second. How many embeddings did it make?",
  "options": [
    "All of them",
    "10",
    "0"
  ],
  "answer": 2,
  "hints": ["Less than one second, for calls to a model?", "The UPDATE is inside the loop. Did the loop start?", null],
  "why": "0 > 0 is false at the first test. 'Commands completed successfully' does not mean that work was done."
}
```

```check
{
  "tag": "Exam style",
  "q": "In the loop, a developer moves the lines to this order: UPDATE TOP (10) ...; then WAITFOR DELAY '00:00:04'; then SET @rows = @@ROWCOUNT. What is the effect?",
  "options": [
    "No effect",
    "@@ROWCOUNT now gives the result of WAITFOR, which is 0, so the loop stops after the first batch",
    "The delay is two times as long"
  ],
  "answer": 1,
  "hints": ["@@ROWCOUNT is about the LAST statement. Which one is that now?", null, "The delay is the same."],
  "why": "Each statement sets @@ROWCOUNT again. Save it in a variable in the line directly after the statement that you want to count."
}
```

## 4. In a real application

In the ordering app, products change each day. The same procedure
keeps the vectors correct, with no special code:

| Event in the app | What the team does | What the procedure does |
|---|---|---|
| A new product | Nothing more. The row has `embedding` = `NULL` | Fills it at the next run |
| The description changes | The `UPDATE` of the description also sets `embedding = NULL` | Makes the embedding again |
| The price changes | Nothing. The price is not in the embedding | Nothing |
| Each night | A schedule runs `EXEC dbo.UpdateProductEmbeddings` | Processes only the empty rows |

```check
{
  "tag": "Exam style",
  "q": "A manager corrects the description of 40 products. The search still finds them by the OLD text. The nightly procedure ran, and it updates rows WHERE embedding IS NULL. What is missing?",
  "options": [
    "The statement that changes the description must also set embedding = NULL",
    "A larger batch size",
    "A second external model"
  ],
  "answer": 0,
  "hints": [null, "The 40 rows are not selected at all. The size is not the problem.", "The model is correct."],
  "why": "The rows have an embedding, so the filter skips them. An embedding that describes an old text is stale. Mark it empty when the text changes."
}
```

```check
{
  "tag": "Exam style",
  "q": "The first run of the procedure on 2 million products stops after 6 hours because of a network problem. 1.2 million rows are done. What do you do?",
  "options": [
    "Set all embeddings to NULL and start again",
    "Run the procedure again. It continues with the 800,000 rows that are empty",
    "Drop and create the vector column"
  ],
  "answer": 1,
  "hints": ["That deletes 6 hours of paid work.", null, "That also deletes the work that is done."],
  "why": "Each batch is stored when it completes. The filter IS NULL makes the procedure safe to run again at any time."
}
```

> [!WARNING]
> **Exam traps**
>
> - Rows exist → **`UPDATE … SET`**, not `INSERT`.
> - **`WHERE embedding IS NULL`**: no repeated calls, and the loop
>   can end.
> - **`AND text IS NOT NULL`**: nothing to embed, no call.
> - **`UPDATE TOP (n)`**: the batch.
> - **`@@ROWCOUNT`**: rows of the **last** statement. Save it
>   **immediately**.
> - `WHILE @rows > 0` needs a start value **more than 0**.
> - "Completed successfully" in no time = the loop did not run.
> - Put it in a **stored procedure**: run it again, or on a
>   schedule.

Next: [VECTOR_NORMALIZE and VECTORPROPERTY](/learn/intelligent-search/vector-normalize-and-vectorproperty).

## Key takeaways

- Fill the column with `UPDATE`, in batches.
- The filter on empty rows makes the job cheap and safe to repeat.
- The loop stops when a pass changes 0 rows.
- When the text changes, mark the embedding empty.
