---
title: "Exact search in T-SQL"
lede: Exact search compares the question with each row. This lesson follows one question through the full pipeline, then shows the query that does it. It is one function, VECTOR_DISTANCE, in a normal SELECT with TOP and ORDER BY.
quiz:
  - q: "Which function calculates the distance between two vectors for an exact search?"
    options:
      - "VECTOR_DISTANCE"
      - "VECTOR_SEARCH"
      - "CONTAINS"
    answer: 0
    why: "VECTOR_DISTANCE(metric, vector1, vector2) gives one number for each row."
  - q: "What is the first argument of VECTOR_DISTANCE?"
    options:
      - "The metric, for example 'cosine'"
      - "The table name"
      - "The value of K"
    answer: 0
    why: "VECTOR_DISTANCE('cosine', @query, DescriptionVector)."
  - q: "How do you order the rows to get the most similar first?"
    options:
      - "ORDER BY distance (ascending)"
      - "ORDER BY distance DESC"
      - "ORDER BY ProductId"
    answer: 0
    why: "The lowest distance is the most similar. Ascending is the default order."
  - q: "Where is the value of K in an exact search query?"
    options:
      - "In TOP (K)"
      - "In the vector type, vector(K)"
      - "In the metric"
    answer: 0
    why: "SELECT TOP (10) … ORDER BY distance returns the 10 nearest rows."
  - q: "Why is the result of an exact search guaranteed to be the most accurate?"
    options:
      - "It calculates the distance to each row"
      - "It uses a larger model"
      - "It uses a vector index"
    answer: 0
    why: "No row is left out, so the true nearest rows cannot be missed."
---

# Exact Search in T-SQL

## 1. One question through the pipeline

```check
{
  "tag": "Predict",
  "q": "The table has 6 products. The question arrives. How many distances does an exact search calculate?",
  "options": [
    "1",
    "3, because K = 3",
    "6, one for each row"
  ],
  "answer": 2,
  "hints": ["One distance says nothing about the other rows.", "K says how many rows it keeps. To know the best 3, it must first measure all.", null],
  "why": "Exact search measures each row, then keeps the top K."
}
```

![An animation of exact vector search. The question goes to the embedding model and becomes a vector. A highlight moves down a table of six products, row by row, and a distance appears for each row. The three rows with the lowest distance are marked as top 1, 2 and 3. They go in an augmented prompt with the question, the chat model writes an answer, and the response goes to the user.](rag-10-exact-rows.svg)

The steps:

1. The user sends a **question**.
2. The **embedding model** changes it to a vector.
3. Each row of the table has a column with the vector of that
   document or chunk.
4. **Row by row**, the database calculates the similarity score
   between the question vector and the row vector.
5. From the scores and the value of **K**, it keeps the **top K**
   chunks: top 3, top 5, top 7, top 8.
6. The top K chunks go in an **augmented prompt**, together with
   the question.
7. The prompt goes to the **language model**, and the response
   comes back.

**Exact nearest neighbor search** compares the query with
**every** vector in the table. It needs much calculation, and it
**guarantees** the most accurate result, because it has the
distance to each row.

## 2. The query

```sql
-- 1. The vector of the question: 1,536 dimensions
DECLARE @query vector(1536) =
    AI_GENERATE_EMBEDDINGS(N'shoes for indoor training' USE MODEL EmbeddingModel);

-- 2. Measure each row, keep the 10 nearest
SELECT TOP (10)
       ProductId,
       Name,
       VECTOR_DISTANCE('cosine', @query, DescriptionVector) AS distance
FROM dbo.Products
ORDER BY distance;
```

| Part | Meaning |
|---|---|
| `DECLARE @query vector(1536)` | The vector of the question. The type is `vector`, with 1,536 dimensions |
| `dbo.Products` | The table: `ProductId`, `Name`, `DescriptionVector` |
| `TOP (10)` | **K = 10**: return the 10 most relevant rows |
| `VECTOR_DISTANCE` | The built-in function that calculates the distance |
| `'cosine'` | The metric: cosine |
| `@query` | The vector of the question |
| `DescriptionVector` | The column with the document vectors |
| `AS distance` | The result is a new column with the name `distance` |
| `ORDER BY distance` | Ascending: the **lowest** distance first |

In a test you can also write the vector as text:
`DECLARE @query vector(3) = '[0.1, 0.2, 0.3]';`

```check
{
  "tag": "Exam style",
  "q": "Complete the expression: ____('cosine', @query, DescriptionVector) AS distance",
  "options": [
    "VECTOR_DISTANCE",
    "VECTOR_SEARCH",
    "VECTOR_NORMALIZE"
  ],
  "answer": 0,
  "hints": [null, "VECTOR_SEARCH is a table in FROM, for the approximate search.", "That changes the length of one vector. It does not compare two."],
  "why": "VECTOR_DISTANCE(metric, vector, vector) gives the distance for each row."
}
```

## 3. Why ascending

Distance is the **inverse** of similarity:

| Distance | Similarity |
|---|---|
| **Low** | **High**: the best match |
| High | Low |

So the documents with the **lowest** distance are the best match
for the question. `ORDER BY distance` puts them first, and
`TOP (10)` keeps them.

```check
{
  "tag": "Exam style",
  "q": "A developer writes: SELECT TOP (5) Name, VECTOR_DISTANCE('cosine', @query, DescriptionVector) AS distance FROM dbo.Products ORDER BY distance DESC; The chat bot now recommends coffee machines for a question about shoes. What is wrong?",
  "options": [
    "DESC returns the 5 rows with the largest distance: the least similar products",
    "The metric must be 'dot'",
    "TOP (5) is too small"
  ],
  "answer": 0,
  "hints": [null, "Cosine is the usual metric for text. It is not the cause.", "K = 5 is a normal value."],
  "why": "Lowest distance = most similar. Remove DESC."
}
```

```check
{
  "tag": "Exam style",
  "q": "The same developer removes ORDER BY completely and keeps TOP (5). What does the query return?",
  "options": [
    "The 5 nearest rows",
    "5 rows in no guaranteed order: not the nearest",
    "An error"
  ],
  "answer": 1,
  "hints": ["TOP alone does not know which rows are near.", null, "The query is valid T-SQL."],
  "why": "TOP keeps the first rows of the result. Only ORDER BY distance makes 'first' mean 'nearest'."
}
```

## 4. In a real application

The stored procedure of the chat bot runs this query, then changes
the rows to JSON ([Rows to JSON](/learn/rag/rows-to-json)) and
calls the model ([Call the model](/learn/rag/call-the-model)).
The search is the first statement of the procedure.

```check
{
  "tag": "Exam style",
  "q": "The ordering app must return the 3 nearest products that are in stock. Which query is correct?",
  "options": [
    "SELECT TOP (3) Name, VECTOR_DISTANCE('cosine', @query, DescriptionVector) AS distance FROM dbo.Products WHERE InStock = 1 ORDER BY distance;",
    "SELECT TOP (3) Name FROM dbo.Products WHERE VECTOR_DISTANCE('cosine', @query, DescriptionVector) = 0 AND InStock = 1;",
    "SELECT Name FROM dbo.Products WHERE InStock = 1 ORDER BY Name;"
  ],
  "answer": 0,
  "hints": [null, "A distance of exactly 0 means an identical vector. A question is almost never identical to a product text.", "This has no distance and no K."],
  "why": "A normal WHERE makes the set smaller, VECTOR_DISTANCE measures each row that is left, ORDER BY and TOP keep the nearest 3."
}
```

The full detail of the function, the three metrics and a limit on
the distance are in
[VECTOR_DISTANCE](/learn/intelligent-search/vector-distance).

> [!WARNING]
> **Exam traps**
>
> - Exact search = **`VECTOR_DISTANCE`**. No index.
> - Arguments: **metric first** (`'cosine'`), then the two
>   vectors.
> - It is in the **`SELECT`** list: one value for each row.
> - **`TOP (K)`** + **`ORDER BY distance`** ascending. Never
>   `DESC`.
> - The question vector has the type **`vector(1536)`**, the same
>   number of dimensions as the column.
> - Exact = compares with **every** row = the most accurate =
>   the most calculation.

Next: [How a vector index works](/learn/rag/how-a-vector-index-works).

## Key takeaways

- Exact search calculates one distance for each row.
- `VECTOR_DISTANCE('cosine', @query, column)` is the full
  comparison.
- `TOP (K)` and `ORDER BY distance` change the distances in to a
  result.
- The top K rows are the context for the prompt.
