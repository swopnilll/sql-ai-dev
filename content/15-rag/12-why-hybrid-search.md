---
title: "Why hybrid search"
lede: A vector search finds the meaning and can miss the exact word. A keyword search finds the exact word and cannot see the meaning. One word, "capital", shows why each of them alone is not sufficient, and why a RAG pipeline usually uses the two together. That is hybrid search.
quiz:
  - q: "What is a hybrid search?"
    options:
      - "A vector search and a keyword search, with their results combined"
      - "Two vector searches with different metrics"
      - "An exact search and then an approximate search"
    answer: 0
    why: "Hybrid = the best of the two: meaning from the vector search, exact words from the keyword search."
  - q: "What does a hybrid search return?"
    options:
      - "Documents that have a similar meaning and also exact word matches"
      - "Only documents with exact word matches"
      - "Only documents with a similar meaning"
    answer: 0
    why: "A document that is good in the two lists comes first."
  - q: "The word 'capital' is in four documents with four different meanings. Which search cannot tell them apart?"
    options:
      - "Keyword search"
      - "Vector search"
    answer: 0
    why: "For a keyword search, 'capital' is the same word in each document."
  - q: "Which search is usually the best choice for a RAG pipeline?"
    options:
      - "Hybrid search"
      - "Keyword search only"
      - "Vector search only"
    answer: 0
    why: "Users write free descriptions and exact terms. Hybrid search is correct for the two."
---

# Why Hybrid Search

## 1. One word, four meanings

Take the word **capital**:

| Text | The meaning of "capital" |
|---|---|
| "Canberra is the capital of Australia" | The main city of a country, a state or a province. Also a building |
| "Capital punishment in the law" | Crime and punishment |
| "Start a name with a capital letter" | Writing: a large letter |
| "Capital gains tax on an investment" | Finance: capital tax, capital investment, capital gains |

The **word** is the same four times. The **meaning** is different
four times.

```check
{
  "tag": "Predict",
  "q": "The question is 'capital of Australia'. A keyword search looks for the word 'capital'. How many of the four texts in the table does it find?",
  "options": [
    "1: only the text about Canberra",
    "4: each text has the word 'capital'",
    "0"
  ],
  "answer": 1,
  "hints": ["A keyword search does not know that only one of them is about a city.", null, "The word is in each of the four texts."],
  "why": "For a keyword search the four are equal: each has the keyword. It cannot tell the meanings apart."
}
```

## 2. Each search alone has a gap

![An animation of the question capital of Australia in three types of search on five texts. Keyword search finds the four texts that have the word capital and not the fifth. Vector search finds the two texts about the main city, also the one with no word capital. Hybrid search joins the two lists, and the text Canberra is the capital of Australia is rank 1 because it is in the two lists.](rag-14-capital.svg)

| | Its gap |
|---|---|
| **Keyword search only** | It returns all texts with the word, also the wrong meanings. And it misses a text that says the same thing with other words: "The main city of the nation: Canberra" |
| **Vector search only** | It returns texts that are near in meaning, also when they do not have the exact term that the user wrote. A code, a name or a precise word can be lost |

So in most cases you **cannot** rely on a keyword search alone,
and you **cannot** rely on a vector (semantic) search alone.

```check
{
  "tag": "Stop and think",
  "q": "Why does the fifth text, 'The main city of the nation: Canberra', show the limit of a keyword search?",
  "options": [
    "It is too short",
    "It has the correct meaning and does not have the keyword 'capital', so a keyword search does not find it",
    "It has the keyword two times"
  ],
  "answer": 1,
  "hints": ["The length is not the problem.", null, "The word 'capital' is not in it."],
  "why": "The same meaning in other words is not visible to a search on words."
}
```

## 3. Hybrid: the best of the two

A **hybrid search** combines the two:

| Part | It gives |
|---|---|
| **Vector search** | Documents that are **semantically similar**: the same meaning |
| **Keyword search** | Documents that **contain the exact words** |
| **Hybrid search** | The results of the two, **combined** |

The result: documents that **mean the same** and also have
**exact matches**. A document that is in the two lists comes
first.

Hybrid search is the best way to make a RAG pipeline more
efficient. It is the usual choice.

```check
{
  "tag": "Exam style",
  "q": "Customers of the ordering app write questions such as 'light running shoe like the X-200'. The question has a free description and an exact model name. Which search gives the best retrieval?",
  "options": [
    "Vector search only",
    "Keyword search only",
    "Hybrid search"
  ],
  "answer": 2,
  "hints": ["It finds light running shoes. It can rank the exact X-200 low.", "It finds 'X-200'. It does not understand 'light running shoe'.", null],
  "why": "A description (meaning) and a model name (exact word) in one question: hybrid search is correct for the two parts."
}
```

## 4. How the two lists become one

The vector search returns a list ordered by **distance**. The
keyword search returns a list ordered by **rank**. The two numbers
are of different types, so you cannot add them.

The solution is to use the **position** of each document in each
list, not its score. The formula has the name **reciprocal rank
fusion (RRF)**. It has its own lesson, with the T-SQL:
[Hybrid search with reciprocal rank fusion](/learn/intelligent-search/hybrid-search-with-rrf).

```check
{
  "tag": "Exam style",
  "q": "Select the TWO searches that a hybrid search combines.",
  "options": [
    "Vector (semantic) search",
    "Keyword (full-text) search",
    "A search on the primary key",
    "A second chat model"
  ],
  "answer": [0, 1],
  "hints": [null, null, "A key search returns one known row. It is not a search on text.", "A chat model is the generate step."],
  "why": "Hybrid = vector search + keyword search, with the results combined in one list."
}
```

## 5. In a real application

The chat bot of the ordering app uses a hybrid search in its
retrieve step: a vector search on `DescriptionVector`, a keyword
search on `Name` and `Description`, and one combined list. The top
K of that list go in the prompt.

```check
{
  "tag": "Exam style",
  "q": "The bot uses only a vector search. For the question 'do you have the TJ-881 in blue' it recommends three blue jackets, and not the TJ-881. What do you change?",
  "options": [
    "Add a keyword search and combine it with the vector search (hybrid)",
    "Use a larger value of K",
    "Change the metric from cosine to dot product"
  ],
  "answer": 0,
  "hints": [null, "More rows that are near in meaning do not put the exact code first.", "Another metric still compares meaning, not the exact code."],
  "why": "An exact product code is a case for keyword search. Hybrid search keeps the meaning and adds the exact match."
}
```

> [!WARNING]
> **Exam traps**
>
> - **Hybrid search = vector search + keyword search**, results
>   combined.
> - Vector search → **semantically similar**. Keyword search →
>   **exact words**.
> - One word can have many meanings: a keyword search cannot tell
>   them apart.
> - One meaning can have many wordings: a keyword search misses
>   them.
> - "The best retrieval for RAG", "meaning and exact terms" →
>   **hybrid**.
> - The lists are combined with **reciprocal rank fusion (RRF)**.

Next: [Practice: search for RAG](/learn/rag/practice-search-for-rag).

## Key takeaways

- Each search alone has a gap.
- Hybrid search runs the two and combines the results.
- The best documents have the correct meaning and the exact
  words.
- Hybrid search is the usual best choice for the retrieve step.
