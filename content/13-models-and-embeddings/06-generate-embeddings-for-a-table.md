---
title: "Generate embeddings for a table"
lede: One call to the model for one text is easy. A table has thousands of rows, each row is a call, and the deployment has a limit. This lesson shows the batch loop. The exam asks why a large statement fails and which T-SQL parts make the batches.
quiz:
  - q: "A statement that makes embeddings for 50,000 rows fails after a short time. What is the most probable cause?"
    options:
      - "The tokens-per-minute limit of the deployment"
      - "The master key is missing"
      - "AI_GENERATE_EMBEDDINGS accepts only variables"
    answer: 0
    why: "Each row is a call. Too many calls in a short time reach the limit."
  - q: "Which statement makes a pause of 4 seconds?"
    options:
      - "WAITFOR DELAY '00:00:04'"
      - "SLEEP(4)"
      - "PAUSE 4"
    answer: 0
    why: "WAITFOR DELAY with a time as 'hh:mm:ss'."
  - q: "A WHILE loop has three statements. What must be around them?"
    options:
      - "BEGIN ... END"
      - "Parentheses"
      - "Nothing"
    answer: 0
    why: "With no BEGIN ... END, only the first statement is in the loop."
  - q: "Do you make the master key, the credential and the external model again for each batch?"
    options:
      - "Yes"
      - "No. They are objects of the database. You make them one time"
    answer: 1
    why: "They stay in the database. Each call only uses them."
  - q: "How many calls to the model does this make: SELECT AI_GENERATE_EMBEDDINGS(review USE MODEL EmbeddingModel) FROM dbo.Reviews, for 105 rows?"
    options:
      - "1"
      - "105"
      - "0"
    answer: 1
    why: "One call for each row."
  - q: "What makes the loop go to the next batch?"
    options:
      - "SET @start = @start + 20"
      - "WAITFOR DELAY"
      - "BEGIN"
    answer: 0
    why: "With no change of the variable, the condition is always true and the loop never stops."
---

# Generate Embeddings for a Table

## 1. One row is one call

The function works on a column in the same way as on one text:

```sql
SELECT id, review,
       AI_GENERATE_EMBEDDINGS(review USE MODEL EmbeddingModel) AS embedding
FROM dbo.Reviews;
```

The master key, the credential and the external model are objects
of the database. You made them **one time**. Each call only uses
them.

```check
{
  "tag": "Predict",
  "q": "The statement above runs on a table with 105 rows and takes some seconds. You run the same statement on a table with 2 million rows. What do you expect?",
  "options": [
    "It runs in the same time, because it is one statement",
    "It makes 2 million calls to the model, one after the other with no pause. It is slow, and the deployment refuses calls when its limit is reached",
    "SQL sends all the rows in one call"
  ],
  "answer": 1,
  "hints": ["One statement, but how many calls outside the database?", null, "The function is evaluated for each row."],
  "why": "Each row is an HTTPS call to a service that has a tokens-per-minute limit. A large table needs batches."
}
```

## 2. The batch loop

![One statement for all the rows reaches the tokens-per-minute limit and fails. A WHILE loop sends a small batch, waits, and sends the next batch. WHILE repeats while the condition is true, BEGIN and END are necessary for more than one statement, SET moves to the next batch, WAITFOR DELAY makes the pause.](model-10-batches.svg)

```sql
DECLARE @start int = 1;
DECLARE @max   int = (SELECT MAX(id) FROM dbo.Reviews);

WHILE @start <= @max
BEGIN
    SELECT id,
           AI_GENERATE_EMBEDDINGS(review USE MODEL EmbeddingModel) AS embedding
    FROM dbo.Reviews
    WHERE id BETWEEN @start AND @start + 19;     -- 20 rows

    SET @start = @start + 20;                    -- the next batch

    WAITFOR DELAY '00:00:04';                    -- a pause of 4 seconds
END;
```

In a real job the `SELECT` is an `UPDATE` or an `INSERT` that
stores each vector in a **vector column**. The vector data type is
the subject of the next section.

```check
{
  "tag": "Exam style",
  "q": "The loop must process 20 rows in each pass. @start is the first id of the batch. Which condition is correct?",
  "options": [
    "WHERE id BETWEEN @start AND @start + 19",
    "WHERE id BETWEEN @start AND @start + 20",
    "WHERE id > @start"
  ],
  "answer": 0,
  "hints": [null, "BETWEEN includes the two ends. Count the rows from 1 to 21.", "That is all the remaining rows, not 20."],
  "why": "BETWEEN is inclusive. 1 to 20 is 20 rows, so the end is @start + 19. With + 20, the last row of each batch is processed two times."
}
```

```check
{
  "tag": "Exam style",
  "q": "A developer writes the loop with no BEGIN and END. The lines after WHILE are: the SELECT, then SET @start = @start + 20, then WAITFOR DELAY. What happens?",
  "options": [
    "It works the same",
    "Only the SELECT is in the loop. @start never changes, so the loop runs the first batch again and again",
    "A syntax error"
  ],
  "answer": 1,
  "hints": ["How many statements does WHILE repeat when there is no block?", null, "The syntax is valid. The problem is the logic."],
  "why": "WHILE repeats one statement, or one BEGIN ... END block."
}
```

```check
{
  "tag": "Exam style",
  "q": "The batch job gets errors 'too many requests' from the model deployment. The batches have 20 rows and there is no pause. Which TWO changes can solve it?",
  "options": [
    "Add WAITFOR DELAY between the batches",
    "Make the tokens-per-minute limit of the deployment higher",
    "Make a second master key",
    "Change chunk_type to FIXED"
  ],
  "answer": [0, 1],
  "hints": [null, null, "A database has one master key, and it is not related to the speed.", "That is a parameter of AI_GENERATE_CHUNKS."],
  "why": "Send more slowly, or permit more. The two act on the same limit."
}
```

```check
{
  "tag": "Exam style",
  "q": "A job stopped after batch 300 of 1,000. Each batch stored its vectors in the column embedding. How do you continue with the least work?",
  "options": [
    "Run all the job again from the first row",
    "Process only the rows WHERE embedding IS NULL",
    "Drop the external model and make it again"
  ],
  "answer": 1,
  "hints": ["That pays again for 300 batches that are complete.", null, "The model is not the problem."],
  "why": "This is a second advantage of batches: the work that is done stays. A filter on the empty rows continues from the stop."
}
```

> [!WARNING]
> **Exam traps**
>
> - `AI_GENERATE_EMBEDDINGS` on a column = **one call for each
>   row**.
> - Many rows in one statement → the **tokens-per-minute** limit of
>   the deployment.
> - Solution: **batches** with a **`WHILE`** loop.
> - More than one statement in the loop → **`BEGIN … END`**.
> - The pause: **`WAITFOR DELAY 'hh:mm:ss'`**.
> - **`BETWEEN`** includes the two ends: 20 rows = `@start` to
>   `@start + 19`.
> - Key, credential and model: made **one time**, used by each call.

Next: [Case study: a shopping chat bot](/learn/models-and-embeddings/case-study-shopping-chat-bot).

## Key takeaways

- The function is the same for one text and for a column.
- A table is many calls. Limit the rows of each statement.
- Loop: **condition, block, next batch, pause**.
- Store the vectors, so a job that stops can continue.
