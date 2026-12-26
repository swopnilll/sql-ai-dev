---
title: "Hybrid search with reciprocal rank fusion"
lede: Full-text search gives a list. Vector search gives a second list. Hybrid search needs one list. Reciprocal rank fusion (RRF) is the formula that joins them. The exam asks for the formula, the type of join, and the reason for each part.
quiz:
  - q: "What is the RRF score of one row from one list?"
    options:
      - "1 / (k + rank), with k usually 60"
      - "rank / 60"
      - "60 × rank"
    answer: 0
    why: "The reciprocal of the constant plus the rank. The scores of the lists are added."
  - q: "Which join combines the full-text list and the vector list?"
    options:
      - "FULL OUTER JOIN on the key"
      - "INNER JOIN on the key"
      - "CROSS JOIN"
    answer: 0
    why: "A row that is in only one list must stay in the result."
  - q: "A row is in the full-text list but not in the vector list. What is its vector part of the score?"
    options:
      - "0, with COALESCE"
      - "NULL, so the row is removed"
      - "1"
    answer: 0
    why: "COALESCE(expression, 0) changes the NULL of the outer join in to 0."
  - q: "How do you sort the fused result?"
    options:
      - "ORDER BY score DESC"
      - "ORDER BY score ASC"
    answer: 0
    why: "A higher RRF score is a better match."
  - q: "Which value does RRF use from each search?"
    options:
      - "Only the position (rank 1, 2, 3 …) in each list"
      - "The full-text RANK value plus the vector distance"
      - "The length of the text"
    answer: 0
    why: "The two raw numbers have different scales. Positions can be compared."
  - q: "Row A is rank 3 in the two lists. Row B is rank 1 in one list and not in the other. Which one has the higher RRF score?"
    options:
      - "Row A"
      - "Row B"
    answer: 0
    why: "A: 1/63 + 1/63 = 0.0317. B: 1/61 = 0.0164. Agreement of the two searches wins."
---

# Hybrid Search with Reciprocal Rank Fusion

## 1. The problem: two lists

```check
{
  "tag": "Predict",
  "q": "For one question, full-text search gives each row a RANK from 0 to 1000, where higher is better. Vector search gives each row a distance from 0 to 2, where lower is better. A developer adds the two numbers for each row and sorts. What is wrong?",
  "options": [
    "Nothing. A sum is a fair combination",
    "The two numbers have different scales and opposite directions, so the full-text number decides all and the distance has almost no effect",
    "The numbers cannot be added in T-SQL"
  ],
  "answer": 1,
  "hints": ["Compare 412 with 0.21.", null, "They can be added. The result is only without meaning."],
  "why": "The raw numbers cannot be compared. But each list has an order: first, second, third. RRF uses only that position."
}
```

![An animation. The full-text list: id 12 rank 1, id 59 rank 3, id 60 rank 11. The vector list: id 60 rank 1, id 31 rank 2, id 59 rank 3. Fused: id 59, 1/63 + 1/63 = 0.0317. id 60, 1/71 + 1/61 = 0.0305. id 12, only in full-text, 1/61 + 0 = 0.0164. id 31, only in vector, 0 + 1/62 = 0.0161. The score is 1 over 60 plus the rank, added for the two lists. 60 is the usual constant, a row that is not in a list gets 0, and a higher score is better.](search-13-rrf.svg)

> **Reciprocal rank fusion**: for each row, each list gives
> **1 / (k + rank)**. Add the results. Sort from high to low.
> **k** is a constant, usually **60**.

*Reciprocal* = one divided by a number. *Fusion* = join together.

```check
{
  "tag": "Exam style",
  "q": "With k = 60: row X is rank 1 in the full-text list and rank 1 in the vector list. What is its RRF score, approximately?",
  "options": [
    "0.0328",
    "0.0164",
    "2"
  ],
  "answer": 0,
  "hints": [null, "That is 1/61, for one list. The row is in two lists.", "The reciprocal makes each part much smaller than 1."],
  "why": "1/61 + 1/61 = 0.0164 + 0.0164 = 0.0328. That is the maximum possible score with two lists."
}
```

```check
{
  "tag": "Exam style",
  "q": "Row A is rank 3 in the full-text list and rank 3 in the vector list. Row B is rank 1 in the vector list and is not in the full-text top 15. Which row is first in the hybrid result?",
  "options": [
    "Row B, because it has a rank 1",
    "Row A, because it scores in the two lists: 1/63 + 1/63 = 0.0317, and B has only 1/61 = 0.0164",
    "They are equal"
  ],
  "answer": 1,
  "hints": ["A rank 1 in one list gives only one part of the sum.", null, "Calculate the two sums."],
  "why": "RRF rewards a row that the two searches agree on. That is why a hybrid result is frequently more relevant."
}
```

## 2. The three steps in T-SQL

```sql
DECLARE @text nvarchar(200) = N'good review';
DECLARE @qv   vector(1536)  = AI_GENERATE_EMBEDDINGS(@text USE MODEL EmbeddingModel);

DROP TABLE IF EXISTS #fulltext, #semantic;
```

**Step 1: the full-text list**, with a position for each row.

```sql
SELECT TOP (15) r.id,
       RANK() OVER (ORDER BY ft.[RANK] DESC) AS rnk
INTO #fulltext
FROM dbo.Reviews AS r
JOIN FREETEXTTABLE(dbo.Reviews, *, @text) AS ft ON r.id = ft.[KEY]
ORDER BY ft.[RANK] DESC;
```

**Step 2: the vector list.** A window function cannot be in the
same `SELECT` as `TOP … WITH APPROXIMATE`, so the search is in a
CTE and the position is added after it.

```sql
WITH s AS (
    SELECT TOP (15) WITH APPROXIMATE t.id, v.distance
    FROM VECTOR_SEARCH(TABLE = dbo.Reviews AS t, COLUMN = embedding,
                       SIMILAR_TO = @qv, METRIC = 'cosine') AS v
    ORDER BY v.distance
)
SELECT id, RANK() OVER (ORDER BY distance) AS rnk
INTO #semantic
FROM s;
```

**Step 3: the fusion.**

```sql
SELECT COALESCE(f.id, s.id) AS id,
       COALESCE(1.0 / (60 + f.rnk), 0)
     + COALESCE(1.0 / (60 + s.rnk), 0) AS score
FROM #fulltext AS f
FULL OUTER JOIN #semantic AS s ON f.id = s.id
ORDER BY score DESC;
```

| Part | Reason |
|---|---|
| `#fulltext`, `#semantic` | **Temporary tables** (the name starts with `#`) hold the two lists |
| `RANK() OVER (ORDER BY …)` | Changes a raw value in to a **position**. Full-text: `[RANK] DESC`. Vector: `distance` ascending |
| `FULL OUTER JOIN` | Keeps a row that is in **only one** list |
| `COALESCE(…, 0)` | The missing side of an outer join is `NULL`. `NULL + number` = `NULL`. So change it to 0 |
| `1.0`, not `1` | `1 / 61` with integers is **0**. A decimal gives 0.0164 |
| `ORDER BY score DESC` | A higher score is better |

```check
{
  "tag": "Exam style",
  "q": "A developer uses INNER JOIN in place of FULL OUTER JOIN in the fusion step. What changes in the result?",
  "options": [
    "Nothing",
    "Only rows that are in the two lists stay. A row that is the best match of one search and absent from the other is lost",
    "The result has more rows"
  ],
  "answer": 1,
  "hints": ["What does an inner join do with a row that has no partner?", null, "An inner join can only remove rows."],
  "why": "Hybrid search must keep what one search alone found: a product code that only full-text finds, or a meaning that only the vector finds."
}
```

```check
{
  "tag": "Exam style",
  "q": "The fusion query has no COALESCE: score = 1.0 / (60 + f.rnk) + 1.0 / (60 + s.rnk). What is the score of a row that is only in the full-text list?",
  "options": [
    "1/61",
    "NULL",
    "0"
  ],
  "answer": 1,
  "hints": ["That is the wanted result. But what is s.rnk for this row?", null, "It is not 0. An expression with NULL gives NULL."],
  "why": "The vector side is NULL after the outer join, and a number plus NULL is NULL. COALESCE(part, 0) makes the missing part count as 0."
}
```

```check
{
  "tag": "Exam style",
  "q": "The fusion query runs, but each score is 0 and the order is random. The formula is 1 / (60 + rnk), where rnk is an int. What is the cause?",
  "options": [
    "Integer division: 1 / 61 is 0. Write 1.0 / (60 + rnk)",
    "The constant must be 100",
    "FULL OUTER JOIN gives zeros"
  ],
  "answer": 0,
  "hints": [null, "A different constant changes the size of the scores, not their type.", "The join gives NULL for a missing side, not 0."],
  "why": "Two integers give an integer result. One decimal operand makes the division decimal."
}
```

```check
{
  "tag": "Exam style",
  "q": "In step 2, the developer writes: SELECT TOP (15) WITH APPROXIMATE t.id, RANK() OVER (ORDER BY v.distance) FROM VECTOR_SEARCH(…) AS v ORDER BY v.distance. It fails. What is the solution?",
  "options": [
    "Put the vector search in a CTE, and add RANK() in the SELECT that reads the CTE",
    "Change RANK() to ROW_NUMBER() in the same SELECT",
    "Remove ORDER BY"
  ],
  "answer": 0,
  "hints": [null, "ROW_NUMBER is a window function too.", "The approximate search needs its ORDER BY on the distance."],
  "why": "TOP … WITH APPROXIMATE and a window function cannot be in one SELECT. Two levels: the search first, the position after it."
}
```

## 3. Which search, and how to decide

| Search | Strong for | Cost |
|---|---|---|
| Full-text | Exact words, codes, names | Low |
| Vector | Meaning | A call to the model for the question |
| Hybrid (RRF) | Mixed input. More relevant results | The two searches, and the fusion |

To **evaluate**: run each one on real questions and compare the
**time**, the **resources**, and the **results**. Then select the
one that gives what the situation needs.

Hybrid search with RRF runs **in T-SQL, in the database**. It needs
no additional service.

## 4. In a real application

The search box of the ordering app gets `GS-4420`, `nike`, and
"something warm for a winter run" in the same box. A stored
procedure does the three steps and returns one list.

```check
{
  "tag": "Exam style",
  "q": "After the change to hybrid search, the customer who types the code 'GS-4420' sees the correct product first. The vector search does not find this code. Why is the product still in the result?",
  "options": [
    "Full-text search finds it at rank 1, and the FULL OUTER JOIN with COALESCE keeps it with a score of 1/61",
    "The chat model corrected the search",
    "The vector index includes product codes"
  ],
  "answer": 0,
  "hints": [null, "No chat model is in this query.", "A vector index holds embeddings, not codes."],
  "why": "One list is sufficient to be in the result. That is the purpose of the outer join and of COALESCE."
}
```

```check
{
  "tag": "Exam style",
  "q": "A company must add hybrid search to an Azure SQL database. The security team does not permit a new search service or new infrastructure. Is hybrid search possible?",
  "options": [
    "Yes. Full-text search, vector search and the RRF formula all run in T-SQL in the database",
    "No. Hybrid search needs a separate search service",
    "Only with a virtual machine"
  ],
  "answer": 0,
  "hints": [null, "The three steps above are all T-SQL.", "Azure SQL Database has full-text search and vectors."],
  "why": "An advantage of this pattern: no additional component. Two queries, temporary tables, and a join."
}
```

> [!WARNING]
> **Exam traps**
>
> - **RRF score = 1 / (k + rank)**, added for each list. **k = 60**
>   is the usual constant.
> - It uses the **position** in each list, not the raw `[RANK]` or
>   the distance.
> - **`FULL OUTER JOIN`** on the key: keep rows from one list only.
> - **`COALESCE(…, 0)`**: a missing side is `NULL`, and `NULL`
>   spoils the sum.
> - **`ORDER BY score DESC`**: higher is better.
> - **`1.0`**, not `1`: integer division gives 0.
> - `TOP … WITH APPROXIMATE` and a **window function** cannot be in
>   one `SELECT`: use a **CTE**.
> - Temporary tables start with **`#`**.
> - Hybrid = the two searches, so **more cost**, and **more
>   relevant** results.

Next section: [What is RAG](/learn/rag/what-is-rag).

## Key takeaways

- Hybrid search = a full-text list + a vector list, fused.
- RRF changes each position in to a small score and adds them.
- A row in the two lists wins over a row that is first in one.
- All of it is T-SQL: two queries, an outer join, one formula.
