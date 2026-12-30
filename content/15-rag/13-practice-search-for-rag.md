---
title: "Practice: search for RAG"
lede: No new content. This lesson is only questions, on the last eight lessons, in the same order. Do not look back. Each question that you miss shows you which lesson to read again.
quiz:
  - q: "Which part of a RAG pipeline decides the quality of the answer the most?"
    options:
      - "The retrieve step: the search and the ranking"
      - "The size of the chat model"
      - "The format of the response"
    answer: 0
    why: "The model writes only from the top K chunks that the search returns."
  - q: "Low distance means …"
    options:
      - "High similarity"
      - "Low similarity"
    answer: 0
    why: "Distance is the inverse of similarity."
  - q: "Exact search uses … and approximate search uses …"
    options:
      - "VECTOR_DISTANCE … a vector index with VECTOR_SEARCH"
      - "VECTOR_SEARCH … VECTOR_DISTANCE with no index"
      - "CONTAINS … FREETEXT"
    answer: 0
    why: "Exact = each row, VECTOR_DISTANCE. Approximate = the index, VECTOR_SEARCH."
  - q: "The type of a vector index in Azure SQL Database is …"
    options:
      - "DiskANN"
      - "HNSW"
    answer: 0
    why: "HNSW is the layered index of the usual picture. Azure SQL uses DiskANN."
  - q: "A keyword search finds …"
    options:
      - "Exact words, not meaning"
      - "Meaning, not exact words"
    answer: 0
    why: "It matches on terms, tokens or phrases."
  - q: "Hybrid search combines …"
    options:
      - "Vector search and keyword search"
      - "Exact search and approximate search"
      - "Cosine and dot product"
    answer: 0
    why: "Meaning from the vectors, exact words from the keywords."
---

# Practice: Search for RAG

## 1. The full picture, one time

Press play. Before each step, say what comes next.

```flow
{
  "title": "One question through the retrieve step",
  "counter": { "label": "Chunks in the prompt (K)", "expected": 3 },
  "actors": [
    { "id": "user", "label": "Customer", "icon": "user" },
    { "id": "db", "label": "SQL database", "icon": "database" },
    { "id": "emb", "label": "Embedding model", "icon": "cloud" },
    { "id": "llm", "label": "Chat model", "icon": "cloud" }
  ],
  "steps": [
    { "title": "The question", "text": "The customer asks for shoes for indoor training.", "from": "user", "to": "db", "label": "the question", "status": { "db": { "text": "Stored procedure starts", "tone": "info" } } },
    { "title": "Embed the question", "text": "The same embedding model that made the row vectors makes the question vector.", "from": "db", "to": "emb", "label": "the text" },
    { "title": "The question vector", "text": "1,536 numbers come back. The question is now a point in the same space as the rows.", "from": "emb", "to": "db", "label": "vector(1536)", "status": { "db": { "text": "Has @query", "tone": "info" } } },
    { "title": "Search", "text": "Exact: VECTOR_DISTANCE on each row. Approximate: VECTOR_SEARCH on the vector index. Hybrid: a keyword search too.", "focus": "db", "status": { "db": { "text": "Searching", "tone": "warn" } } },
    { "title": "Rank and keep the top K", "text": "Lowest distance first. Only the top 3 stay.", "focus": "db", "count": 3, "status": { "db": { "text": "Top 3 chunks", "tone": "ok" } } },
    { "title": "The augmented prompt", "text": "Instructions + the 3 chunks + the question go to the chat model.", "from": "db", "to": "llm", "label": "the prompt" },
    { "title": "The answer", "text": "The model writes from the chunks. Good chunks, good answer.", "from": "llm", "to": "db", "label": "JSON response", "status": { "llm": { "text": "Wrote from 3 chunks", "tone": "ok" } } },
    { "title": "Back to the customer", "text": "The procedure takes the text from the JSON and returns it.", "from": "db", "to": "user", "label": "the answer", "status": { "user": { "text": "Got the answer", "tone": "ok" } } }
  ]
}
```

## 2. Retrieval and similar vectors

```check
{
  "tag": "Recall",
  "q": "A RAG application gives answers that are well written and wrong. Which part do you examine first?",
  "options": [
    "The chunks that the search returned",
    "The temperature of the chat model",
    "The font of the app"
  ],
  "answer": 0,
  "hints": [null, "The temperature changes the style, not the facts in the prompt.", "Not related."],
  "why": "Bad retrieval makes the rest useless. Lesson: Retrieval decides the answer."
}
```

```check
{
  "tag": "Recall",
  "q": "What makes two vectors 'similar'?",
  "options": [
    "They have the same number of dimensions",
    "The angle between them is small",
    "They are in the same row"
  ],
  "answer": 1,
  "hints": ["All vectors of one column have the same number of dimensions. It says nothing about the meaning.", null, "One row has one vector."],
  "why": "Small angle = similar meaning. Lesson: What similar vectors means."
}
```

```check
{
  "tag": "Recall",
  "q": "Which two formulas are the main ones to calculate the similarity of two vectors?",
  "options": [
    "Cosine similarity and dot product",
    "SUM and AVG",
    "CONTAINS and FREETEXT"
  ],
  "answer": 0,
  "hints": [null, "They are aggregates on a column of numbers.", "They are keyword search functions."],
  "why": "The two calculate, inside, the angle between the vectors."
}
```

## 3. Vector search: exact or approximate

```check
{
  "tag": "Scenario",
  "q": "A table of FAQ answers has 85 rows with a vector. Which search do you use, and why?",
  "options": [
    "Approximate, because it is always faster",
    "Exact, because a vector index needs 100 rows or more, and 85 rows are measured in a moment",
    "Keyword, because the table is small"
  ],
  "answer": 1,
  "hints": ["You cannot create the index on 85 rows.", null, "The size of the table does not decide between words and meaning."],
  "why": "Less than 100 rows of vector data: no vector index. Exact search is the only option, and a good one."
}
```

```check
{
  "tag": "Scenario",
  "q": "Fill in the two words: an approximate search is ____ work for each question and ____ precise than an exact search.",
  "options": [
    "more … more",
    "less … less",
    "less … more"
  ],
  "answer": 1,
  "hints": ["That describes the exact search.", null, "You do not get the two. That is the exchange."],
  "why": "It does not measure each row: less work, and a lower degree of exactness."
}
```

```check
{
  "tag": "Syntax",
  "q": "Which query is an EXACT search for the 10 nearest products?",
  "options": [
    "SELECT TOP (10) ProductId, Name, VECTOR_DISTANCE('cosine', @query, DescriptionVector) AS distance FROM dbo.Products ORDER BY distance;",
    "SELECT t.ProductId, s.distance FROM VECTOR_SEARCH(TABLE = dbo.Products AS t, COLUMN = DescriptionVector, SIMILAR_TO = @query, METRIC = 'cosine', TOP_N = 10) AS s ORDER BY s.distance;",
    "SELECT TOP (10) ProductId FROM dbo.Products WHERE CONTAINS(Description, N'shoes');"
  ],
  "answer": 0,
  "hints": [null, "VECTOR_SEARCH uses the vector index: approximate.", "CONTAINS is a keyword search."],
  "why": "VECTOR_DISTANCE in the SELECT list, TOP (10), ORDER BY distance: each row is measured."
}
```

```check
{
  "tag": "Syntax",
  "q": "In ORDER BY distance, why is the order ascending?",
  "options": [
    "The lowest distance is the most similar",
    "The highest distance is the most similar",
    "The order has no effect"
  ],
  "answer": 0,
  "hints": [null, "A high distance means a large angle: a different meaning.", "With TOP, the order decides which rows you get."],
  "why": "Distance is the inverse of similarity."
}
```

## 4. The vector index

```check
{
  "tag": "Recall",
  "q": "In a layered vector index, why is the top layer small?",
  "options": [
    "To save disk space",
    "So that the search finds the correct area with few calculations, and then goes down to the dense bottom layer",
    "Because the top layer has the most important documents"
  ],
  "answer": 1,
  "hints": ["The aim is fewer calculations, not less space.", null, "The vectors at the top are not more important. They are an entry."],
  "why": "The top layer is a window to the lower layers."
}
```

```check
{
  "tag": "Syntax",
  "q": "Which statement is correct for Azure SQL Database?",
  "options": [
    "CREATE VECTOR INDEX ix ON dbo.Products (DescriptionVector) WITH (METRIC = 'cosine', TYPE = 'DiskANN');",
    "CREATE VECTOR INDEX ix ON dbo.Products (Description) WITH (METRIC = 'cosine', TYPE = 'HNSW');",
    "CREATE INDEX ix ON dbo.Products (DescriptionVector) WITH (TYPE = 'VECTOR');"
  ],
  "answer": 0,
  "hints": [null, "Two errors: the column is the text column, and the type is HNSW.", "The statement is CREATE VECTOR INDEX."],
  "why": "The vector column, a metric, and the type DiskANN."
}
```

```check
{
  "tag": "Syntax",
  "q": "Select the TWO values that must be the same in CREATE VECTOR INDEX and in VECTOR_SEARCH.",
  "options": [
    "The vector column",
    "The metric",
    "The value of K",
    "The name of the question variable"
  ],
  "answer": [0, 1],
  "hints": [null, null, "K is only in the search.", "The variable is only in the search."],
  "why": "The search must use the column that has the index, and the metric of that index."
}
```

```check
{
  "tag": "Scenario",
  "q": "A report says: 'The approximate search returned 10 rows. One of them is not in the true top 10.' Is this an error?",
  "options": [
    "Yes. Rebuild the index",
    "No. An approximate search trades accuracy for speed, and its result is not guaranteed to be the absolute nearest neighbors",
    "Yes. The metric is wrong"
  ],
  "answer": 1,
  "hints": ["A new index is approximate too.", null, "A wrong metric changes most of the rows, not one."],
  "why": "Very close to exact, not guaranteed. If the result must be exact, use an exact search."
}
```

## 5. Keyword and hybrid

```check
{
  "tag": "Scenario",
  "q": "Which input is the best case for a keyword search?",
  "options": [
    "'something comfortable for long walks'",
    "'invoice INV-2024-0093'",
    "'a present for a person who likes to cook'"
  ],
  "answer": 1,
  "hints": ["A free description: meaning. Vector search.", null, "A free description: meaning. Vector search."],
  "why": "An exact number or code is a word to match, not a meaning to compare."
}
```

```check
{
  "tag": "Recall",
  "q": "Select the TWO sentences that are correct.",
  "options": [
    "Two texts with the same keywords can have a different meaning",
    "Two texts with the same meaning can have no shared keyword",
    "A keyword search understands synonyms by meaning",
    "A vector search needs a shared keyword"
  ],
  "answer": [0, 1],
  "hints": [null, null, "A keyword search matches words. It does not know the meaning.", "A vector search compares embeddings. Words are not necessary."],
  "why": "Words and meaning are independent. That is the reason for two types of search."
}
```

```check
{
  "tag": "Scenario",
  "q": "The word 'capital' is in a question. Why is a hybrid search better than a keyword search alone?",
  "options": [
    "The vector part uses the meaning of the full question, so the text with the correct meaning of 'capital' is ranked first",
    "A hybrid search ignores the word 'capital'",
    "A hybrid search is always an exact search"
  ],
  "answer": 0,
  "hints": [null, "It uses the word, in its keyword part.", "Exact or approximate is a property of the vector part. It is another subject."],
  "why": "The keyword part finds the texts with the word. The vector part says which of them has the correct meaning."
}
```

```check
{
  "tag": "Scenario",
  "q": "You design the retrieve step of a chat bot for a shop. Customers write free questions, and also product codes. The table has 4 million chunks. What do you build?",
  "options": [
    "An exact vector search only",
    "A hybrid search: an approximate vector search on a vector index, and a keyword search on a full-text index, combined",
    "A keyword search only"
  ],
  "answer": 1,
  "hints": ["4 million rows for each question is slow, and codes are found badly.", null, "Free questions need a search on meaning."],
  "why": "Meaning + codes = hybrid. 4 million rows = a vector index for the vector part."
}
```

## 6. Say it with no notes

Close the lesson and say these aloud. Then open it and compare.

| Say … | The answer |
|---|---|
| Why retrieval is the most important part | The model writes only from the top K chunks |
| The two things to find similar vectors | A high-dimensional space, and a formula (cosine, dot product) |
| The relation of distance and similarity | Inverse: low distance = high similarity |
| The other name of vector search | Semantic search |
| The two types of vector search | Exact and approximate |
| Exact: index, method, work, exactness, size | None, row by row, more, more, small |
| Approximate: index, method, work, exactness, size | Vector index, on the index, less, less, large |
| The minimum for a vector index | 100 rows of vector data |
| The exact search function and its arguments | `VECTOR_DISTANCE('cosine', @query, column)` |
| The index statement | `CREATE VECTOR INDEX … ON table (column) WITH (METRIC = 'cosine', TYPE = 'DiskANN')` |
| The approximate search function and its arguments | `VECTOR_SEARCH`: `TABLE`, `COLUMN`, `SIMILAR_TO`, `METRIC`, `TOP_N` |
| HNSW and DiskANN | HNSW: the layered picture. DiskANN: what Azure SQL uses |
| What a keyword search matches | Terms, tokens, phrases. Exact words, not meaning |
| The keyword functions | `CONTAINS`, `FREETEXT`, `CONTAINSTABLE` |
| What hybrid search is | Vector + keyword, results combined |

> [!TIP]
> A question that you missed here is a weak spot. Read that one
> lesson again, then do its check questions again with the button
> "Try again".

## Key takeaways

- Retrieval first: search, rank, top K.
- Vector search = meaning. Exact for small, approximate for large.
- Keyword search = exact words.
- Hybrid search = the two, and the usual choice for RAG.
