---
title: "Rows to JSON for the model"
lede: The retrieve step returns rows. A language model takes text, and the REST call takes JSON. So the rows must become one JSON text in a variable. This is the last part of "retrieve" and the start of "augment". The exam asks for the clause and what each of its options does.
quiz:
  - q: "Which clause changes the rows of a SELECT in to JSON?"
    options:
      - "FOR JSON PATH"
      - "OPENJSON"
      - "AS JSON"
    answer: 0
    why: "FOR JSON makes JSON from rows. OPENJSON does the opposite: rows from JSON."
  - q: "What does WITHOUT_ARRAY_WRAPPER remove?"
    options:
      - "The square brackets [ ] around the result"
      - "The curly brackets of each object"
      - "The NULL values"
    answer: 0
    why: "The array wrapper is the pair of square brackets."
  - q: "A column is NULL in a row. With FOR JSON PATH and no options, what is in the JSON for that column?"
    options:
      - "Nothing. The key is left out"
      - "\"column\":null"
      - "An empty string"
    answer: 0
    why: "NULL values are left out by default. INCLUDE_NULL_VALUES keeps them."
  - q: "Which option gives {\"reviews\":[ … ]}?"
    options:
      - "ROOT('reviews')"
      - "WITHOUT_ARRAY_WRAPPER"
      - "INCLUDE_NULL_VALUES"
    answer: 0
    why: "ROOT adds a named top-level key."
  - q: "The retrieve query is SELECT TOP (5) WITH APPROXIMATE … FROM VECTOR_SEARCH(…). Which type of search is it?"
    options:
      - "ANN, approximate nearest neighbor"
      - "ENN, exact nearest neighbor"
    answer: 0
    why: "VECTOR_SEARCH in FROM uses the vector index. VECTOR_DISTANCE on all rows is ENN."
  - q: "How do you put the JSON of a query in a variable?"
    options:
      - "SET @context = (SELECT … FOR JSON PATH);"
      - "SET @context = FOR JSON (SELECT …);"
      - "INSERT @context FOR JSON PATH;"
    answer: 0
    why: "A subquery in parentheses, with FOR JSON PATH as its last clause."
---

# Rows to JSON for the Model

## 1. Why JSON

```check
{
  "tag": "Predict",
  "q": "The search found 5 reviews, as a result set of 5 rows and 4 columns. The next step sends ONE text to the model. What must happen to the rows?",
  "options": [
    "Nothing. A model reads result sets",
    "They must become one text that keeps which value belongs to which column and which row",
    "Only the first row is sent"
  ],
  "answer": 1,
  "hints": ["The call to the model is an HTTPS request with a text body.", null, "Then four reviews are lost."],
  "why": "JSON is that text: each row is an object, and each column name is a key. A model reads it well, and the REST request is JSON too."
}
```

## 2. The retrieve query, with one more clause

```sql
DECLARE @question nvarchar(max) = N'What is a good laptop for me to use at work?';
DECLARE @qv       vector(1536)  = AI_GENERATE_EMBEDDINGS(@question USE MODEL EmbeddingModel);
DECLARE @context  nvarchar(max);

SET @context = (
    SELECT TOP (5) WITH APPROXIMATE
           t.id, t.category, t.product_name, t.review
    FROM VECTOR_SEARCH(TABLE = dbo.Reviews AS t, COLUMN = embedding,
                       SIMILAR_TO = @qv, METRIC = 'cosine') AS s
    ORDER BY s.distance
    FOR JSON PATH                      -- the new clause
);
```

This is the search of the last section (`VECTOR_SEARCH` in `FROM`,
so it is **ANN**). The new parts are `FOR JSON PATH`, and the
parentheses that put the result in the variable `@context`.

![An animation. Three rows with the columns id, product_name and category become JSON. The text starts with a square bracket, each row becomes one object in curly brackets with the column names as keys, and it ends with a square bracket. Row 2 has a NULL category, so that key is left out. Three options: WITHOUT_ARRAY_WRAPPER removes the square brackets, INCLUDE_NULL_VALUES keeps a NULL as category null, ROOT with a name puts the array in an object with that key.](rag-3-rows-to-json.svg)

## 3. The options

| Option | Effect | Default with no option |
|---|---|---|
| `FOR JSON PATH` | Rows → a JSON **array** of objects | – |
| `, WITHOUT_ARRAY_WRAPPER` | **Removes** the `[` and `]` | The brackets are there |
| `, INCLUDE_NULL_VALUES` | **Keeps** `"column":null` | A `NULL` column is **left out** |
| `, ROOT('name')` | Result is `{"name":[ … ]}` | No root key |

```check
{
  "tag": "Exam style",
  "q": "A query returns exactly one row. The receiving API wants one JSON object { … }, not an array with one object [ { … } ]. What do you write?",
  "options": [
    "FOR JSON PATH, WITHOUT_ARRAY_WRAPPER",
    "FOR JSON PATH, ROOT('row')",
    "FOR JSON PATH, INCLUDE_NULL_VALUES"
  ],
  "answer": 0,
  "hints": [null, "That adds a key around the array. The array is still there.", "That is about NULL values, not about brackets."],
  "why": "The array wrapper is the pair of square brackets. Without it, one row gives one object."
}
```

```check
{
  "tag": "Exam style",
  "q": "Some products have no category. An application that reads the JSON fails, because it expects the key \"category\" in each object. What do you add?",
  "options": [
    "INCLUDE_NULL_VALUES",
    "WITHOUT_ARRAY_WRAPPER",
    "ROOT('category')"
  ],
  "answer": 0,
  "hints": [null, "That removes the square brackets.", "That adds a top-level key. The objects do not change."],
  "why": "By default, FOR JSON leaves a NULL column out of the object. INCLUDE_NULL_VALUES writes it as null."
}
```

```check
{
  "tag": "Exam style",
  "q": "Which clause gives this result? {\"reviews\":[{\"id\":88,\"product_name\":\"Contoso Book 14\"},{\"id\":12,\"product_name\":\"Fabrikam Air\"}]}",
  "options": [
    "FOR JSON PATH, ROOT('reviews')",
    "FOR JSON PATH, WITHOUT_ARRAY_WRAPPER",
    "FOR JSON PATH"
  ],
  "answer": 0,
  "hints": [null, "That result has no square brackets and no key reviews.", "That starts with [ and has no key reviews."],
  "why": "A named key around the array: ROOT."
}
```

```check
{
  "tag": "Exam style",
  "q": "You have a JSON text in a variable and you want it as rows and columns. Which one do you use?",
  "options": [
    "OPENJSON",
    "FOR JSON PATH",
    "ROOT"
  ],
  "answer": 0,
  "hints": [null, "That goes from rows to JSON.", "That is an option of FOR JSON."],
  "why": "The two directions: FOR JSON = rows → JSON. OPENJSON = JSON → rows. You use the second one on the response of the model."
}
```

## 4. In a real application

In the ordering app, the context is the rows that the chat model
reads. Each character of it is paid for as input tokens.

| Choice | Reason |
|---|---|
| Name the columns. **No** `SELECT *` | `SELECT *` includes the **vector** column: 1,536 numbers for each row, with no value for the model, and many tokens |
| Only columns that help the answer: name, price, review text | Less noise, less cost |
| `TOP (5)`, not `TOP (500)` | The context must fit in the context window, and a short context gives a better answer |
| Clear column aliases (`product_name`, not `c3`) | The keys are what the model reads |

```check
{
  "tag": "Exam style",
  "q": "The retrieve step uses SELECT TOP (5) * FROM dbo.Reviews … FOR JSON PATH. The calls to the chat model are slow and cost 20 times more than planned. The table has the columns id, category, product_name, review and embedding vector(1536). What is the cause?",
  "options": [
    "SELECT * puts the embedding column, 1,536 numbers for each row, in the prompt",
    "FOR JSON PATH adds square brackets",
    "TOP (5) returns too many rows"
  ],
  "answer": 0,
  "hints": [null, "Two characters do not change the cost.", "Five rows of text is a small context."],
  "why": "The vector is for the search. The model cannot use it, but you pay for each token of it. Select only the text columns."
}
```

> [!WARNING]
> **Exam traps**
>
> - **`FOR JSON PATH`**: rows → JSON. **`OPENJSON`**: JSON → rows.
> - Default: an **array** `[ … ]`, and **NULL columns are left
>   out**.
> - **`WITHOUT_ARRAY_WRAPPER`**: no `[ ]`.
> - **`INCLUDE_NULL_VALUES`**: keeps `"col":null`.
> - **`ROOT('name')`**: `{"name":[ … ]}`.
> - In a variable: **`SET @v = (SELECT … FOR JSON PATH);`**.
> - `VECTOR_SEARCH` in `FROM` = **ANN**. `VECTOR_DISTANCE` on all
>   rows = **ENN**.
> - Do not send the **vector column** to the chat model.

Next: [Call the model and read the answer](/learn/rag/call-the-model).

## Key takeaways

- One clause at the end of the query makes the context.
- Each row is an object. Each column name is a key.
- Three options change the brackets, the NULLs and the root.
- Select few rows and only useful columns: the context costs tokens.
