---
title: How a database talks to a model
lede: The AI part of the exam is three steps in a row. Make an embedding, search by meaning, give the rows to a language model. See them as one flow first.
quiz:
  - q: What is an embedding?
    options:
      - A compressed copy of the text
      - A list of numbers that represents the meaning of a text, made by a model
      - An index on a text column
    answer: 1
    why: The model turns a text into a vector, for example 1,536 numbers. Texts with a similar meaning get vectors that are near each other.
  - q: The question is "something to keep my coffee hot". The best product is named "Insulated travel mug". Which search finds it?
    options:
      - LIKE '%coffee hot%'
      - Vector search
      - A search on the primary key
    answer: 1
    why: No word of the question is in the product name. Vector search compares meaning, not words.
  - q: In RAG, where does the language model get the facts for its answer?
    options:
      - From its training data only
      - From the rows that the database found and put into the prompt
      - It connects to the database and runs its own query
    answer: 1
    why: The database retrieves the rows. The prompt carries them. The model only writes the answer from what it was given.
  - q: Which stored procedure sends an HTTPS request from T-SQL to a model endpoint?
    options:
      - sp_executesql
      - sp_invoke_external_rest_endpoint
      - sp_send_dbmail
    answer: 1
    why: It calls a REST endpoint and returns the response as JSON in an output parameter.
  - q: "The question and the stored rows are embedded with two different models. What happens?"
    options:
      - Nothing. All embedding models give the same vectors
      - The distances have no meaning, so the search results are wrong
      - The database converts between the models
    answer: 1
    why: Each model has its own vector space, and often a different number of dimensions. Use the same model for the stored rows and for the question.
---

# How a Database Talks to a Model

The [last lesson](01-the-exam-map.md) showed that the AI group of the exam has
three skill areas. They are three steps of one job. This lesson shows the whole
job one time, with little detail. The later sections fill in each step.

> [!NOTE]
> This is an overview. The exact options of each statement are in the sections
> *Models and embeddings*, *Intelligent search* and *RAG*.

## The need

A shop has a `Products` table. A customer types:

> something to keep my coffee hot on the train

The best product is named **"Insulated travel mug"**. Its description says
*"double wall, holds the temperature for six hours"*.

```sql
SELECT ProductId, Name
FROM dbo.Products
WHERE Description LIKE '%coffee hot%';
-- 0 rows
```

No word of the question is in the row. `LIKE` compares characters. Full-text
search compares words. The customer and the row agree in **meaning** only.

Two things are missing:

1. A way to compare meaning. This is **vector search**.
2. A way to answer in a sentence, not with a list of rows. This is a
   **language model**, and the pattern is **RAG**.

## Step 1: an embedding is the meaning as numbers

An **embedding model** takes a text and returns a list of numbers: a
**vector**. A usual size is 1,536 numbers.

The numbers have one useful property: texts with a similar meaning get vectors
that are near each other. "Keeps coffee hot" and "holds the temperature" are
near. "Keeps coffee hot" and "USB cable" are far.

![An embedding model turns three texts into vectors. The two texts with a similar meaning are near each other. The third is far.](ai-1-meaning-as-numbers.svg)

The database must know where the model is. You register it one time as an
**external model**:

```sql
CREATE EXTERNAL MODEL ShopEmbeddings
WITH (
    LOCATION   = 'https://my-openai.openai.azure.com/openai/deployments/text-embedding-3-small/embeddings?api-version=2024-02-01',
    API_FORMAT = 'Azure OpenAI',
    MODEL_TYPE = EMBEDDINGS,
    MODEL      = 'text-embedding-3-small',
    CREDENTIAL = [https://my-openai.openai.azure.com]
);
```

Then you store one vector for each row, in a column of the type `VECTOR`:

```sql
ALTER TABLE dbo.Products ADD Embedding VECTOR(1536);

UPDATE dbo.Products
SET Embedding = AI_GENERATE_EMBEDDINGS(
        CONCAT(Name, N': ', Description) USE MODEL ShopEmbeddings);
```

This is done **before** any customer asks. It is the slow and costly part: one
call to the model for each row.

> [!IMPORTANT]
> The stored vector is a copy of the text at one moment. If the description
> changes, the vector is out of date until you make it again. How to keep them
> the same (triggers, Change Tracking, CDC, CES, Azure Functions) is a skill of
> its own in the exam.

## Step 2: search by distance

To search, make a vector from the **question** with the same model. Then find
the rows whose vectors are nearest to it.

```sql
DECLARE @question nvarchar(400) = N'something to keep my coffee hot on the train';
DECLARE @q VECTOR(1536) = AI_GENERATE_EMBEDDINGS(@question USE MODEL ShopEmbeddings);

SELECT TOP (3) ProductId, Name,
       VECTOR_DISTANCE('cosine', Embedding, @q) AS Distance
FROM dbo.Products
ORDER BY Distance;
```

```text
ProductId  Name                   Distance
---------  ---------------------  --------
       17  Insulated travel mug     0.31
       42  Vacuum flask 1 L         0.36
        8  Cup warmer, USB          0.44
```

A smaller distance means a nearer meaning. The mug is first, and the words did
not have to match.

This query compares the question with **every** row. That is an exact search
(**ENN**, exact nearest neighbours). On a large table you add a vector index
and use `VECTOR_SEARCH`, which looks at only a part of the rows and is much
faster (**ANN**, approximate nearest neighbours). The exam asks when to use
which one.

## Step 3: give the rows to a language model

The customer does not want three rows. The customer wants an answer. A
**language model** can write one, but it does not know your products.

So you give it the rows. This is **retrieval-augmented generation (RAG)**:

- **Retrieval:** the database finds the rows (step 2).
- **Augmented:** you add the rows to the prompt.
- **Generation:** the model writes an answer from what is in the prompt.

Language models read and write JSON, so the rows go in as JSON:

```sql
DECLARE @rows nvarchar(max) = (
    SELECT TOP (3) Name, Description, Price
    FROM dbo.Products
    ORDER BY VECTOR_DISTANCE('cosine', Embedding, @q)
    FOR JSON PATH
);

DECLARE @payload nvarchar(max) = JSON_OBJECT(
    'messages': JSON_ARRAY(
        JSON_OBJECT('role': 'system',
                    'content': 'Answer only from the products in the message of the user.'),
        JSON_OBJECT('role': 'user',
                    'content': CONCAT(@question, N' Products: ', @rows))
    )
);
```

The call to the model is an HTTPS request, sent from T-SQL:

```sql
DECLARE @response nvarchar(max);

EXEC sp_invoke_external_rest_endpoint
     @url        = N'https://my-openai.openai.azure.com/openai/deployments/gpt-4o-mini/chat/completions?api-version=2024-06-01',
     @method     = 'POST',
     @credential = [https://my-openai.openai.azure.com],
     @payload    = @payload,
     @response   = @response OUTPUT;

SELECT JSON_VALUE(@response, '$.result.choices[0].message.content') AS Answer;
```

```text
Answer
------------------------------------------------------------------
The Insulated travel mug is a good fit. It has a double wall and
holds the temperature for six hours, and it costs $24.
```

The response is JSON. The body of the model is under `$.result`. The HTTP
status and headers are under `$.response`.

## The whole flow

Press play. Count how many times the database calls out.

```flow
{
  "title": "One question, from the app to the answer",
  "counter": { "label": "Calls from the database to a model", "expected": 2 },
  "actors": [
    { "id": "app", "label": "Shop app", "icon": "phone" },
    { "id": "db", "label": "SQL database", "icon": "database" },
    { "id": "emb", "label": "Embedding model", "icon": "cloud" },
    { "id": "llm", "label": "Language model", "icon": "cloud" }
  ],
  "steps": [
    { "title": "Before any question: each product has a stored vector.", "text": "They were made with the embedding model, one call for each row.", "focus": "db", "count": 0,
      "status": { "db": { "text": "Products + vectors", "tone": "info" } } },
    { "title": "The customer asks a question.", "text": "The app sends the text to a stored procedure. It does not talk to a model itself.", "from": "app", "to": "db", "label": "EXEC dbo.AskShop",
      "status": { "app": { "text": "Waiting", "tone": "info" } } },
    { "title": "The database sends the question to the embedding model.", "text": "AI_GENERATE_EMBEDDINGS, with the same model that made the stored vectors.", "from": "db", "to": "emb", "label": "the question", "count": 1 },
    { "title": "The model returns a vector.", "text": "1,536 numbers that represent the meaning of the question.", "from": "emb", "to": "db", "label": "VECTOR(1536)",
      "status": { "db": { "text": "Has the question vector", "tone": "info" } } },
    { "title": "The database finds the nearest rows.", "text": "VECTOR_DISTANCE and ORDER BY. No model is called: this is a query.", "focus": "db",
      "status": { "db": { "text": "Top 3 products", "tone": "ok" } } },
    { "title": "The database builds the prompt.", "text": "The three rows go in as JSON, with the question and an instruction.", "focus": "db",
      "status": { "db": { "text": "Prompt ready", "tone": "ok" } } },
    { "title": "The database calls the language model.", "text": "sp_invoke_external_rest_endpoint sends the prompt as an HTTPS POST.", "from": "db", "to": "llm", "label": "POST chat/completions", "count": 2 },
    { "title": "The model returns its answer as JSON.", "from": "llm", "to": "db", "label": "JSON response",
      "status": { "db": { "text": "Has the response", "tone": "info" } } },
    { "title": "The database extracts the text and returns it.", "text": "JSON_VALUE takes the content of the message. The customer reads a sentence about the travel mug.", "from": "db", "to": "app", "label": "the answer",
      "status": { "app": { "text": "Answer shown", "tone": "ok" } } }
  ]
}
```

Two calls go out: one to make a vector from the question, and one to write the
answer. All other steps are T-SQL that runs in the database.

## Who is permitted to call the model

The model endpoint costs money for each call, and the prompt can contain
customer data. Each `CREDENTIAL` in this lesson is a **database scoped
credential**. The safe form has no key in it: the database proves who it is
with its **managed identity**.

```sql
CREATE DATABASE SCOPED CREDENTIAL [https://my-openai.openai.azure.com]
WITH IDENTITY = 'Managed Identity',
     SECRET   = '{"resourceid":"https://cognitiveservices.azure.com"}';
```

"Secure model endpoints, including Managed Identity" is a line in the security
skill area. So this small statement is examined in group 2, not in group 3.

## Where each step is examined

| Step | Statements | Skill area |
|---|---|---|
| Register the model | `CREATE EXTERNAL MODEL` | Models and embeddings |
| Make and store vectors | `AI_GENERATE_EMBEDDINGS`, `VECTOR` type, chunks | Models and embeddings |
| Keep vectors up to date | Triggers, Change Tracking, CDC, CES, Azure Functions | Models and embeddings · Azure integration |
| Search by meaning | `VECTOR_DISTANCE`, `VECTOR_SEARCH`, vector indexes | Intelligent search |
| Search by words, or by words and meaning | Full-text search, hybrid search, RRF | Intelligent search |
| Rows to JSON | `FOR JSON`, `JSON_OBJECT`, `JSON_ARRAY` | RAG · Advanced T-SQL |
| Call the model | `sp_invoke_external_rest_endpoint` | RAG |
| Read the answer | `JSON_VALUE`, `OPENJSON` | RAG · Advanced T-SQL |
| Protect the endpoint | Database scoped credential, managed identity | Security and compliance |

> [!WARNING]
> These features are not the same on every platform and version. Some are
> generally available on one platform and in Preview on a different one. When
> a statement fails, look in the documentation for your platform before you
> look for an error in your code.

## Key takeaways

- An **embedding** is a vector that represents the meaning of a text. A model
  makes it. The database stores it in a `VECTOR` column.
- **Vector search** finds rows by distance between vectors. It finds a match
  when no word is the same.
- Use the **same embedding model** for the stored rows and for the question.
- A stored vector is a copy. When the text changes, make the vector again.
- **RAG** is: retrieve rows, put them into the prompt as JSON, let the model
  write the answer.
- `sp_invoke_external_rest_endpoint` sends the request. The body of the
  response is under `$.result`.
- Use a **managed identity** for the credential, so that no key is stored in
  the database.
