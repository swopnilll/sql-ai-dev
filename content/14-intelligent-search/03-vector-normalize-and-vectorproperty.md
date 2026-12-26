---
title: "VECTOR_NORMALIZE and VECTORPROPERTY"
lede: Two small functions that examine or change one vector. You will not use them each day, but the exam names them. Know what goes in, what comes out, and how each name is written.
quiz:
  - q: "What does VECTOR_NORMALIZE give?"
    options:
      - "A vector with the same direction and a length of 1"
      - "The length of the vector, as a number"
      - "The number of dimensions"
    answer: 0
    why: "A vector comes back. The number is from VECTOR_NORM."
  - q: "Which three values can the second argument of VECTOR_NORMALIZE have?"
    options:
      - "'norm1', 'norm2', 'norminf'"
      - "'cosine', 'euclidean', 'dot'"
      - "'float16', 'float32', 'float64'"
    answer: 0
    why: "The three norm types. The second list is for VECTOR_DISTANCE."
  - q: "Which call gives the number of dimensions of a vector?"
    options:
      - "VECTORPROPERTY(embedding, 'Dimensions')"
      - "VECTOR_PROPERTY(embedding, 'Dimensions')"
      - "LEN(embedding)"
    answer: 0
    why: "VECTORPROPERTY has no underscore."
  - q: "What does VECTORPROPERTY(embedding, 'BaseType') give for a default vector column?"
    options:
      - "float32"
      - "1536"
      - "vector"
    answer: 0
    why: "The base type. float32 is the default, float16 is the preview type."
  - q: "What does VECTOR_NORMALIZE give when the input is NULL?"
    options:
      - "NULL"
      - "A vector of zeros"
      - "An error"
    answer: 0
    why: "NULL in, NULL out."
  - q: "You normalize a vector from an Azure OpenAI embedding model with 'norm2'. What changes?"
    options:
      - "Nothing important. Those vectors have a length of 1 already"
      - "The number of dimensions"
      - "The base type"
    answer: 0
    why: "The OpenAI embedding models give normalized vectors."
---

# VECTOR_NORMALIZE and VECTORPROPERTY

## 1. Normalize: the same direction, length 1

A vector has a **direction** (its meaning) and a **length** (its
magnitude). Some models give vectors of length 1. Other models give
vectors of different lengths, and then two vectors are difficult to
compare.

```check
{
  "tag": "Predict",
  "q": "A vector is [3, 4]. Its length is 5. You want a vector that points in the same direction but has a length of 1. What do you do with each number?",
  "options": [
    "Subtract 4 from each number",
    "Divide each number by 5",
    "Set each number to 1"
  ],
  "answer": 1,
  "hints": ["[-1, 0] points in a different direction.", null, "[1, 1] points in a different direction."],
  "why": "[3/5, 4/5] = [0.6, 0.8]. The proportion between the numbers is the same, so the direction is the same. That is what VECTOR_NORMALIZE does."
}
```

![An animation: the arrow to the point 3, 4 has length 5 and becomes shorter until its end is on the circle of length 1, at 0.6, 0.8. It does not turn. Three norm types for the vector 3, 4: norm1 gives 7 and the normalized vector 0.43, 0.57. norm2 gives 5 and 0.6, 0.8. norminf gives 4 and 0.75, 1. VECTOR_NORM gives the number, VECTOR_NORMALIZE gives the vector.](search-5-normalize.svg)

```sql
SELECT VECTOR_NORMALIZE(embedding, 'norm2') AS unit_vector,   -- a vector
       VECTOR_NORM(embedding, 'norm2')      AS length          -- a number
FROM dbo.Reviews;
```

| Norm type | The length is … |
|---|---|
| `'norm1'` | The **sum** of the absolute values |
| `'norm2'` | The **Euclidean** length: the square root of the sum of the squares |
| `'norminf'` | The **maximum** absolute value (the infinity norm) |

An absolute value is the number with no plus or minus sign.

For the exam, know that there are **three** types and their names.
You do not need to calculate them.

```check
{
  "tag": "Exam style",
  "q": "You need the Euclidean length of each stored vector, as one number for each row. Which expression?",
  "options": [
    "VECTOR_NORM(embedding, 'norm2')",
    "VECTOR_NORMALIZE(embedding, 'norm2')",
    "VECTORPROPERTY(embedding, 'Dimensions')"
  ],
  "answer": 0,
  "hints": [null, "That gives a vector, not one number.", "That gives how many numbers the vector has, not its length."],
  "why": "NORM = the number. NORMALIZE = the vector. Euclidean = 'norm2'."
}
```

```check
{
  "tag": "Exam style",
  "q": "Which statement about VECTOR_NORMALIZE(v, 'norm2') is correct?",
  "options": [
    "The result has fewer dimensions than v",
    "The result has the same direction as v and a length of 1",
    "The result is the distance between v and zero"
  ],
  "answer": 1,
  "hints": ["The number of dimensions does not change.", null, "That is a number. The function gives a vector."],
  "why": "Normalization changes only the length."
}
```

```check
{
  "tag": "Exam style",
  "q": "The column embedding has vectors from text-embedding-3-small. A query adds VECTOR_NORMALIZE(embedding, 'norm2') to each row before a search, and it is slow. Is the function necessary?",
  "options": [
    "Yes, always",
    "No. The Azure OpenAI embedding models give vectors of length 1, so the result is the same",
    "Yes, because the column is float32"
  ],
  "answer": 1,
  "hints": ["Look at what this model gives.", null, "The base type is not related to the length."],
  "why": "Normalize when the model does NOT give unit vectors. For OpenAI embeddings it is work with no effect."
}
```

## 2. VECTORPROPERTY: examine a vector

```sql
SELECT VECTORPROPERTY(embedding, 'Dimensions') AS dimensions,   -- 1536
       VECTORPROPERTY(embedding, 'BaseType')   AS base_type     -- float32
FROM dbo.Reviews;
```

| Property | Gives |
|---|---|
| `'Dimensions'` | How many numbers the vector has, for example `1536` |
| `'BaseType'` | The type of each number, for example `float32` |

The name is one word: **`VECTORPROPERTY`**. The other vector
functions have an underscore: `VECTOR_NORMALIZE`, `VECTOR_NORM`,
`VECTOR_DISTANCE`.

```check
{
  "tag": "Exam style",
  "q": "Which query gives the number of dimensions of the vectors in the column embedding?",
  "options": [
    "SELECT VECTORPROPERTY(embedding, 'Dimensions') FROM dbo.Products;",
    "SELECT VECTOR_PROPERTY(embedding, 'Dimensions') FROM dbo.Products;",
    "SELECT VECTOR_NORM(embedding, 'norm1') FROM dbo.Products;"
  ],
  "answer": 0,
  "hints": [null, "This function name has no underscore.", "That gives a length, not the number of dimensions."],
  "why": "VECTORPROPERTY, one word, with the property 'Dimensions'."
}
```

## 3. In a real application

In the ordering app:

| Situation | Function |
|---|---|
| A second team loads vectors from a different model in to a staging table. Before the load in to `vector(1536)`, you verify their size | `VECTORPROPERTY(v, 'Dimensions')` |
| A report must show if a table uses the preview type | `VECTORPROPERTY(v, 'BaseType')` |
| The company adds an open-source model that does not give unit vectors | `VECTOR_NORMALIZE(v, 'norm2')` before you store them |

```check
{
  "tag": "Exam style",
  "q": "A new embedding model gives vectors with lengths between 0.5 and 30. The search results are bad, because long vectors always win with one of the distance metrics. What do you do when you store the vectors?",
  "options": [
    "Store VECTOR_NORMALIZE(v, 'norm2') in place of v",
    "Store VECTOR_NORM(v, 'norm2') in place of v",
    "Change the column to float16"
  ],
  "answer": 0,
  "hints": [null, "That is one number. The meaning of the vector is lost.", "That changes the storage, not the lengths."],
  "why": "After normalization all vectors have length 1, so only the direction, which is the meaning, decides."
}
```

> [!WARNING]
> **Exam traps**
>
> - **`VECTOR_NORMALIZE(v, type)`** → a **vector**, same direction,
>   length 1.
> - **`VECTOR_NORM(v, type)`** → a **number**, the length.
> - Norm types: **`'norm1'`** (sum), **`'norm2'`** (Euclidean),
>   **`'norminf'`** (maximum).
> - Do not mix them with the distance metrics: cosine, euclidean,
>   dot.
> - **`VECTORPROPERTY`**: **no underscore**. Properties:
>   **`'Dimensions'`** and **`'BaseType'`**.
> - `NULL` in → `NULL` out.
> - Azure OpenAI embeddings are **normalized already**.

Next: [VECTOR_DISTANCE: compare two vectors](/learn/intelligent-search/vector-distance).

## Key takeaways

- Normalize = keep the direction, make the length 1.
- NORM gives a number. NORMALIZE gives a vector.
- VECTORPROPERTY tells the size and the base type.
- One name has no underscore.
