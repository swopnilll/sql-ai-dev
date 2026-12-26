---
title: "The vector data type"
lede: The model gives a long list of numbers for each text. The database needs a place for it. This lesson is about the vector data type, the number in its parentheses, and its size. The exam asks for the correct column definition for a model.
quiz:
  - q: "An embedding model gives 1,536 numbers for each text. Which column do you add?"
    options:
      - "vector(1536)"
      - "vector"
      - "varchar(1536)"
    answer: 0
    why: "The number of dimensions is necessary, and it must be the number that the model gives."
  - q: "What is the maximum number of dimensions of a vector column with the default base type?"
    options:
      - "1,024"
      - "1,998"
      - "8,000"
    answer: 1
    why: "1,998 for float32. float16 (preview) goes to 3,996."
  - q: "How many bytes does one number of a default vector use?"
    options:
      - "2"
      - "4"
      - "8"
    answer: 1
    why: "The default is float32: single precision, 4 bytes."
  - q: "Which statement adds a vector column to an existing table?"
    options:
      - "ALTER TABLE dbo.Reviews ADD embedding vector(1536);"
      - "ALTER TABLE dbo.Reviews ADD COLUMN embedding vector(1536);"
      - "UPDATE dbo.Reviews ADD embedding vector(1536);"
    answer: 0
    why: "In T-SQL it is ADD, not ADD COLUMN."
  - q: "What must be on before you can make a vector(1536, float16) column?"
    options:
      - "PREVIEW_FEATURES, a database scoped configuration"
      - "Query Store"
      - "Nothing"
    answer: 0
    why: "ALTER DATABASE SCOPED CONFIGURATION SET PREVIEW_FEATURES = ON;"
  - q: "Why is an approximate number type acceptable for an embedding?"
    options:
      - "A search compares which vectors are near. It does not need exact values"
      - "Embeddings are integers"
      - "It is not acceptable"
    answer: 0
    why: "Less storage, and the order of the results stays the same in practice."
---

# The Vector Data Type

## 1. A place for the embedding

> **Vector**: an ordered list of numbers. In a database it holds an
> embedding, so it represents the **meaning** of a text.
> **Dimensions**: how many numbers the list has.

```check
{
  "tag": "Predict",
  "q": "The shopping chat bot of the last lesson has 300,000 product chunks. Each embedding has 1,536 numbers, mostly decimals such as -0.0384. A developer wants to store them in a column nvarchar(max) as text '[0.012, -0.0384, …]'. What is the problem?",
  "options": [
    "No problem. Text can hold all values",
    "Each row takes much more space, and each search must first change the text in to numbers, for 300,000 rows",
    "nvarchar cannot store a minus sign"
  ],
  "answer": 1,
  "hints": ["It can hold them. But what does a search do with them?", null, "It can."],
  "why": "A vector column stores the numbers in a compact binary form that the vector functions and vector indexes use directly."
}
```

## 2. The number in the parentheses

```sql
ALTER TABLE dbo.Reviews
ADD embedding vector(1536);        -- ADD, not ADD COLUMN
```

The number is **necessary**, and it is not your choice. It is the
number of dimensions that **the model** gives.

![Three embedding models and the column that each one needs. text-embedding-3-small: 1,536 numbers, vector(1536), fits. text-embedding-ada-002: 1,536 numbers, vector(1536), fits. text-embedding-3-large: 3,072 numbers, more than the maximum of 1,998 for float32, so an error. Two solutions: ask the model for fewer dimensions, or use float16.](search-1-vector-dimensions.svg)

Usual numbers of dimensions: 256, 384, 512, 768, 1,024, 1,536,
3,072. Find the number in the documentation of the model.

```check
{
  "tag": "Exam style",
  "q": "The external model is text-embedding-3-small. Complete the statement: ALTER TABLE dbo.Products ADD embedding ____;",
  "options": [
    "vector(1536)",
    "vector(1998)",
    "vector(3072)"
  ],
  "answer": 0,
  "hints": [null, "1,998 is the maximum of the type, not the size of this model.", "That is the size of text-embedding-3-large."],
  "why": "The column and the model must have the same number of dimensions. A vector of 1,536 numbers does not go in a column of a different size."
}
```

```check
{
  "tag": "Exam style",
  "q": "The column is vector(1536). A developer changes the external model to one that gives 768 dimensions and runs the embedding job again. What happens?",
  "options": [
    "The values are stored, with zeros at the end",
    "An error. The number of dimensions of the value and of the column are different",
    "The column changes its size automatically"
  ],
  "answer": 1,
  "hints": ["The database does not add numbers to a vector.", null, "A column definition does not change by itself."],
  "why": "A vector column accepts only vectors of its exact size. A new model with a different size needs a new column, and all the embeddings again."
}
```

```check
{
  "tag": "Exam style",
  "q": "The team wants text-embedding-3-large, which gives 3,072 dimensions. The column must be a normal vector column with no preview feature. What do you do?",
  "options": [
    "Make the column vector(3072)",
    "Configure the model to give a smaller number of dimensions, for example 1,024, and make the column vector(1024)",
    "Store the first 1,998 numbers and delete the others"
  ],
  "answer": 1,
  "hints": ["The maximum is 1,998.", null, "A vector that is cut by hand is not a correct embedding."],
  "why": "The text-embedding-3 models can give a shorter vector when you ask for it. The other way is float16, but that is a preview feature."
}
```

## 3. float32 or float16

![float32 is the default: 4 bytes for each number, about 6 KB for a row of 1,536 dimensions, maximum 1,998 dimensions. float16 is a preview feature: 2 bytes for each number, about 3 KB, maximum 3,996 dimensions, written vector(1536, float16), and it needs PREVIEW_FEATURES = ON. The two store an approximation, which is sufficient for a search.](search-2-float32-float16.svg)

```sql
ALTER DATABASE SCOPED CONFIGURATION SET PREVIEW_FEATURES = ON;
GO
ALTER TABLE dbo.Reviews
ADD embedding_small vector(1536, float16);
```

`float` is an **approximate** type. If you store 0.123456789, you
get back a number that is very near, but not exactly that. For an
embedding this is correct: the numbers are used to compare, not to
count money.

```check
{
  "tag": "Exam style",
  "q": "A table will have 10 million rows with a vector(1536) column. The storage cost is too high. The team accepts a preview feature. Which change makes the vector column approximately 50% smaller with the same number of dimensions?",
  "options": [
    "vector(1536, float16), with PREVIEW_FEATURES = ON",
    "varchar(max)",
    "vector(1998)"
  ],
  "answer": 0,
  "hints": [null, "Text is larger, and the vector functions cannot use it directly.", "That is more dimensions, so more space."],
  "why": "float16 uses 2 bytes for each number in place of 4."
}
```

```check
{
  "tag": "Exam style",
  "q": "CREATE TABLE with a column vector(768, float16) fails. The syntax is correct. What is the most probable cause?",
  "options": [
    "768 is not a valid number of dimensions",
    "The database scoped configuration PREVIEW_FEATURES is OFF",
    "A table can have only one vector column"
  ],
  "answer": 1,
  "hints": ["All numbers from 1 to the maximum are valid.", null, "A table can have more than one."],
  "why": "float16 is a preview feature. Turn it on for the database first."
}
```

## 4. In a real application

In the shopping chat bot, the team makes these decisions one time,
before the first row:

| Question | Answer for the app |
|---|---|
| Which model? | `text-embedding-3-small`, so **1,536** dimensions |
| Which column? | `embedding vector(1536)` in `dbo.ProductChunks` |
| How much space? | 300,000 chunks × 6 KB ≈ **1.8 GB** for the vectors only |
| Can the model change later? | Yes, but then a new column and **all** embeddings again |

```check
{
  "tag": "Exam style",
  "q": "You estimate the storage of 1 million rows with a vector(1536) column of the default type. Approximately how much space do the vectors use?",
  "options": [
    "1.5 MB",
    "6 GB",
    "600 GB"
  ],
  "answer": 1,
  "hints": ["That is the size of some hundred rows.", null, "Calculate: 1,536 numbers × 4 bytes for one row."],
  "why": "1,536 × 4 bytes ≈ 6 KB for one row. 6 KB × 1,000,000 ≈ 6 GB."
}
```

> [!WARNING]
> **Exam traps**
>
> - **`vector(n)`**: `n` is necessary, and it is the number of
>   dimensions **of the model**.
> - `text-embedding-3-small` and `ada-002`: **1,536**.
>   `text-embedding-3-large`: **3,072**.
> - Default base type **float32**: **4 bytes** each, maximum
>   **1,998** dimensions.
> - **float16**: **2 bytes** each, maximum **3,996**, a **preview**
>   feature: `ALTER DATABASE SCOPED CONFIGURATION SET
>   PREVIEW_FEATURES = ON`.
> - Syntax: `vector(1536, float16)`.
> - `ALTER TABLE … ADD col vector(1536)`. **No** word `COLUMN`.
> - Value and column must have the **same** number of dimensions.
> - Float = **approximate**. Correct for embeddings.

Next: [Store the embeddings](/learn/intelligent-search/store-the-embeddings).

## Key takeaways

- An embedding goes in a **vector** column.
- The model decides the number of dimensions. The column must have
  the same number.
- float32 is the default. float16 is half the size, in preview.
- Change the model = change the column and make all embeddings
  again.
