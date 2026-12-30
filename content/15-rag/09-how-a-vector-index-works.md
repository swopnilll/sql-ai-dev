---
title: "How a vector index works"
lede: Approximate search is fast because it does not measure each row. But how can it find the nearest vectors if it does not look at all of them? The answer is the vector index. This lesson has no T-SQL. It shows only what the index is, and how a search moves through it.
quiz:
  - q: "What is the purpose of a vector index?"
    options:
      - "To find similar vectors with fewer calculations, without a scan of every row"
      - "To make the vectors smaller"
      - "To store the text of the documents"
    answer: 0
    why: "The index shows the way to the correct area, so only a small part of the vectors is measured."
  - q: "In a layered index, what is in the top layer?"
    options:
      - "A small number of vectors that are the entry to the lower layers"
      - "All the vectors"
      - "The keywords of the documents"
    answer: 0
    why: "Few vectors at the top = few measurements to find the correct area."
  - q: "Which type of vector index does Azure SQL Database use?"
    options:
      - "DiskANN"
      - "HNSW"
      - "B-tree"
    answer: 0
    why: "HNSW is the layered index of many pictures. Azure SQL uses DiskANN."
  - q: "What do you give up when you use an approximate search?"
    options:
      - "The guarantee that the result is the absolute nearest neighbors"
      - "The use of cosine"
      - "The top K"
    answer: 0
    why: "It trades a little accuracy for much speed. The result is very near to exact, not guaranteed exact."
---

# How a Vector Index Works

## 1. The problem to solve

Exact search: 5 million rows → 5 million calculations for each
question. The aim of a vector index is one thing: **fewer
calculations**.

```check
{
  "tag": "Predict",
  "q": "You look for a street in a city that you do not know. Which method needs fewer steps?",
  "options": [
    "Walk through each street of the city until you find it",
    "Look at a map of the country to find the city, then a map of the city to find the district, then the streets of that district",
    "The two need the same number of steps"
  ],
  "answer": 1,
  "hints": ["That is the exact search: it works, and it takes very long.", null, "One looks at each street. The other looks at a few places on each map."],
  "why": "A rough map first, then a more detailed one. A layered vector index uses the same idea: a small top layer, then denser layers."
}
```

## 2. Layers: from few vectors to all vectors

![An animation of a vector index with three layers. The top layer has 4 vectors, the middle layer has 11, and the bottom layer has all 32. The search starts at one vector of the top layer, moves to the vector nearest to the question, goes down one layer at that vector, moves again, and on the bottom layer it takes the nearest vectors. It measured 17 of the 32 vectors.](rag-11-layers.svg)

The picture shows one known type of vector index: **HNSW**,
*Hierarchical Navigable Small World*.

| Layer | What is in it |
|---|---|
| **Top** | A **few** vectors. See them as *parent* vectors |
| Middle | More vectors |
| **Bottom** | **All** the vectors, densely populated |

The parent vectors of the top layer are a **window** to the lower
layers. Each one shows the way to one area of the bottom layer.

## 3. How the search moves

1. The question vector is first compared with the vectors of the
   **top layer** only. They are few, so this is a small number of
   calculations.
2. The search finds the vector, or the group of vectors, in the
   top layer that is most similar to the question.
3. It uses that vector as the window and **goes down** to the
   next layer, in the same area.
4. It does the same there, down to the **bottom layer**.
5. On the bottom layer it finds the nearest document vectors and
   returns the **top K** from there.

So the search never looks at the areas of the bottom layer that
are far from the question.

```check
{
  "tag": "Stop and think",
  "q": "Why does the search start in the top layer and not in the bottom layer?",
  "options": [
    "The top layer has the best vectors",
    "The top layer has few vectors, so the search finds the correct area with few calculations",
    "The bottom layer cannot be searched"
  ],
  "answer": 1,
  "hints": ["The vectors of the top layer are not better. They are only fewer.", null, "The search ends in the bottom layer. The top K come from there."],
  "why": "Few vectors at the top = a cheap first decision. Each lower layer makes the position more precise."
}
```

## 4. What you do, and what the database does

With a vector index you do **not** run a similarity function on
each row with the question vector. You run **one search operation
on the index**, and Azure SQL Database does the calculations
inside. You do not manage the layers or the steps.

The rest of the pipeline does not change:

1. The question → the embedding model → the question vector.
2. A search **on the vector index** → the top K chunks.
3. The chunks + the question → the augmented prompt.
4. The prompt → the language model, as an API call → the
   response.

## 5. The price: approximate

The search skips most of the vectors. So it is possible that a
true nearest vector is in an area that the search did not visit.

**Approximate nearest neighbor search** uses a vector index to
find similar vectors **without a scan of every row**. It **trades
accuracy for speed**: the results are very close to exact, but
they are **not guaranteed** to be the absolute nearest neighbors.

```check
{
  "tag": "Exam style",
  "q": "A table has 2 million vectors. A test compares the two searches for the same question, top 10. The exact search and the approximate search agree on 9 of the 10 rows. What does this show?",
  "options": [
    "The vector index is damaged",
    "Normal behaviour: an approximate search is very near to exact, and it is not guaranteed to return the absolute nearest rows",
    "The two searches used different metrics"
  ],
  "answer": 1,
  "hints": ["A damaged index gives errors or results that are far from correct. 9 of 10 is the design.", null, "With different metrics, many more rows are different."],
  "why": "The search does not visit each vector, so it can miss one. That is the exchange for the speed."
}
```

## 6. The name for Azure SQL: DiskANN

The layered picture is **HNSW**. Azure SQL Database does **not**
use HNSW. Its vector index arranges the vectors with an algorithm
with the name **DiskANN**.

| | HNSW | DiskANN |
|---|---|---|
| What it is | A graph in **layers**, usually held in memory | A graph that is made to be kept on **disk** |
| Where | Many vector databases, and most pictures | **Azure SQL Database** and SQL Server 2025 |
| The idea | The search **walks** from vector to vector, and measures only a small part of them | The same |

For the exam: **vector index in Azure SQL = DiskANN**.

```check
{
  "tag": "Exam style",
  "q": "You create a vector index in Azure SQL Database. Which value do you write for TYPE?",
  "options": [
    "'HNSW'",
    "'DiskANN'",
    "'IVFFlat'"
  ],
  "answer": 1,
  "hints": ["HNSW is the layered index of the picture. Azure SQL does not use it.", null, "That is an index type of other products."],
  "why": "The vector index of Azure SQL Database is of the type DiskANN."
}
```

## 7. In a real application

The ordering app has 3 million product chunks. With the index, a
question measures some thousand vectors, not 3 million. The
customer gets the answer in a moment, and the top 5 are, nearly
always, the true top 5.

```check
{
  "tag": "Exam style",
  "q": "The manager asks: 'If the index skips most rows, why do we trust the result for product search?' What is the best answer?",
  "options": [
    "The index reads all rows in the background",
    "The result is very near to exact, and for product recommendations a small difference in the last places has no effect. The gain is a fast answer",
    "The result is always identical to the exact search"
  ],
  "answer": 1,
  "hints": ["It does not. That would be an exact search.", null, "It is not guaranteed to be identical."],
  "why": "Approximate search trades a little accuracy for speed. For product search that exchange is good."
}
```

> [!WARNING]
> **Exam traps**
>
> - A vector index = **fewer calculations**, no scan of every row.
> - Layers: a **small top layer** is the window to the **dense
>   bottom layer**.
> - **HNSW** = Hierarchical Navigable Small World: the layered
>   picture.
> - Azure SQL Database uses **DiskANN**, not HNSW.
> - ANN **trades accuracy for speed**. Very close to exact, **not
>   guaranteed**.
> - You search the **index**. The database does the internal
>   calculations.

Next: [Approximate search in T-SQL](/learn/rag/approximate-search-in-t-sql).

## Key takeaways

- The index shows the way, so the search measures a small part of
  the vectors.
- Top layer: few vectors. Bottom layer: all vectors.
- The result is nearly exact, and much faster.
- The type in Azure SQL is DiskANN.
