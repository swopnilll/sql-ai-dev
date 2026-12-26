---
title: "VECTOR_DISTANCE: compare two vectors"
lede: The vectors are stored. Now the search. One function gives a number that says how near two vectors are, and a normal ORDER BY changes that number in to a search result. This function is the centre of the section, and the exam asks for its arguments and its use in a query.
quiz:
  - q: "What is the first argument of VECTOR_DISTANCE?"
    options:
      - "The distance metric, for example 'cosine'"
      - "The first vector"
      - "The number of rows"
    answer: 0
    why: "VECTOR_DISTANCE(metric, vector1, vector2)."
  - q: "Two rows have a cosine distance of 0.21 and 0.89 from the question. Which one is more similar?"
    options:
      - "0.21"
      - "0.89"
    answer: 0
    why: "It is a distance. Lower = nearer."
  - q: "What is the cosine distance from a vector to itself?"
    options:
      - "0"
      - "1"
      - "-1"
    answer: 0
    why: "The same direction: distance 0."
  - q: "Which three metrics does VECTOR_DISTANCE accept?"
    options:
      - "'cosine', 'euclidean', 'dot'"
      - "'norm1', 'norm2', 'norminf'"
      - "'float16', 'float32', 'int'"
    answer: 0
    why: "The norm types are for VECTOR_NORMALIZE."
  - q: "You want the 10 most similar rows. Which clauses?"
    options:
      - "SELECT TOP (10) ... ORDER BY the distance, ascending"
      - "SELECT TOP (10) ... ORDER BY the distance DESC"
      - "WHERE distance = 10"
    answer: 0
    why: "The lowest distances first, and keep 10."
  - q: "SELECT ..., VECTOR_DISTANCE('cosine', embedding, @v) AS distance FROM t WHERE distance < 0.5 fails. Why?"
    options:
      - "A column alias cannot be used in WHERE. Write the function again"
      - "0.5 is not a valid distance"
      - "WHERE cannot be used with vectors"
    answer: 0
    why: "WHERE runs before SELECT. ORDER BY runs after it, so the alias works there."
---

# VECTOR_DISTANCE: Compare Two Vectors

## 1. A number for "how similar"

"Puppy" is near "dog" in meaning, and far from "invoice". An
embedding puts this in numbers. `VECTOR_DISTANCE` measures it.

```check
{
  "tag": "Predict",
  "q": "The customer of the ordering app asks for 'gym shoes'. You calculate the distance from that question to each product. Product A gives 0.21. Product B gives 0.89. Which product do you show first?",
  "options": [
    "B, because 0.89 is the higher score",
    "A, because a smaller distance means a nearer meaning",
    "The two are equal"
  ],
  "answer": 1,
  "hints": ["It is a distance, not a score.", null, "The numbers are different."],
  "why": "Distance, as on a map: 200 metres is nearer than 900 metres. Sort from low to high."
}
```

![An animation. A map of meaning with the question gym shoes and five products. The function measures each one: indoor training sneaker 0.21, running shoe 0.34, gym bag 0.48, yoga mat 0.61, coffee machine 0.89. ORDER BY the distance and TOP 3 keep the three nearest. Lower is nearer. The function runs for each row.](search-6-distance-search.svg)

## 2. The function and the query

```sql
VECTOR_DISTANCE('cosine', vector1, vector2)     -- metric, then two vectors
```

A complete search:

```sql
DECLARE @target vector(1536) =
    (SELECT embedding FROM dbo.Reviews WHERE id = 1);

SELECT TOP (10)
       id, category, product_name,
       VECTOR_DISTANCE('cosine', embedding, @target) AS distance
FROM dbo.Reviews
ORDER BY distance;                     -- lowest first
```

The variable has the **same type** as the column: `vector(1536)`.
The two vectors must have the same number of dimensions.

```check
{
  "tag": "Exam style",
  "q": "Complete the expression to get the cosine distance between the column embedding and the variable @q: VECTOR_DISTANCE(____)",
  "options": [
    "'cosine', embedding, @q",
    "embedding, @q, 'cosine'",
    "embedding, @q"
  ],
  "answer": 0,
  "hints": [null, "The metric is the first argument.", "The metric is necessary."],
  "why": "Three arguments: the metric as a string, then the two vectors."
}
```

```check
{
  "tag": "Exam style",
  "q": "A query must return the 5 reviews that are most similar to @target. Which query is correct?",
  "options": [
    "SELECT TOP (5) id FROM dbo.Reviews ORDER BY VECTOR_DISTANCE('cosine', embedding, @target);",
    "SELECT TOP (5) id FROM dbo.Reviews ORDER BY VECTOR_DISTANCE('cosine', embedding, @target) DESC;",
    "SELECT TOP (5) id FROM dbo.Reviews;"
  ],
  "answer": 0,
  "hints": [null, "DESC gives the 5 LEAST similar reviews.", "With no ORDER BY, TOP gives 5 rows in no defined order."],
  "why": "Ascending is the default, and the lowest distance is the best match."
}
```

## 3. TOP, or a limit on the distance

`TOP` gives a fixed number of rows. A `WHERE` on the distance gives
only the rows that are near enough. In `WHERE`, write the function
again: the alias does not exist yet.

```sql
SELECT TOP (10)
       id, product_name,
       VECTOR_DISTANCE('cosine', embedding, @target) AS distance
FROM dbo.Reviews
WHERE VECTOR_DISTANCE('cosine', embedding, @target) < 0.6   -- not: WHERE distance < 0.6
ORDER BY distance;                                          -- the alias works here
```

| You write | You get |
|---|---|
| `TOP (10)` only | Always 10 rows, also when row 10 is not similar |
| `WHERE … < 0.6` only | All rows that are near enough. It can be 0 rows, or 5,000 |
| The two together | A maximum of 10 rows, and all of them near enough |

```check
{
  "tag": "Exam style",
  "q": "A customer searches for 'left-handed violin strings' in a shop that sells only shoes. The query uses TOP (5) and no WHERE on the distance. What does the customer see?",
  "options": [
    "No results",
    "5 shoes, with high distances. TOP always fills the list",
    "An error"
  ],
  "answer": 1,
  "hints": ["There are always 5 'nearest' rows, also when all are far.", null, "The query is valid."],
  "why": "A vector search always finds a nearest row. To say 'no good match', add a maximum distance in WHERE."
}
```

```check
{
  "tag": "Exam style",
  "q": "This query fails: SELECT id, VECTOR_DISTANCE('cosine', embedding, @q) AS distance FROM dbo.Reviews WHERE distance < 0.5 ORDER BY distance. Which change corrects it?",
  "options": [
    "Change ORDER BY distance to ORDER BY 2",
    "Write the function in WHERE: WHERE VECTOR_DISTANCE('cosine', embedding, @q) < 0.5",
    "Remove the alias"
  ],
  "answer": 1,
  "hints": ["ORDER BY with the alias is correct. The problem is before it.", null, "The alias is not the problem. The place where it is used is."],
  "why": "Logical order: FROM, WHERE, SELECT, ORDER BY. The alias is made in SELECT, so WHERE cannot see it and ORDER BY can."
}
```

## 4. Three metrics

![cosine measures the angle between the vectors, the length has no effect, range 0 to 2, the usual metric for text embeddings. euclidean measures the straight line between the ends, range 0 and upward. dot gives the negative dot product, so a lower number is still nearer. The metric is the first argument and the two vectors must have the same dimensions.](search-7-three-metrics.svg)

Start with **cosine** for text embeddings. For all three metrics the
rule is the same: **lower = more similar**.

```check
{
  "tag": "Exam style",
  "q": "The embeddings come from an Azure OpenAI model. You must rank product descriptions by how similar their meaning is to a question. Which metric is the recommended start?",
  "options": [
    "'cosine'",
    "'norm2'",
    "'hamming'"
  ],
  "answer": 0,
  "hints": [null, "That is a norm type of VECTOR_NORMALIZE.", "That is not a metric of this function."],
  "why": "Cosine compares the direction, which is the meaning, and it is the usual metric for OpenAI embeddings."
}
```

```check
{
  "tag": "Exam style",
  "q": "A query with VECTOR_DISTANCE('dot', embedding, @q) returns values such as -0.83 and -0.41. Which row is more similar to @q?",
  "options": [
    "The row with -0.83",
    "The row with -0.41",
    "Negative values are an error"
  ],
  "answer": 0,
  "hints": [null, "Which of the two numbers is lower?", "The dot metric gives the negative dot product, so negative values are normal."],
  "why": "-0.83 is lower than -0.41. The function gives the NEGATIVE dot product so that the rule 'lower = nearer' is true for all metrics."
}
```

## 5. In a real application

The search of the shopping chat bot is this function with a join
and a filter:

```sql
SELECT TOP (5) p.ProductID, p.Name, p.Price
FROM dbo.ProductChunks AS c
JOIN dbo.Products      AS p ON p.ProductID = c.ProductID
WHERE p.Stock > 0
  AND VECTOR_DISTANCE('cosine', c.embedding, @qv) < 0.6
ORDER BY VECTOR_DISTANCE('cosine', c.embedding, @qv);
```

This query calculates the distance for **each** row. That is an
**exact** search: always the correct nearest rows, but the time
grows with the table.

```check
{
  "tag": "Exam style",
  "q": "The search query with VECTOR_DISTANCE and ORDER BY is fast with 10,000 product chunks. The catalog grows to 20 million chunks, and the query takes many seconds. Why?",
  "options": [
    "The function is calculated for each row, so the work grows with the number of rows",
    "Cosine does not work on large tables",
    "TOP (5) reads only 5 rows"
  ],
  "answer": 0,
  "hints": [null, "It works. It is only slow.", "TOP returns 5 rows, but all rows must be measured first to know which 5."],
  "why": "An exact search measures all rows. For very large tables there is a vector index, which gives an approximate answer much faster. That is the next subject."
}
```

> [!WARNING]
> **Exam traps**
>
> - **`VECTOR_DISTANCE('metric', v1, v2)`**: the metric is **first**.
> - Metrics: **`'cosine'`**, **`'euclidean'`**, **`'dot'`**. Start
>   with **cosine**.
> - **Lower = more similar**, for all three. The same vector: **0**.
> - `'dot'` gives the **negative** dot product.
> - Search = **`TOP (n)` + `ORDER BY` the distance** (ascending).
> - A column **alias** works in **`ORDER BY`**, not in **`WHERE`**.
> - `TOP` always fills the list. A **maximum distance** in `WHERE`
>   removes bad matches.
> - The two vectors: the **same dimensions**.
> - Do not mix with norm types (`'norm1'`, `'norm2'`, `'norminf'`).

Next: [Vector index and VECTOR_SEARCH](/learn/intelligent-search/vector-index-and-vector-search).

## Key takeaways

- One function changes two vectors in to one number.
- Sort by that number, lowest first: that is a semantic search.
- `TOP` limits how many. `WHERE` limits how far.
- It measures each row: exact, but slow on very large tables.
