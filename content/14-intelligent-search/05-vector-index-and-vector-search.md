---
title: "Vector index and VECTOR_SEARCH"
lede: VECTOR_DISTANCE measures each row. That is exact, and slow on a large table. A vector index gives an approximate answer much faster. This lesson is about the two types of search, the index, and the function that uses it. The exam asks which one to use, and for the syntax and the limits.
quiz:
  - q: "Which search measures all the rows and always gives the correct nearest rows?"
    options:
      - "ENN (exact nearest neighbor), also named KNN"
      - "ANN (approximate nearest neighbor)"
    answer: 0
    why: "Exact = all rows. It uses VECTOR_DISTANCE and no index."
  - q: "Which function uses a vector index?"
    options:
      - "VECTOR_SEARCH"
      - "VECTOR_DISTANCE"
      - "VECTOR_NORMALIZE"
    answer: 0
    why: "VECTOR_SEARCH + vector index = ANN."
  - q: "Which statement makes a vector index?"
    options:
      - "CREATE VECTOR INDEX ix ON dbo.Reviews (embedding) WITH (METRIC = 'cosine');"
      - "CREATE INDEX ix ON dbo.Reviews (embedding) VECTOR;"
      - "ALTER TABLE dbo.Reviews ADD VECTOR INDEX (embedding);"
    answer: 0
    why: "CREATE VECTOR INDEX … ON table (vector column) WITH (METRIC = …)."
  - q: "What is the type of a vector index in SQL Server and Azure SQL?"
    options:
      - "DiskANN"
      - "B-tree"
      - "Columnstore"
    answer: 0
    why: "TYPE = 'DiskANN'. It is the only type, so it is the default."
  - q: "You must change the metric of a vector index. How?"
    options:
      - "ALTER INDEX"
      - "DROP the index and CREATE it again"
      - "UPDATE STATISTICS"
    answer: 1
    why: "A vector index cannot be altered."
  - q: "Where is VECTOR_SEARCH written in a query?"
    options:
      - "In the FROM clause. It returns a table"
      - "In the SELECT list, for each row"
      - "In ORDER BY only"
    answer: 0
    why: "VECTOR_DISTANCE is a value for each row. VECTOR_SEARCH is a table of results."
---

# Vector Index and VECTOR_SEARCH

## 1. Exact or approximate

```check
{
  "tag": "Predict",
  "q": "The ordering app shows the 10 products that are nearest to a question. A faster method sometimes returns the product that is really number 11 in place of number 10. All the other results are the same, and the answer comes in 20 milliseconds in place of 6 seconds. Is this acceptable for a product search?",
  "options": [
    "No. A search must be exact",
    "Yes. Result 10 and result 11 are almost equally relevant, and the customer gets the answer immediately",
    "Only if the table is small"
  ],
  "answer": 1,
  "hints": ["Does a customer see a difference between the 10th and the 11th most similar shoe?", null, "On a small table the exact search is fast, so there is no reason to accept an approximation."],
  "why": "This exchange, a small loss of accuracy for a large gain of speed, is approximate nearest neighbor search."
}
```

![An animation. Exact search, ENN or KNN, with VECTOR_DISTANCE draws a line from the question to every row and measures all 35. Approximate search, ANN, with a vector index and VECTOR_SEARCH walks a graph from a start point to the question in 6 steps and measures only 20 of 35 rows. The two mark the same three nearest rows.](search-8-enn-ann.svg)

| | **ENN** (exact), also **KNN** | **ANN** (approximate) |
|---|---|---|
| Function | `VECTOR_DISTANCE` | `VECTOR_SEARCH` |
| Index | None | A **vector index** is necessary |
| Rows that it measures | **All** | A small part |
| Result | Always the correct rows | Nearly always the correct rows |
| Speed on a large table | Slow | Fast |
| Use it when | The table is **small**, or a **filter** makes the set small first, or the result **must** be exact | The table is **large** and the answer must be **fast** |

KNN = *k* nearest neighbors: "give me the *k* nearest", for example
the top 10.

```check
{
  "tag": "Exam style",
  "q": "A table has 40 million product vectors. The chat bot must answer in less than one second. A result that is nearly, but not perfectly, the best is acceptable. What do you use?",
  "options": [
    "VECTOR_DISTANCE with ORDER BY",
    "A vector index and VECTOR_SEARCH",
    "A columnstore index"
  ],
  "answer": 1,
  "hints": ["That measures 40 million rows for each question.", null, "A columnstore index is for analytics on normal columns."],
  "why": "Large table + fast + approximate is acceptable = ANN."
}
```

```check
{
  "tag": "Exam style",
  "q": "A table has 3 million property vectors. Each search first filters on city and price range, which leaves approximately 800 rows. The result must be exactly correct. What do you use?",
  "options": [
    "VECTOR_DISTANCE on the 800 filtered rows (ENN)",
    "A vector index (ANN) on the full table",
    "A full-text index"
  ],
  "answer": 0,
  "hints": [null, "ANN is approximate, and the need is exact. 800 rows is also a small set.", "That is a search on words, not on meaning."],
  "why": "A filter first makes a small set. An exact search on 800 rows is fast, and it is exact."
}
```

## 2. The vector index

```sql
ALTER DATABASE SCOPED CONFIGURATION SET PREVIEW_FEATURES = ON;
GO

CREATE VECTOR INDEX ix_reviews_embedding
ON dbo.Reviews (embedding)
WITH (METRIC = 'cosine', TYPE = 'DiskANN');     -- TYPE is optional
```

| Rule | Detail |
|---|---|
| The keyword | `CREATE` **`VECTOR`** `INDEX`. Not a normal index |
| The column | One column of the **vector** type |
| `METRIC` | `'cosine'`, `'euclidean'` or `'dot'`. Use `'cosine'` for OpenAI embeddings |
| `TYPE` | **`'DiskANN'`**: the only type, so it is the default |
| The table | Must have a **clustered primary key** |
| The data | At least **100 rows** with a vector that is not `NULL` |
| Preview | `PREVIEW_FEATURES = ON` can be necessary |
| To change it | You cannot `ALTER` it. **`DROP`** and **`CREATE`** |
| Duplicates | Not recommended when many rows have the **same** vector |

```check
{
  "tag": "Exam style",
  "q": "CREATE VECTOR INDEX fails. The message says that the table has only 85 rows with a non-NULL vector. What do you do?",
  "options": [
    "Add TYPE = 'DiskANN'",
    "Make the embeddings of the rows that have NULL, so that 100 rows or more have a vector",
    "Change the metric to 'dot'"
  ],
  "answer": 1,
  "hints": ["That is the default already.", null, "The metric is not related to the number of rows."],
  "why": "The index needs a minimum of 100 vectors to build its graph."
}
```

```check
{
  "tag": "Exam style",
  "q": "The team changes the embedding model. All embeddings must be made again. A vector index exists on the column. What is the correct order?",
  "options": [
    "Update the embeddings, then ALTER INDEX … REBUILD",
    "DROP the vector index, update the embeddings, CREATE the vector index",
    "Nothing special. The index follows the data"
  ],
  "answer": 1,
  "hints": ["A vector index cannot be altered.", null, "A full change of all vectors needs a new graph."],
  "why": "Drop, load, create. The index is built on the final vectors."
}
```

```check
{
  "tag": "Exam style",
  "q": "Complete the statement: CREATE ____ INDEX ix ON dbo.Products (embedding) WITH (METRIC = 'cosine');",
  "options": [
    "VECTOR",
    "NONCLUSTERED",
    "SPATIAL"
  ],
  "answer": 0,
  "hints": [null, "A normal nonclustered index cannot index a vector for similarity.", "That is for geometry and geography."],
  "why": "CREATE VECTOR INDEX."
}
```

## 3. VECTOR_SEARCH

`VECTOR_DISTANCE` is in the `SELECT` list: one value for each row.
`VECTOR_SEARCH` is in the **`FROM`** clause: it **returns a table**
of the best rows, with a column **`distance`**.

```sql
DECLARE @target vector(1536) =
    (SELECT embedding FROM dbo.Reviews WHERE id = 1);

SELECT TOP (10) WITH APPROXIMATE
       t.id, t.product_name, s.distance
FROM VECTOR_SEARCH(
         TABLE      = dbo.Reviews AS t,
         COLUMN     = embedding,
         SIMILAR_TO = @target,
         METRIC     = 'cosine'
     ) AS s
ORDER BY s.distance;
```

| Argument | Meaning |
|---|---|
| `TABLE` | The table to search |
| `COLUMN` | The vector column that has the index |
| `SIMILAR_TO` | The vector to compare with |
| `METRIC` | The same metric as the index |

**`TOP (n) WITH APPROXIMATE`** says: use the index, and give the
*n* rows that are probably the nearest. In some examples the number
is an argument of the function: `TOP_N = 10`.

Two limits: **no** `ORDER BY distance DESC` with `TOP … WITH
APPROXIMATE`, and **no** `VECTOR_SEARCH` in a **view**.

```check
{
  "tag": "Exam style",
  "q": "Which query does an approximate search for the 5 rows nearest to @q?",
  "options": [
    "SELECT TOP (5) WITH APPROXIMATE t.id, s.distance FROM VECTOR_SEARCH(TABLE = dbo.Products AS t, COLUMN = embedding, SIMILAR_TO = @q, METRIC = 'cosine') AS s ORDER BY s.distance;",
    "SELECT TOP (5) id, VECTOR_DISTANCE('cosine', embedding, @q) AS distance FROM dbo.Products ORDER BY distance;",
    "SELECT TOP (5) id FROM dbo.Products WHERE VECTOR_SEARCH(embedding, @q) = 1;"
  ],
  "answer": 0,
  "hints": [null, "That is correct T-SQL, but it is an exact search of all rows.", "VECTOR_SEARCH is a table in FROM, not a condition in WHERE."],
  "why": "VECTOR_SEARCH in FROM, with TABLE, COLUMN, SIMILAR_TO and METRIC, and TOP … WITH APPROXIMATE."
}
```

```check
{
  "tag": "Exam style",
  "q": "A developer wants to hide the search in a view: CREATE VIEW dbo.Similar AS SELECT … FROM VECTOR_SEARCH(…). It fails. What is a correct alternative?",
  "options": [
    "A stored procedure with the vector as a parameter",
    "An indexed view",
    "A synonym"
  ],
  "answer": 0,
  "hints": [null, "That is a view too.", "A synonym is another name for an object. It cannot hold a query."],
  "why": "VECTOR_SEARCH cannot be in a view. A stored procedure can hold the query, and it can accept the question as a parameter."
}
```

## 4. In a real application

The ordering app uses the two types of search, each in its place:

| Feature | Rows | Search |
|---|---|---|
| Chat bot over all 20 million product chunks | Very many | **ANN**: vector index + `VECTOR_SEARCH` |
| "Similar items" inside one category of 300 products | Few, after `WHERE Category = …` | **ENN**: `VECTOR_DISTANCE` |
| A nightly check that finds duplicate product descriptions, and that must be exact | All, with no time limit | **ENN** |

```check
{
  "tag": "Exam style",
  "q": "The shop has 600 products today. The team wants the simplest correct search, with no preview feature. What do you recommend?",
  "options": [
    "VECTOR_DISTANCE with TOP and ORDER BY. No index",
    "A vector index, because indexes are always better",
    "Two vector indexes with different metrics"
  ],
  "answer": 0,
  "hints": [null, "An index has a cost: a preview feature, a build, and an approximate answer. What does it give for 600 rows?", "That is more to manage, for no gain."],
  "why": "600 rows are measured in milliseconds. Exact search is simpler and more accurate. Add the index when the table is large."
}
```

> [!WARNING]
> **Exam traps**
>
> - **ENN = KNN = exact** = `VECTOR_DISTANCE`, all rows, no index.
> - **ANN = approximate** = **vector index** + **`VECTOR_SEARCH`**.
> - Small table, or filtered to a small set, or "must be exact" →
>   **ENN**. Large and fast → **ANN**.
> - **`CREATE VECTOR INDEX … ON t (col) WITH (METRIC = 'cosine')`**.
>   Type **`DiskANN`**.
> - Needs: a **clustered primary key**, **100+** non-NULL vectors,
>   preview features.
> - No `ALTER`: **DROP and CREATE**.
> - `VECTOR_SEARCH` is in **`FROM`**, returns a table with
>   **`distance`**. Arguments: **`TABLE`, `COLUMN`, `SIMILAR_TO`,
>   `METRIC`**.
> - **`TOP (n) WITH APPROXIMATE`**. No `DESC`. Not in a **view**.

Next: [Full-text, vector or hybrid search](/learn/intelligent-search/full-text-vector-or-hybrid).

## Key takeaways

- Exact measures all rows. Approximate walks an index.
- The index is a graph of type DiskANN, made with
  `CREATE VECTOR INDEX`.
- `VECTOR_SEARCH` is a table in `FROM`.
- Select from the need: size of the set, speed, and if "nearly the
  best" is acceptable.
