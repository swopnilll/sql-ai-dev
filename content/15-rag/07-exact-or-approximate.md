---
title: "Exact or approximate"
lede: A vector search has two types. One compares the question with each row. The other builds an index first and searches the index. One is precise and does much work. The other is fast and a little less precise. This lesson is only about that exchange. The T-SQL comes in the next lessons.
quiz:
  - q: "Which type of vector search compares the question with each row?"
    options:
      - "Exact search"
      - "Approximate search"
    answer: 0
    why: "Exact = row by row, all rows, no index."
  - q: "What does an approximate search need before it can run?"
    options:
      - "A vector index"
      - "A full-text index"
      - "A second embedding model"
    answer: 0
    why: "You build a vector index on the vector column. The search runs on the index."
  - q: "Which sentence about approximate search is correct?"
    options:
      - "Less work for each question, and less exact"
      - "More work for each question, and more exact"
      - "Less work for each question, and more exact"
    answer: 0
    why: "It does not measure each row. That saves work and costs a little exactness."
  - q: "A table has 60 rows with a vector. Which search can you use?"
    options:
      - "Exact search only. A vector index needs 100 rows or more"
      - "Approximate search only"
      - "The two"
    answer: 0
    why: "The vector index cannot be made on less than 100 rows of vector data."
---

# Exact or Approximate

## 1. The two types, side by side

```check
{
  "tag": "Predict",
  "q": "The table has 5 million product vectors. For each question, the database compares the question with all 5 million rows. What is the problem?",
  "options": [
    "The result is not correct",
    "It is too much work for each question, so the answer is slow",
    "The database cannot compare so many rows"
  ],
  "answer": 1,
  "hints": ["The result is fully correct. Each row was measured.", null, "It can. It only takes long, each time."],
  "why": "To measure each row gives the correct result, but the work grows with the table. For a large table you need a method that measures fewer rows."
}
```

![An animation with two cards. Exact search lights up all 40 of 40 rows: no index, much work, 100 percent exact. Approximate search lights up 7 of 40 rows: it needs a vector index, little work, a result that is very near but not guaranteed. A scale shows 100 vectors as the minimum for an index and approximately 50,000 vectors as the guidance from Microsoft.](rag-9-tradeoff.svg)

## 2. Approximate search

1. You take all the vector embeddings and build a **vector
   index** from them. (The next lessons show what that is.)
2. The search runs **on the index**.

It does **not** take the vector of the question and compare it
with the document vectors **row by row**. It does not calculate a
similarity score for each row.

| Result of that | |
|---|---|
| **Less work** for each question | It is fast, also on a large table |
| **Less precise** | A lower degree of exactness |
| Good for | A **larger** set of data |

Other name: **ANN**, approximate nearest neighbor.

## 3. Exact search

1. There is **no** vector index.
2. The search takes the vector of the question and calculates the
   similarity score with the document vector of **each row**, row
   by row.

| Result of that | |
|---|---|
| **More work** for each question | It grows with the number of rows |
| **More precise** | The highest degree of exactness |
| Good for | A **smaller** set of data |

Other names: **ENN**, exact nearest neighbor, and **KNN**, *k*
nearest neighbors.

```check
{
  "tag": "Stop and think",
  "q": "Why is an approximate search less work for each question?",
  "options": [
    "It uses a smaller embedding model",
    "It does not calculate a similarity score for each row. It searches the vector index",
    "It returns fewer rows"
  ],
  "answer": 1,
  "hints": ["The embedding model is the same.", null, "The two types can return the same number of rows, for example the top 10."],
  "why": "The index lets the search go to the correct area and measure only a small part of the rows."
}
```

## 4. Where is the line?

| Number | Meaning |
|---|---|
| **100** rows of vector data | The **minimum** for a vector index. Below it, you cannot make the index, so only exact search is possible |
| Approximately **50,000** vectors | The general guidance from Microsoft: exact search is acceptable up to here. Above it, think about an index |

So "less than 100 rows → exact" is always true, because there is
no other option. Between 100 and some ten thousand rows, exact
search is still a good and simple choice. A `WHERE` that makes the
set small first also counts: 5 million rows that a filter brings
down to 800 is a small set.

```check
{
  "tag": "Exam style",
  "q": "A new shop has 72 products with an embedding. A developer runs CREATE VECTOR INDEX and it fails. What is the reason, and what does the developer use?",
  "options": [
    "The table has less than 100 rows of vector data. Use exact search",
    "The metric is wrong. Use dot product",
    "The index needs a full-text catalog first"
  ],
  "answer": 0,
  "hints": [null, "The metric is not related to the number of rows.", "A full-text catalog is for keyword search."],
  "why": "A vector index needs 100 rows or more. For 72 rows, exact search is fast and fully precise."
}
```

## 5. The decision

Ask two questions:

1. **How much work** can each question cost?
2. **How precise** must the result be?

| Need | Select |
|---|---|
| Small set, or the result must be exact | **Exact** |
| Large table, fast answer, "very near" is acceptable | **Approximate** |

```check
{
  "tag": "Exam style",
  "q": "The chat bot searches 12 million chunk vectors and must answer in less than a second. If the tenth result is sometimes not the true tenth, that is acceptable. Which search?",
  "options": [
    "Exact search",
    "Approximate search with a vector index",
    "Keyword search"
  ],
  "answer": 1,
  "hints": ["That calculates 12 million scores for each question.", null, "The need is a search on meaning."],
  "why": "Large table + fast + a small loss of exactness is acceptable = approximate."
}
```

```check
{
  "tag": "Exam style",
  "q": "A legal team searches 900 contract clauses. The result must be the true nearest clauses, each time. Which search?",
  "options": [
    "Exact search",
    "Approximate search with a vector index",
    "The two give the same guarantee"
  ],
  "answer": 0,
  "hints": [null, "An approximate result is not guaranteed to be the true nearest.", "Only the exact search gives the guarantee."],
  "why": "A small set and a result that must be exact: exact search. 900 rows are measured in a moment."
}
```

## 6. In a real application

The ordering app starts with 400 products: **exact** search, no
index, nothing to maintain. A year later it has 3 million product
chunks: the team builds a **vector index** and changes the query
to an **approximate** search. The feature "similar items in this
category" stays **exact**, because a `WHERE Category = …` leaves
only some hundred rows.

> [!WARNING]
> **Exam traps**
>
> - **Exact**: no index, **row by row**, more work, **more
>   precise**, smaller data.
> - **Approximate**: **vector index**, not row by row, less work,
>   **less precise**, larger data.
> - Less than **100** rows of vector data → **no** vector index →
>   exact only.
> - Exact = **ENN** = **KNN**. Approximate = **ANN**.
> - The decision is an exchange: **work** against **exactness**.

Next: [Exact search in T-SQL](/learn/rag/exact-search-in-t-sql).

## Key takeaways

- Exact search measures each row. Approximate search uses an
  index.
- Exact is precise and costs work. Approximate is fast and nearly
  precise.
- A vector index needs 100 rows or more.
- Select from the size of the set and from how exact the result
  must be.
