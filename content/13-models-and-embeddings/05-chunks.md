---
title: "Chunks: divide long text"
lede: An embedding model has a maximum input, and one vector for a very long text holds its meaning badly. So you divide the text in to chunks first. The exam asks for the function, its parameters and the columns of its result.
quiz:
  - q: "Which function divides a text in to chunks?"
    options:
      - "AI_GENERATE_CHUNKS"
      - "AI_GENERATE_EMBEDDINGS"
      - "STRING_SPLIT"
    answer: 0
    why: "AI_GENERATE_CHUNKS. It is a table-valued function: one row for each chunk."
  - q: "What is the unit of the parameter overlap?"
    options:
      - "Characters"
      - "Tokens"
      - "A percentage of the chunk size"
    answer: 2
    why: "A percentage, from 0 to 50. The default is 0."
  - q: "How do you apply AI_GENERATE_CHUNKS to each row of a table?"
    options:
      - "INNER JOIN"
      - "CROSS APPLY"
      - "UNION ALL"
    answer: 1
    why: "CROSS APPLY runs a table-valued function for each row of the table on the left."
  - q: "Does AI_GENERATE_CHUNKS need an external model?"
    options:
      - "Yes"
      - "No. It runs in the database engine"
    answer: 1
    why: "It only cuts text. No model, no credential, no call outside."
  - q: "Which column tells the position of a chunk in its source text (1, 2, 3...)?"
    options:
      - "chunk_order"
      - "chunk_length"
      - "chunk_set_id"
    answer: 0
    why: "chunk_order is the sequence. chunk_offset is the character where the chunk starts."
  - q: "Which parameter adds a column that groups all the chunks of one source text?"
    options:
      - "enable_chunk_set_id = 1"
      - "chunk_type = FIXED"
      - "overlap = 50"
    answer: 0
    why: "It adds the column chunk_set_id. The default is 0 (no column)."
---

# Chunks: Divide Long Text

## 1. Why chunks, and why an overlap

> **Chunk**: one part of a long text. Each chunk gets its own
> embedding.

```check
{
  "tag": "Predict",
  "q": "A sign says 'WE ARE FED UP WITH OUR COUNTRY'. It is too wide for a gate, so it is cut in two: 'WE ARE FED' and 'UP WITH OUR COUNTRY'. What happened to the meaning?",
  "options": [
    "It is the same",
    "Each part now says a different thing, and the two are nearly the opposite of the original",
    "The first part has all the meaning"
  ],
  "answer": 1,
  "hints": ["Read each part alone.", null, "'We are fed' is about food."],
  "why": "A cut at a fixed position can divide a sentence. An overlap repeats the end of one chunk at the start of the next, so the sentence is complete in one of them."
}
```

![A text of 2,000 characters with chunk_size 500. With overlap 0 there are 4 chunks and a sentence on a border is cut. With overlap 25, 125 characters are in two chunks, and there are 5 chunks that start at characters 1, 376, 751, 1126 and 1501. chunk_size is a number of characters. overlap is a percentage from 0 to 50, default 0.](model-8-chunks-overlap.svg)

Recommended start values: a chunk of approximately **512 tokens**
(about 2,000 characters), with an overlap of approximately **25%**.

```check
{
  "tag": "Exam style",
  "q": "chunk_size = 500 and overlap = 25. At which character does the SECOND chunk start?",
  "options": [
    "501",
    "476",
    "376"
  ],
  "answer": 2,
  "hints": ["That is with no overlap.", "That is 25 characters of overlap. The value is a percentage.", null],
  "why": "25% of 500 = 125 characters are repeated. 500 − 125 = 375, so the second chunk starts at character 376."
}
```

## 2. The function

```sql
SELECT *
FROM AI_GENERATE_CHUNKS(
       source     = @review,
       chunk_type = FIXED,
       chunk_size = 500,
       overlap    = 25,              -- optional, default 0
       enable_chunk_set_id = 1);     -- optional, default 0
```

| Parameter | Meaning |
|---|---|
| `source` | The text: a variable or a column |
| `chunk_type` | **`FIXED`**: each chunk has the same size |
| `chunk_size` | The size of a chunk, in **characters** |
| `overlap` | Optional. A **percentage**, 0 to 50 |
| `enable_chunk_set_id` | Optional. `1` adds the column `chunk_set_id` |

The function gives a **table**: one row for each chunk.

| Column | Content |
|---|---|
| `chunk` | The text of the chunk |
| `chunk_order` | 1, 2, 3 … in the source text |
| `chunk_offset` | The character where the chunk starts. The first character is **1** |
| `chunk_length` | The number of characters in the chunk |
| `chunk_set_id` | The same number for all chunks of one source text. Only with `enable_chunk_set_id = 1` |

`AI_GENERATE_CHUNKS` is new in SQL Server 2025 and it is in Azure
SQL Database. It runs **in the database engine**. It does **not**
use the external model.

```check
{
  "tag": "Exam style",
  "q": "A text has 5,156 characters. You run AI_GENERATE_CHUNKS with chunk_type = FIXED, chunk_size = 500 and no overlap. How many rows come back, and how long is the last chunk?",
  "options": [
    "10 rows. The last chunk has 500 characters",
    "11 rows. The last chunk has 156 characters",
    "1 row with 5,156 characters"
  ],
  "answer": 1,
  "hints": ["10 × 500 = 5,000. Where are the other 156 characters?", null, "The text is longer than the chunk size."],
  "why": "10 full chunks, and one last chunk with the remainder. The last chunk is usually shorter."
}
```

```check
{
  "tag": "Exam style",
  "q": "A developer cannot run AI_GENERATE_EMBEDDINGS because the external model is not made yet. Can the developer run AI_GENERATE_CHUNKS now?",
  "options": [
    "No. It uses the same external model",
    "Yes. It runs in the database engine and needs no model",
    "Only in the master database"
  ],
  "answer": 1,
  "hints": ["To cut a text at each 500 characters, no AI is necessary.", null, "It works in a user database."],
  "why": "CHUNKS = local, no model. EMBEDDINGS = a call to the external model."
}
```

## 3. All the rows of a table

A table-valued function for each row of a table: that is **`CROSS
APPLY`**, not a join.

```sql
SELECT r.id, c.chunk_order, c.chunk_offset, c.chunk_length, c.chunk
FROM dbo.Reviews AS r
CROSS APPLY AI_GENERATE_CHUNKS(
       source     = r.review,
       chunk_type = FIXED,
       chunk_size = 500,
       overlap    = 25) AS c;
```

A short review gives **one** row (`chunk_order` = 1, and
`chunk_length` = the length of the review). A long review gives
many rows.

```check
{
  "tag": "Exam style",
  "q": "Complete the query so that each review of the table is divided in to chunks: SELECT r.id, c.chunk FROM dbo.Reviews AS r ____ AI_GENERATE_CHUNKS(source = r.review, chunk_type = FIXED, chunk_size = 500) AS c;",
  "options": [
    "INNER JOIN",
    "CROSS APPLY",
    "CROSS JOIN"
  ],
  "answer": 1,
  "hints": ["A join has an ON condition and cannot give a column of the left table to a function.", null, "A cross join also cannot use r.review as an argument."],
  "why": "CROSS APPLY runs the function one time for each row, with the column of that row as the argument."
}
```

```check
{
  "tag": "Exam style",
  "q": "The source query has no key column. You must know which chunks come from the same source text. What do you add?",
  "options": [
    "enable_chunk_set_id = 1",
    "overlap = 50",
    "ORDER BY chunk_order"
  ],
  "answer": 0,
  "hints": [null, "That only repeats more text.", "chunk_order starts again at 1 for each text, so it cannot group."],
  "why": "It adds chunk_set_id: one number for each source text. It is not the key of your table. It is a number that the function gives."
}
```

## 4. Then the embeddings

![Inside the SQL database: step 1, the table Reviews goes through AI_GENERATE_CHUNKS with CROSS APPLY, in the database engine and with no model. Step 2, each chunk goes to the embedding model with AI_GENERATE_EMBEDDINGS. Step 3, a new table stores the id of the review, the chunk and its vector.](model-9-chunk-pipeline.svg)

One review can have many chunks, so the vectors go in a **second
table**: the `id` of the review, the chunk, and the vector of that
chunk.

```check
{
  "tag": "Exam style",
  "q": "A table has 105 short reviews and 1 long review that gives 14 chunks. You embed each chunk. How many embeddings are there, and where do you store them?",
  "options": [
    "106, in a new column of the table Reviews",
    "119, in a second table with the id of the review, the chunk and the vector",
    "14, in the table Reviews"
  ],
  "answer": 1,
  "hints": ["One row of Reviews cannot hold 14 vectors in one vector column.", null, "The short reviews also need an embedding: one chunk each."],
  "why": "105 × 1 + 14 = 119. One review to many chunks is a one-to-many relation, so it needs its own table."
}
```

> [!WARNING]
> **Exam traps**
>
> - **`AI_GENERATE_CHUNKS`** divides. **`AI_GENERATE_EMBEDDINGS`**
>   makes the vector. Chunks first.
> - CHUNKS needs **no external model**.
> - `chunk_type = FIXED`. `chunk_size` is in **characters**.
> - `overlap` is a **percentage**, **0 to 50**, default **0**.
> - Columns: **`chunk`**, **`chunk_order`**, **`chunk_offset`**
>   (starts at 1), **`chunk_length`**, and **`chunk_set_id`** only
>   with **`enable_chunk_set_id = 1`**.
> - For a table: **`CROSS APPLY`**.
> - Recommended: about **512 tokens** with **25%** overlap.
> - `chunk_set_id` is **not** your key column.

Next: [Generate embeddings for a table](/learn/models-and-embeddings/generate-embeddings-for-a-table).

## Key takeaways

- Long text → chunks → one embedding for each chunk.
- An overlap keeps a sentence complete across a border.
- The function is a table: use it in `FROM`, or with `CROSS APPLY`.
- Store chunks and vectors in a table of their own, with the key of
  the source row.
