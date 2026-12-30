---
title: "Keyword search"
lede: The second type of search does not use vectors at all. A keyword search looks for the words of the question in the text of the documents. It is very different from a vector search, and it is strong exactly where a vector search is weak. This lesson says what it does, and names the functions.
quiz:
  - q: "What does a keyword search find?"
    options:
      - "Documents that contain the exact words of the question"
      - "Documents with a similar meaning"
      - "Documents with the nearest vectors"
    answer: 0
    why: "It matches text on terms, tokens or phrases. It does not understand meaning."
  - q: "Two documents have many matching keywords. What is sure?"
    options:
      - "Nothing about their meaning. They can be about different things"
      - "They have the same meaning"
      - "Their vectors are identical"
    answer: 0
    why: "The same words can have another meaning."
  - q: "Which functions do a keyword search in Azure SQL Database?"
    options:
      - "CONTAINS, FREETEXT and CONTAINSTABLE"
      - "VECTOR_DISTANCE and VECTOR_SEARCH"
      - "AI_GENERATE_EMBEDDINGS"
    answer: 0
    why: "They are the full-text functions. The vector functions are for vector search."
  - q: "A customer searches for the product code 'GS-4420'. Which search is the best?"
    options:
      - "Keyword search"
      - "Vector search"
    answer: 0
    why: "A code is an exact word with no meaning to compare."
---

# Keyword Search

## 1. A different type of search

A **keyword search** finds the documents that have the **most
matching keywords** with the question.

```check
{
  "tag": "Predict",
  "q": "The question has the keywords 'gym' and 'shoes'. Which product does a keyword search NOT find?",
  "options": [
    "Gym shoes, black, size 42",
    "Cleaner for gym shoes",
    "Indoor training sneaker"
  ],
  "answer": 2,
  "hints": ["It has the two keywords.", "It has the two keywords too, although it is not a shoe.", null],
  "why": "'Indoor training sneaker' has the correct meaning and not one of the keywords. A keyword search cannot see it."
}
```

![An animation. The question has the keywords gym and shoes. In five product texts the matching words light up. Gym shoes black size 42: 2 keywords, found. Cleaner for gym shoes: 2 keywords, found, the same keywords and another meaning. Gym bag large: 1 keyword, found. Indoor training sneaker: 0 keywords, not found, although the meaning is the same. Coffee machine: 0, not found.](rag-13-keyword.svg)

## 2. Words are not meaning

Keep two facts in mind. They go in the two directions:

| Fact | Example |
|---|---|
| Many matching keywords **≠** the same meaning | "Cleaner for gym shoes" matches "gym shoes", and it is not a shoe |
| The same meaning **≠** many matching keywords | "Indoor training sneaker" is a gym shoe, and matches no keyword |

A keyword search:

- searches for **exact keywords** or words in the documents,
- matches text on **terms**, **tokens** or **phrases**,
- does **not** understand the meaning.

| Word | Meaning |
|---|---|
| **Term** | A word, or a phrase, that you search for |
| **Token** | One unit that the text is cut in to, usually one word |
| **Phrase** | Some words in a fixed order: `"gym shoes"` |

> The main point: a keyword search finds **exact words**, not
> **semantic meaning**.

```check
{
  "tag": "Stop and think",
  "q": "Which sentence about a keyword search is correct?",
  "options": [
    "It understands that 'sneaker' and 'shoe' are related",
    "It matches the text on terms, tokens or phrases, and does not understand the meaning",
    "It compares the angle between two vectors"
  ],
  "answer": 1,
  "hints": ["That is meaning. A keyword search has no knowledge of meaning.", null, "That is a vector search."],
  "why": "A keyword search compares words with words."
}
```

## 3. Where a keyword search is strong

The weak point is also the strong point. When the user wants one
**exact word**, a keyword search is precise and a vector search
is not.

| The user searches for | Better search |
|---|---|
| A product code: `GS-4420` | **Keyword** |
| A name, a brand, an error number | **Keyword** |
| "something for indoor training" | **Vector** |

```check
{
  "tag": "Exam style",
  "q": "Support staff search the ticket history for the exact error text 'ERR_PAYMENT_5031'. Which search do you select?",
  "options": [
    "Vector search",
    "Keyword search",
    "Approximate vector search with a larger K"
  ],
  "answer": 1,
  "hints": ["An error code has no meaning that an embedding can compare well.", null, "A larger K returns more rows that are near in meaning. The need is one exact text."],
  "why": "An exact code or word → keyword search."
}
```

## 4. The functions in Azure SQL Database

In Azure SQL Database, a keyword search is a **full-text search**.
It has system functions:

| Function | In short |
|---|---|
| **`CONTAINS`** | A precise match on a word or a phrase. A condition in `WHERE` |
| **`FREETEXT`** | A looser match on the words of a sentence, also other forms of the words. A condition in `WHERE` |
| **`CONTAINSTABLE`** | The same as `CONTAINS`, as a **table** in `FROM`, with a rank for each row |

```sql
-- CONTAINS: the exact phrase
SELECT ProductId, Name
FROM dbo.Products
WHERE CONTAINS(Description, N'"gym shoes"');

-- FREETEXT: the words of a sentence
SELECT ProductId, Name
FROM dbo.Products
WHERE FREETEXT(Description, N'shoes for the gym');

-- CONTAINSTABLE: a table with KEY and RANK
SELECT p.ProductId, p.Name, k.[RANK]
FROM CONTAINSTABLE(dbo.Products, Description, N'gym AND shoes') AS k
JOIN dbo.Products AS p ON p.ProductId = k.[KEY]
ORDER BY k.[RANK] DESC;
```

These functions need a **full-text index** on the text column.
This lesson only names them. The index is in
[Implement full-text search](/learn/intelligent-search/implement-full-text-search),
and each function with its options is in
[Full-text queries](/learn/intelligent-search/full-text-queries).

Note the difference in the order: a **rank** is better when it is
**higher**, so `ORDER BY RANK DESC`. A **distance** is better when
it is **lower**.

```check
{
  "tag": "Exam style",
  "q": "Select the TWO functions that do a keyword search.",
  "options": [
    "CONTAINS",
    "VECTOR_SEARCH",
    "FREETEXT",
    "VECTOR_DISTANCE"
  ],
  "answer": [0, 2],
  "hints": [null, "That is the approximate vector search.", null, "That is the exact vector search."],
  "why": "CONTAINS and FREETEXT (and CONTAINSTABLE) are the full-text functions. The VECTOR_ functions compare embeddings."
}
```

## 5. In a real application

The search box of the ordering app gets two types of input. A
customer writes "something warm for running": meaning. A shop
assistant writes "TJ-881": a code. For the code, the app uses a
keyword search on `Description` and `Name`.

```check
{
  "tag": "Exam style",
  "q": "The chat bot uses only a keyword search. A customer asks for 'footwear for the fitness studio'. The catalog has 'Gym shoes, black'. The bot answers that the shop has nothing. Why?",
  "options": [
    "No word of the question is in the product text, and a keyword search does not know that the meaning is the same",
    "The full-text index is damaged",
    "The value of K is too low"
  ],
  "answer": 0,
  "hints": [null, "A damaged index gives an error. Here the search ran and found no matching word.", "There is no row to rank, for each K."],
  "why": "The same meaning with other words: a keyword search returns nothing. This is the gap that a vector search fills."
}
```

> [!WARNING]
> **Exam traps**
>
> - Keyword search = **exact words**, **not** meaning.
> - It matches on **terms**, **tokens** or **phrases**.
> - Many matching keywords **≠** the same meaning, and the same
>   meaning **≠** matching keywords.
> - Functions: **`CONTAINS`**, **`FREETEXT`**,
>   **`CONTAINSTABLE`**. They need a **full-text index**.
> - Codes, names, exact phrases → **keyword**. Free descriptions →
>   **vector**.
> - **Rank**: higher is better. **Distance**: lower is better.

Next: [Why hybrid search](/learn/rag/why-hybrid-search).

## Key takeaways

- A keyword search counts matching words.
- It is precise for exact words and blind to meaning.
- In Azure SQL it is full-text search: `CONTAINS`, `FREETEXT`,
  `CONTAINSTABLE`.
- It is the opposite of a vector search, in strength and in
  weakness.
