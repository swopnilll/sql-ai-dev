---
title: "Retrieval decides the answer"
lede: You know the RAG flow and you can call the model. Now look at the first step again. If the retrieve step returns the wrong rows, the model writes a wrong answer, and no later step can repair it. This lesson says why the search is the most important part, and gives the map of the next lessons.
quiz:
  - q: "A RAG answer is wrong. The chat model is good and the prompt is correct. Where do you look first?"
    options:
      - "The retrieve step: which chunks did the search return?"
      - "The size of the chat model"
      - "The JSON path that reads the response"
    answer: 0
    why: "The model writes from the chunks that it gets. Wrong chunks give a wrong answer."
  - q: "What does the quality of the retrieve step depend on?"
    options:
      - "The search and the ranking"
      - "The number of tokens in the answer"
      - "The name of the stored procedure"
    answer: 0
    why: "The search finds the candidates. The ranking puts the best ones first. The top K go in the prompt."
  - q: "What is 'top K'?"
    options:
      - "The K most relevant documents or chunks that the search returns"
      - "The K largest tables in the database"
      - "The K most recent questions"
    answer: 0
    why: "K is a number that you select, for example 3, 5 or 10."
  - q: "What does the retrieve step compare?"
    options:
      - "The embedding of the question with the embeddings of the documents"
      - "The question with the answer of the model"
      - "Two chat models"
    answer: 0
    why: "The question becomes a vector. The search compares it with the stored vectors and gets the most relevant rows."
---

# Retrieval Decides the Answer

## 1. Where you are

In [What is RAG](/learn/rag/what-is-rag) you saw three steps:
**retrieve → augment → generate**. The last two lessons were about
*augment* and *generate*. The next lessons go back to the first
step, **retrieve**, and look inside it.

```check
{
  "tag": "Predict",
  "q": "The chat bot of the ordering app gets the question 'shoes for indoor training'. The search returns three chunks: a shoe cleaner, a gym bag and a coffee machine. The chat model is the best model that you can buy. What does the customer get?",
  "options": [
    "A correct answer. A good model knows which shoes are good",
    "A wrong answer. The model can only write from the chunks that it gets",
    "An error message from the database"
  ],
  "answer": 1,
  "hints": ["The prompt says: answer only from the context. The context has no shoes.", null, "Nothing fails. The query runs, the model answers. The answer is only wrong."],
  "why": "The model does not see the table. It sees only the chunks in the prompt. Wrong chunks in, wrong answer out."
}
```

## 2. The retrieve step is the base

![An animation with two lanes. The question and the chat model are the same in the two lanes. With good retrieval the top 3 chunks are the correct shoes and the answer is correct. With broken retrieval the top 3 chunks are a cleaner, a gym bag and a coffee machine, and the answer is wrong.](rag-6-retrieval-decides.svg)

A RAG application is only as good as its **retrieval pipeline**.
That pipeline does two things:

1. It compares the **vector of the question** with the **vectors
   of the documents** in the database.
2. It returns the **most relevant** documents.

If this part is broken, all the other parts are of no use: the
prompt, the chat model, the JSON. They work correctly on the wrong
data.

```check
{
  "tag": "Stop and think",
  "q": "A team has a RAG chat bot that gives bad answers. They change to a larger and more expensive chat model. The answers stay bad. What is the most probable cause?",
  "options": [
    "The new model is not large enough",
    "The retrieve step returns chunks that are not relevant, and a better model cannot repair that",
    "The answers are too short"
  ],
  "answer": 1,
  "hints": ["A larger model still gets the same chunks.", null, "The length of the answer is not related to its correctness."],
  "why": "The generate step can only be as good as the retrieve step. Correct the search first."
}
```

## 3. What makes the retrieve step good

Two words: **search** and **ranking**.

| Part | What it does |
|---|---|
| **Search** | Finds the rows that can be relevant to the question |
| **Ranking** | Puts the most relevant rows first |
| **Top K** | Keeps only the first **K** rows. These go in the prompt |

**K** is a number that you select: 3, 5, 10. "Top K chunks" means
"the K most relevant chunks".

A chunk is one part of a document. You made them in
[Chunks](/learn/models-and-embeddings/chunks). The search returns
chunks or full documents. It depends on what you stored.

If the search or the ranking is bad, the retrieval pipeline is
bad, and the RAG application is bad. That is why the exam, and
the next lessons, give so much attention to the search functions
of Azure SQL Database.

```check
{
  "tag": "Exam style",
  "q": "The search finds 40 chunks that are related to the question. The correct chunk is in the 40, but it is number 23. The prompt takes the top 5. What is the problem?",
  "options": [
    "The search: it did not find the chunk",
    "The ranking: the chunk was found, but it is not in the top K",
    "The chat model: it must read all 40"
  ],
  "answer": 1,
  "hints": ["The chunk is in the 40, so the search found it.", null, "The model gets only the top 5. It never sees number 23."],
  "why": "To find a row is not sufficient. It must be ranked high, because only the top K go in the prompt."
}
```

## 4. The map of the next lessons

Azure SQL Database has three types of search for the retrieve
step. See how they relate before the detail.

![An animated map. The retrieve step has three types of search. Vector search compares the meaning, and is exact with VECTOR_DISTANCE or approximate with a vector index and VECTOR_SEARCH. Keyword search compares the words with a full-text index. Hybrid search joins the two lists.](rag-15-search-map.svg)

| Lesson | Question that it answers |
|---|---|
| [What "similar vectors" means](/learn/rag/what-similar-vectors-means) | How can two texts be "near"? |
| [Vector search is semantic search](/learn/rag/vector-search-is-semantic-search) | What does a vector search find? |
| [Exact or approximate](/learn/rag/exact-or-approximate) | Two types of vector search: which one? |
| [Exact search in T-SQL](/learn/rag/exact-search-in-t-sql) | The query, row by row |
| [How a vector index works](/learn/rag/how-a-vector-index-works) | Why is approximate search fast? |
| [Approximate search in T-SQL](/learn/rag/approximate-search-in-t-sql) | The index and the query |
| [Keyword search](/learn/rag/keyword-search) | A search on words |
| [Why hybrid search](/learn/rag/why-hybrid-search) | Why not one type only? |
| [Practice: search for RAG](/learn/rag/practice-search-for-rag) | Can you do it with no notes? |

The section [Intelligent search](/learn/intelligent-search/the-vector-data-type)
has the full syntax and the limits of each function. These lessons
are the *why*, in the order of a RAG pipeline.

## 5. In a real application

The ordering app has `dbo.Products`: a text column `Description`
and a vector column `DescriptionVector`. The chat bot gets a
question, the stored procedure searches this table, and the top K
rows go in the prompt.

```check
{
  "tag": "Exam style",
  "q": "The product team says: 'The bot recommends products that are not related to the question.' You can change one thing this week. Which change is the most probable correction?",
  "options": [
    "Improve the search and the ranking in the stored procedure",
    "Add more text to the system instructions",
    "Increase the maximum length of the answer"
  ],
  "answer": 0,
  "hints": [null, "Instructions cannot make a relevant product from chunks that are not relevant.", "A longer answer from the wrong chunks is a longer wrong answer."],
  "why": "Products that are not related to the question come from the retrieve step. Correct the search and the ranking."
}
```

> [!WARNING]
> **Exam traps**
>
> - A wrong answer from a good model → look at the **retrieve**
>   step first.
> - Retrieval quality = **search** + **ranking**.
> - Only the **top K** chunks go in the prompt. A chunk that is
>   found but ranked low is not used.
> - The retrieve step compares the **question vector** with the
>   **document vectors**.
> - A better chat model does **not** repair bad retrieval.

Next: [What "similar vectors" means](/learn/rag/what-similar-vectors-means).

## Key takeaways

- The model writes only from the chunks that it gets.
- Bad retrieval makes all the later steps useless.
- Good retrieval = good search and good ranking, then top K.
- Three types of search: vector, keyword, hybrid.
