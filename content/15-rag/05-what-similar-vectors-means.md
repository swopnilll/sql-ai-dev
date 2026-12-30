---
title: "What \"similar vectors\" means"
lede: The retrieve step must find the documents that are similar to the question. But what is "similar" for a list of 1,536 numbers? The answer is geometry. Each text is an arrow in a space, and two texts are similar when the angle between their arrows is small. This lesson is that one idea.
quiz:
  - q: "Two vectors have a small angle between them. What does it mean?"
    options:
      - "The two texts have a similar meaning"
      - "The two texts have the same length"
      - "The two texts are in the same table"
    answer: 0
    why: "Small angle = similar meaning. Large angle = different meaning."
  - q: "Which two things do you need to find similar vectors?"
    options:
      - "A space with many dimensions, and a formula such as cosine or dot product"
      - "A full-text index and a stoplist"
      - "A chat model and a prompt"
    answer: 0
    why: "The space arranges the vectors. The formula gives a number for how near two of them are."
  - q: "The distance between the question and a document is large. What is true?"
    options:
      - "The similarity is low"
      - "The similarity is high"
      - "Nothing. Distance and similarity are not related"
    answer: 0
    why: "Distance is the inverse of similarity. Large distance = low similarity."
  - q: "Which two columns does the document table have for a vector search?"
    options:
      - "A text column and a vector column"
      - "Two text columns"
      - "A vector column and a JSON column"
    answer: 0
    why: "The text is what the model reads later. The vector is what the search compares."
---

# What "Similar Vectors" Means

## 1. The table: a text and a vector

The document table has two important columns:

| Column | Example | Used for |
|---|---|---|
| The **text** | `Description`: "Light shoe for indoor training" | The prompt. The model reads it |
| The **vector** | `DescriptionVector`: `[0.012, -0.034, …]` | The search. The database compares it |

You made the vector column in
[Generate embeddings for a table](/learn/models-and-embeddings/generate-embeddings-for-a-table).

## 2. The vectors make a space

A vector is a list of numbers. A list of numbers is also a
**position**: two numbers are a point on paper, three numbers are
a point in a room. 1,536 numbers are a point in a space with
1,536 dimensions. That is a **high-dimensional space**.

You cannot see such a space, but the idea is the same as on paper:
**each document has its place**. Documents with a similar meaning
are in the same area.

The question of the user gets a vector too, from the **same**
embedding model. So the question is also a point in the same
space.

```check
{
  "tag": "Predict",
  "q": "The question 'gym shoes' is put in the same space as the products. Which product do you expect nearest to it?",
  "options": [
    "Coffee machine",
    "Indoor training sneaker",
    "They are all at the same distance"
  ],
  "answer": 1,
  "hints": ["A coffee machine has no relation to shoes or to a gym.", null, "If all were at the same distance, the space would tell you nothing."],
  "why": "The embedding model puts texts with a similar meaning in the same area. A sneaker for training is near to gym shoes, although no word is the same."
}
```

## 3. Near = a small angle

See each vector as an **arrow** from the centre of the space. To
compare two arrows, look at the **angle** between them.

![An animation. The question gym shoes is an orange arrow. Three products are blue arrows. The angle to Indoor training sneaker is 12 degrees: similarity 0.98, distance 0.02. The angle to Gym bag is 35 degrees: similarity 0.82, distance 0.18. The angle to Coffee machine is 70 degrees: similarity 0.34, distance 0.66.](rag-7-angle.svg)

| Angle between the two vectors | Meaning |
|---|---|
| **Small** | The texts are **similar** in meaning |
| **Large** | The texts are **different** in meaning |

The *distance* between the question and a document is a function
of this angle. So "find the nearest vectors" and "find the vectors
with the smallest angle" are the same task.

```check
{
  "tag": "Stop and think",
  "q": "Document A makes an angle of 8 degrees with the question. Document B makes an angle of 64 degrees. Which one goes in the prompt first?",
  "options": [
    "Document A",
    "Document B",
    "You cannot know from the angle"
  ],
  "answer": 0,
  "hints": [null, "A large angle means a different meaning.", "The angle is exactly what the search measures."],
  "why": "The smaller the angle, the more similar the meaning. A is ranked before B."
}
```

## 4. The formula: cosine and dot product

The database does not draw arrows. It uses a formula that gives
one number for two vectors. The two main formulas:

| Formula | What it does |
|---|---|
| **Cosine similarity** | Looks **only** at the angle. The length of the vectors has no effect |
| **Dot product** | Looks at the angle **and** at the lengths. For vectors of length 1 it gives the same order as cosine |

Embeddings from OpenAI models have length 1, so the two give the
same ranking. **Cosine** is the usual choice for text.

In T-SQL you select the formula with a word: `'cosine'` or
`'dot'`. There is a third one, `'euclidean'` (the straight line
between the ends of the arrows). The detail is in
[VECTOR_DISTANCE](/learn/intelligent-search/vector-distance).

So you need **two things** to find similar vectors:

1. A **high-dimensional space** that arranges the vectors.
2. A **mathematical formula**, cosine or dot product, that gives
   a similarity score for two vectors. Inside, it calculates the
   angle.

```check
{
  "tag": "Exam style",
  "q": "Select the TWO things that are necessary to find similar vectors.",
  "options": [
    "A high-dimensional space in which the vectors are arranged",
    "A formula such as cosine similarity or dot product",
    "A list of keywords for each document",
    "A chat model"
  ],
  "answer": [0, 1],
  "hints": [null, null, "Keywords are for a keyword search. A vector search does not use them.", "The chat model writes the answer. It is not part of the comparison."],
  "why": "The space gives each vector a place. The formula gives a number for how near two vectors are."
}
```

## 5. Distance is the inverse of similarity

Two words for the same measurement, in opposite directions:

| | Similar texts | Different texts |
|---|---|---|
| **Similarity** | **High** | Low |
| **Distance** | **Low** | High |

Azure SQL returns a **distance**. So in a query you want the
**lowest** numbers: `ORDER BY distance` ascending. For cosine:
`distance = 1 − similarity`.

```check
{
  "tag": "Exam style",
  "q": "A query returns the cosine distance for four products: 0.71, 0.09, 0.33, 0.52. Which product is the most similar to the question?",
  "options": [
    "The one with 0.71",
    "The one with 0.09",
    "The one with 0.52"
  ],
  "answer": 1,
  "hints": ["That is the largest distance, so the least similar.", null, "Look for the lowest number, not the middle."],
  "why": "Low distance = high similarity. 0.09 is the nearest."
}
```

## 6. In a real application

In the ordering app, each row of `dbo.Products` is an arrow in the
space. The question "shoes for indoor training" becomes one more
arrow. The stored procedure asks: which product arrows make the
smallest angle with the question arrow?

```check
{
  "tag": "Exam style",
  "q": "The products were embedded with model A. A developer embeds the questions with model B, which also gives 1,536 numbers. The query runs, but the results are not related to the question. Why?",
  "options": [
    "The two models arrange the texts in two different spaces, so the angles have no meaning",
    "1,536 dimensions are too many",
    "Cosine does not work with 1,536 dimensions"
  ],
  "answer": 0,
  "hints": [null, "It is the normal size of text-embedding-3-small.", "Cosine works with each number of dimensions."],
  "why": "An angle has a meaning only between vectors in the same space. Use the same model for the rows and for the question."
}
```

> [!WARNING]
> **Exam traps**
>
> - **Small angle = similar**. **Large angle = different**.
> - Two things: a **high-dimensional space** + a **formula**
>   (cosine, dot product).
> - **Distance** and **similarity** are opposite. Azure SQL gives
>   the **distance**: lower is better.
> - **Cosine** looks only at the angle. The usual metric for text.
> - The question and the rows need the **same** embedding model.

Next: [Vector search is semantic search](/learn/rag/vector-search-is-semantic-search).

## Key takeaways

- A vector is a position in a space with many dimensions.
- Similar meaning = small angle between the vectors.
- Cosine and dot product change the angle in to a number.
- Low distance means high similarity.
