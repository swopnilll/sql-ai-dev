---
title: "Vector search is semantic search"
lede: You know what "near" means for two vectors. A search that uses this is a vector search. It has a second name, semantic search, and it is the first of the three types of search. This lesson says what it finds, and what a search on words cannot find.
quiz:
  - q: "What is a vector search?"
    options:
      - "A search that finds the stored vectors that are nearest to the vector of the question"
      - "A search that counts the matching words"
      - "A search on the primary key"
    answer: 0
    why: "It compares vector embeddings, with cosine or dot product, and returns the nearest."
  - q: "What is the relation between vector search and semantic search?"
    options:
      - "They are two names for the same search"
      - "Semantic search is a keyword search"
      - "Vector search is exact and semantic search is approximate"
    answer: 0
    why: "Semantic = about meaning. A vector search compares meaning."
  - q: "Two texts have the same keywords. What do you know about their meaning?"
    options:
      - "Nothing sure. They can have a completely different meaning"
      - "They have the same meaning"
      - "They have the opposite meaning"
    answer: 0
    why: "'Cleaner for gym shoes' and 'Gym shoes' have the same words and are different products."
  - q: "How many types of vector search does Azure SQL Database have?"
    options:
      - "Two: exact and approximate"
      - "One"
      - "Three: cosine, dot and euclidean"
    answer: 0
    why: "Cosine, dot and euclidean are metrics. The two types of search are exact and approximate."
---

# Vector Search Is Semantic Search

## 1. The definition

A **vector search** is a way to search data with **vector
embeddings**. It finds the stored vectors that are **closest** to
the vector of the query.

The steps are the ones from the last lesson:

1. Take the vector of the question.
2. Take the vectors of the documents.
3. Calculate cosine or dot product for each pair.
4. Small angle → similar. Large angle → different.
5. Return the nearest.

**Vector search** and **semantic search** are two names for the
same thing. *Semantic* means "about the meaning".

```check
{
  "tag": "Predict",
  "q": "The question is 'shoes for the gym'. The table has 'Indoor training sneaker'. Not one word is the same. Can a vector search find this product?",
  "options": [
    "No. A search needs one shared word or more",
    "Yes. The two texts have a similar meaning, so their vectors are near",
    "Only if you add the word 'gym' to the product name"
  ],
  "answer": 1,
  "hints": ["That is true for a search on words. A vector search does not look at the words.", null, "You do not change the data. The embedding model already put the two texts near each other."],
  "why": "A vector search compares the meaning. Shared words are not necessary."
}
```

## 2. Meaning, not words

![An animation. On a map of meaning, the question shoes for the gym lands between three shoe products, and these three are the nearest. Vector search returns Gym shoes, Indoor training sneaker and Running shoe. Keyword search returns Gym shoes, Cleaner for gym shoes and Gym bag.](rag-8-meaning-map.svg)

This is the strong point of a vector search. It returns texts that
are **similar in meaning**.

A **keyword search** is different. It finds texts that have the
same **keywords**. The results can **sound** similar and still
have a completely different meaning.

| | Vector search (semantic) | Keyword search |
|---|---|---|
| Compares | The **meaning** | The **words** |
| "Indoor training sneaker" for "shoes for the gym" | **Found**: the same meaning | Not found: no shared word |
| "Cleaner for gym shoes" for "shoes for the gym" | Not near: another meaning | **Found**: shared words |

So a vector search does not depend on the number of matching
keywords. It depends on the meaning.

```check
{
  "tag": "Exam style",
  "q": "Customers of the ordering app write questions in their own words: 'something warm for a winter run'. The product names use other words: 'Thermal running jacket'. Which search finds the product?",
  "options": [
    "Vector (semantic) search",
    "Keyword search",
    "LIKE '%warm%'"
  ],
  "answer": 0,
  "hints": [null, "'warm' and 'winter' are not in the product name.", "The product name has no 'warm'."],
  "why": "Other words, the same meaning: that is the case for a semantic search."
}
```

```check
{
  "tag": "Exam style",
  "q": "A search for 'apple pie recipe' returns 'Apple laptop repair' as a top result. Which type of search probably made this result?",
  "options": [
    "Keyword search: the two texts share the word 'apple'",
    "Vector search: the two texts have a similar meaning",
    "A search on the primary key"
  ],
  "answer": 0,
  "hints": [null, "A pie and a laptop are far apart in meaning.", "A key search returns one exact row."],
  "why": "The same keyword, a completely different meaning. That is the typical error of a keyword search."
}
```

## 3. Two types of vector search

Azure SQL Database has **two** types of vector search:

| Type | Idea |
|---|---|
| **Exact search** | Compare the question with each row |
| **Approximate search** | Build a **vector index** first, then search the index |

The next lesson compares them:
[Exact or approximate](/learn/rag/exact-or-approximate).

```check
{
  "tag": "Stop and think",
  "q": "Which sentence is correct?",
  "options": [
    "Cosine and dot product are the two types of vector search",
    "Exact and approximate are the two types of vector search. Cosine and dot product are formulas that the two types can use",
    "Semantic search is a third type of vector search"
  ],
  "answer": 1,
  "hints": ["They are formulas (metrics), not types of search.", null, "Semantic search is another name for vector search."],
  "why": "Type of search = how many rows it measures (all, or a part by an index). Metric = how it measures one pair."
}
```

## 4. In a real application

The chat bot of the ordering app gets free text from customers.
Customers do not know the product names. A vector search on
`DescriptionVector` lets them describe what they want.

```check
{
  "tag": "Exam style",
  "q": "The support team of the ordering app says: 'Customers ask how to send a product back, but the help article is named Returns and refunds policy. The search does not find it.' The current search is a keyword search. What do you add?",
  "options": [
    "A vector search on the embeddings of the help articles",
    "A second keyword search",
    "A larger chat model"
  ],
  "answer": 0,
  "hints": [null, "A second search on words has the same problem: the words are different.", "The model can only use what the search returns."],
  "why": "'Send a product back' and 'returns' have the same meaning and different words. A semantic search finds the article."
}
```

> [!WARNING]
> **Exam traps**
>
> - **Vector search = semantic search**. Two names.
> - It finds the vectors **closest** to the query vector, with
>   **cosine** or **dot product**.
> - It finds a similar **meaning**. Shared words are not
>   necessary.
> - A keyword search can return texts with the same words and
>   **another** meaning.
> - Two **types**: **exact** and **approximate**. Do not confuse
>   them with the **metrics**.

Next: [Exact or approximate](/learn/rag/exact-or-approximate).

## Key takeaways

- A vector search compares embeddings and returns the nearest.
- It is a search on meaning: semantic search.
- A keyword search compares words, and can be wrong on meaning.
- There are two types of vector search: exact and approximate.
