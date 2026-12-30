---
title: "Approximate search in T-SQL"
lede: You know what a vector index does. Now the two statements. One builds the index, one time. The other searches it, for each question. The parts of the two must agree, and the exam asks exactly for those parts.
quiz:
  - q: "Which statement builds a vector index?"
    options:
      - "CREATE VECTOR INDEX ix ON dbo.Products (DescriptionVector) WITH (METRIC = 'cosine', TYPE = 'DiskANN');"
      - "CREATE INDEX ix ON dbo.Products (DescriptionVector);"
      - "CREATE FULLTEXT INDEX ON dbo.Products (DescriptionVector);"
    answer: 0
    why: "CREATE VECTOR INDEX, on the vector column, with a metric and the type DiskANN."
  - q: "Which function runs an approximate search on the vector index?"
    options:
      - "VECTOR_SEARCH"
      - "VECTOR_DISTANCE"
      - "FREETEXT"
    answer: 0
    why: "VECTOR_SEARCH uses the index. VECTOR_DISTANCE measures each row."
  - q: "The index was made with METRIC = 'cosine'. Which metric does VECTOR_SEARCH use?"
    options:
      - "'cosine': the same as the index"
      - "A different one"
      - "No metric is necessary"
    answer: 0
    why: "The metric of the search must be the metric of the index."
  - q: "Which argument of VECTOR_SEARCH gets the vector of the question?"
    options:
      - "SIMILAR_TO"
      - "COLUMN"
      - "TABLE"
    answer: 0
    why: "SIMILAR_TO = @query. COLUMN is the vector column of the table."
  - q: "What is the minimum number of rows with vector data for a vector index?"
    options:
      - "100"
      - "1"
      - "50,000"
    answer: 0
    why: "A system limit: less than 100 rows of vector data, no vector index."
---

# Approximate Search in T-SQL

## 1. Two statements

![An animation of two T-SQL statements side by side. Step 1, one time: CREATE VECTOR INDEX on dbo.Products, column DescriptionVector, metric cosine, type DiskANN. Step 2, for each question: a SELECT from VECTOR_SEARCH with TABLE, COLUMN, SIMILAR_TO, METRIC and TOP_N. The table, the column and the metric light up in the two statements, because they must agree.](rag-12-index-search-pair.svg)

```check
{
  "tag": "Predict",
  "q": "Look at the two statements in the picture. How many times do you run each one?",
  "options": [
    "The index statement one time. The search statement for each question",
    "The two for each question",
    "The two one time only"
  ],
  "answer": 0,
  "hints": [null, "To build an index for each question would be much slower than an exact search.", "Each question needs its own search."],
  "why": "You build the index once. Then each question runs a fast search on it."
}
```

## 2. Step 1: create the vector index

```sql
CREATE VECTOR INDEX ix_products_vec
ON dbo.Products (DescriptionVector)
WITH (METRIC = 'cosine',
      TYPE   = 'DiskANN');
```

| Part | Meaning |
|---|---|
| `CREATE VECTOR INDEX` | The statement. The word **`VECTOR`** is necessary |
| `ix_products_vec` | The name of the index. You select it |
| `ON dbo.Products` | The table on which the index is made |
| `(DescriptionVector)` | The column. It **must** be the column that stores the vector embeddings |
| `METRIC = 'cosine'` | The formula for "near". Cosine is the most usual one for a vector search |
| `TYPE = 'DiskANN'` | How the index arranges the vectors. Azure SQL uses **DiskANN** |

A system limit: you **cannot** create a vector index if the table
has **less than 100 rows** of vector data.

```check
{
  "tag": "Exam style",
  "q": "On which column do you create the vector index of dbo.Products?",
  "options": [
    "ProductId, the primary key",
    "Description, the text column",
    "DescriptionVector, the column with the embeddings"
  ],
  "answer": 2,
  "hints": ["The key has its own normal index. It has no meaning to compare.", "The text column is for a full-text index, in a keyword search.", null],
  "why": "A vector index is made on a column of the vector type: the column that stores the embeddings."
}
```

## 3. Step 2: search with VECTOR_SEARCH

`VECTOR_SEARCH` is a system function. It runs the approximate
search **on the vector index**.

```sql
DECLARE @query vector(1536) =
    AI_GENERATE_EMBEDDINGS(N'shoes for indoor training' USE MODEL EmbeddingModel);

SELECT t.ProductId, t.Name, s.distance
FROM VECTOR_SEARCH(
       TABLE      = dbo.Products AS t,
       COLUMN     = DescriptionVector,
       SIMILAR_TO = @query,
       METRIC     = 'cosine',
       TOP_N      = 10
     ) AS s
ORDER BY s.distance;
```

| Part | Meaning |
|---|---|
| `DECLARE @query …` | The vector of the question, declared first |
| `TABLE` | The table to search |
| `COLUMN` | The column with the document vectors: `DescriptionVector` |
| `SIMILAR_TO` | The vector of the question: `@query` |
| `METRIC` | `'cosine'`. It **must be the same** as the metric of the index |
| `TOP_N` | **K**: how many documents come back. Here 10 |
| `ORDER BY s.distance` | The nearest first |

The rule of the distance does not change: **large** distance →
the vectors are **different**. **Low** distance → they are
**similar**.

> [!NOTE]
> A newer form of the same query puts K in the `SELECT`:
> `SELECT TOP (10) WITH APPROXIMATE … FROM VECTOR_SEARCH(…)`,
> with no `TOP_N` in the function. Know the two forms. See
> [Vector index and VECTOR_SEARCH](/learn/intelligent-search/vector-index-and-vector-search)
> for the limits.

```check
{
  "tag": "Exam style",
  "q": "Complete the call: VECTOR_SEARCH(TABLE = dbo.Products AS t, COLUMN = DescriptionVector, ____ = @query, METRIC = 'cosine', TOP_N = 10)",
  "options": [
    "SIMILAR_TO",
    "COMPARE_WITH",
    "QUERY_VECTOR"
  ],
  "answer": 0,
  "hints": [null, "This is not a T-SQL argument.", "This is not a T-SQL argument."],
  "why": "SIMILAR_TO gets the vector of the question."
}
```

```check
{
  "tag": "Exam style",
  "q": "The index ix_products_vec was made with METRIC = 'cosine'. A developer writes VECTOR_SEARCH(… METRIC = 'euclidean' …). What must the developer change?",
  "options": [
    "Nothing. Each metric works with each index",
    "Use METRIC = 'cosine' in the search, the same as in the index",
    "Add a second TOP_N"
  ],
  "answer": 1,
  "hints": ["The index was arranged for one metric. The search must use that one.", null, "TOP_N is the number of rows. It is not related to the metric."],
  "why": "The metric in VECTOR_SEARCH must be the metric that you gave in CREATE VECTOR INDEX."
}
```

## 4. Exact and approximate, the two queries

| | Exact | Approximate |
|---|---|---|
| Function | `VECTOR_DISTANCE` | `VECTOR_SEARCH` |
| Where in the query | In the `SELECT` list | In the **`FROM`** clause |
| Index | None | `CREATE VECTOR INDEX` first |
| K | `TOP (10)` | `TOP_N = 10` |
| Order | `ORDER BY distance` | `ORDER BY s.distance` |

```check
{
  "tag": "Exam style",
  "q": "Select the TWO things that you need for an approximate vector search in Azure SQL Database.",
  "options": [
    "A vector index, made with CREATE VECTOR INDEX",
    "The function VECTOR_SEARCH",
    "The function CONTAINS",
    "A full-text catalog"
  ],
  "answer": [0, 1],
  "hints": [null, null, "CONTAINS is a keyword search function.", "A full-text catalog is for keyword search."],
  "why": "The index arranges the vectors. VECTOR_SEARCH searches the index."
}
```

## 5. In a real application

The ordering app grows to 3 million product chunks. The team
changes the stored procedure of the chat bot:

1. One time: `CREATE VECTOR INDEX` on the vector column.
2. In the procedure: the `VECTOR_DISTANCE` query becomes a
   `VECTOR_SEARCH` query. The rest (JSON, prompt, call to the
   model) does not change.

```check
{
  "tag": "Exam style",
  "q": "After the change, a test database with 40 products gives an error on CREATE VECTOR INDEX. The production database with 3 million rows is OK. What is the cause?",
  "options": [
    "The test table has less than 100 rows of vector data",
    "DiskANN is not available in a test database",
    "The test database needs a different metric"
  ],
  "answer": 0,
  "hints": [null, "The type of the index does not depend on test or production.", "The metric is not related to the number of rows."],
  "why": "The minimum is 100 rows with a vector. Load more test rows, or use the exact search in the test."
}
```

> [!WARNING]
> **Exam traps**
>
> - **`CREATE VECTOR INDEX name ON table (vector column) WITH
>   (METRIC = 'cosine', TYPE = 'DiskANN')`**.
> - The column must be the **vector** column, not the text.
> - Less than **100** rows of vector data → no index.
> - **`VECTOR_SEARCH`**: `TABLE`, `COLUMN`, **`SIMILAR_TO`**,
>   `METRIC`, `TOP_N`.
> - The **metric** of the search = the metric of the **index**.
> - `VECTOR_SEARCH` is in **`FROM`** and returns **`distance`**.
>   Low distance = similar.
> - Azure SQL: **DiskANN**. Not HNSW.

Next: [Keyword search](/learn/rag/keyword-search).

## Key takeaways

- Build the index once, search it for each question.
- Table, column and metric must agree in the two statements.
- `SIMILAR_TO` is the question. `TOP_N` is K.
- The result has a `distance`, lowest first.
