---
title: "Case study: a shopping chat bot"
lede: An ordering app gets a new feature. A customer writes "I am looking for gym shoes" and the app answers with real products. This lesson uses that one feature to connect all the lessons of the section, in the way a team builds it. The exam gives scenarios of this type.
quiz:
  - q: "The products were embedded with text-embedding-3-small. Which model must embed the question of the customer?"
    options:
      - "The same model, text-embedding-3-small"
      - "The chat model"
      - "A different embedding model is fine"
    answer: 0
    why: "Vectors from different models cannot be compared."
  - q: "The customer wants only products that are in stock. Where does this condition go?"
    options:
      - "In the embedding"
      - "In a WHERE clause on the stock column"
      - "In the chunk size"
    answer: 1
    why: "An exact fact that changes is a filter, not meaning."
  - q: "How many times do you embed the product descriptions?"
    options:
      - "One time for each question"
      - "One time, and again only when a description changes"
      - "Never"
    answer: 1
    why: "The vectors are stored. Only the question is embedded at question time."
  - q: "What do you send to the chat model?"
    options:
      - "All the catalog"
      - "The question and the few products that the search found"
      - "Only the vector of the question"
    answer: 1
    why: "The search selects. The chat model gets a small, relevant context."
  - q: "A manager changes the description of a product. What must happen?"
    options:
      - "Nothing"
      - "Make the embedding of that product again"
      - "Make the external model again"
    answer: 1
    why: "The stored vector describes the old text. It is stale until you make it again."
  - q: "Which step needs no external model?"
    options:
      - "The division of long text in to chunks"
      - "The embedding of the question"
      - "The answer of the chat bot"
    answer: 0
    why: "AI_GENERATE_CHUNKS runs in the database engine."
---

# Case Study: a Shopping Chat Bot

## 1. The feature, and why normal SQL is not sufficient

The customer writes: **"I am looking for gym shoes"**.

```check
{
  "tag": "Predict",
  "q": "The catalog has a product 'AeroFlex Trainer' with the description 'Light sneaker with grip for indoor training and weights'. The app runs: WHERE Description LIKE '%gym shoes%'. Does it find this product?",
  "options": [
    "Yes. It is a gym shoe",
    "No. The words 'gym' and 'shoes' are not in the text",
    "Yes, because LIKE understands synonyms"
  ],
  "answer": 1,
  "hints": ["LIKE compares characters, not meaning.", null, "LIKE knows nothing about words."],
  "why": "The customer and the catalog use different words for the same thing. Only a search by meaning connects them. That is the reason for embeddings."
}
```

The work has two phases. **Phase A** runs before any question:
prepare the catalog. **Phase B** runs for each question.

## 2. Phase A: prepare the catalog

Each decision here is one lesson of this section.

| Decision | For this app | Lesson |
|---|---|---|
| Which model? | An **embedding** model for the search, a **chat** model for the answer | External models |
| How does the database sign in? | **Managed identity** of the server + role **Cognitive Services OpenAI User** | Access to a model |
| Which T-SQL objects? | Master key → credential → **external model** | Create an external model |
| Which columns? | `Name`, `Category`, `Description`. **Not** `SKU`, `Price`, `Stock` | Which columns to embed |
| Chunks? | A description is short: one chunk. Long text (manuals, all the reviews of a product): **chunks** with overlap | Chunks |
| How to run it? | In **batches**, with a pause | Generate embeddings for a table |

![Inside the SQL database: the source table goes through AI_GENERATE_CHUNKS, each chunk goes to the embedding model, and a second table stores the key of the source row, the chunk and its vector.](model-9-chunk-pipeline.svg)

The result is a second table:

```sql
CREATE TABLE dbo.ProductChunks (
    ChunkID   int IDENTITY PRIMARY KEY,
    ProductID int NOT NULL REFERENCES dbo.Products (ProductID),
    chunk     nvarchar(max) NOT NULL,
    embedding vector(1536)  NOT NULL
);
```

```check
{
  "tag": "Exam style",
  "q": "The table Products has ProductID, SKU, Name, Category, Description, Price, Stock and Size. Customers ask in free sentences, and the answer must show only products that are in stock in their size. How do you use the columns?",
  "options": [
    "Embed all eight columns",
    "Embed Name, Category and Description. Filter on Stock and Size in WHERE",
    "Embed Price and Stock. Filter on Description"
  ],
  "answer": 1,
  "hints": ["Stock changes each hour. Then each sale makes a vector stale.", null, "It is the opposite: numbers are filters, text is meaning."],
  "why": "Meaning goes in the vector. Exact facts that change go in normal columns, where a filter is always correct."
}
```

```check
{
  "tag": "Exam style",
  "q": "The team also wants the chat bot to use the customer reviews. One popular shoe has 4,000 reviews, a total of 900,000 characters. How do you prepare them?",
  "options": [
    "Join all the reviews in one string and embed it",
    "Divide the text in to chunks with AI_GENERATE_CHUNKS, and embed each chunk",
    "Embed only the first review"
  ],
  "answer": 1,
  "hints": ["That is much longer than the input limit of the model.", null, "Then 3,999 reviews are not searchable."],
  "why": "A long text must be divided. Small chunks also give a better search: one vector for one subject."
}
```

```check
{
  "tag": "Exam style",
  "q": "The catalog has 300,000 products. The first run that makes the embeddings fails after some minutes with 'too many requests'. What do you change?",
  "options": [
    "Process the rows in batches with a WHILE loop and WAITFOR DELAY",
    "Use a chat model, because it is faster",
    "Remove the WHERE clause"
  ],
  "answer": 0,
  "hints": [null, "A chat model does not give vectors.", "Then the statement sends more rows, not fewer."],
  "why": "The deployment has a tokens-per-minute limit. Batches with a pause stay below it."
}
```

## 3. Phase B: answer one question

![Step 1: the customer writes the question in the ordering app. Step 2: the app calls a stored procedure in the SQL database. Step 3: the procedure sends the question to the embedding model and gets a vector. Step 4: a vector search in ProductChunks with filters on Products keeps the five nearest products. Step 5: the chat model gets the question and the five products and writes the answer. Step 6: the answer goes back to the customer.](model-11-chatbot-flow.svg)

Steps 3 and 4 in T-SQL (the vector functions are the subject of the
next section):

```sql
DECLARE @q  nvarchar(max) = N'I am looking for gym shoes';
DECLARE @qv vector(1536)  = AI_GENERATE_EMBEDDINGS(@q USE MODEL EmbeddingModel);

SELECT TOP (5) p.ProductID, p.Name, p.Price
FROM dbo.ProductChunks AS c
JOIN dbo.Products      AS p ON p.ProductID = c.ProductID
WHERE p.Stock > 0                                   -- an exact filter
ORDER BY VECTOR_DISTANCE('cosine', c.embedding, @qv);  -- nearest meaning first
```

Step 5 sends the question and those five rows to the chat model.
This pattern has a name: **retrieval-augmented generation (RAG)**.
Retrieve the rows, then generate the answer from them.

```check
{
  "tag": "Exam style",
  "q": "A new developer changes the procedure so that the question is embedded with text-embedding-3-large. The product vectors were made with text-embedding-3-small. What happens to the search?",
  "options": [
    "It is better, because the model is larger",
    "It gives wrong results or an error. Vectors from different models cannot be compared",
    "Nothing changes"
  ],
  "answer": 1,
  "hints": ["Larger is only better if ALL the vectors come from it.", null, "The two models give vectors of a different size and a different 'space'."],
  "why": "The question and the data must use the same embedding model. To change the model, you must make all the stored embeddings again."
}
```

```check
{
  "tag": "Exam style",
  "q": "A colleague proposes: 'Skip the vector search. Send the 300,000 products to the chat model with the question, and let it select.' Why is this wrong? Select TWO.",
  "options": [
    "The catalog does not fit in the context window",
    "You pay for each input token, on each question",
    "A chat model cannot read text",
    "The products table has no primary key"
  ],
  "answer": [0, 1],
  "hints": [null, null, "Text is what it reads.", "It has one, and that is not related."],
  "why": "The search is the cheap, fast selection inside the database. The chat model gets only the few rows that it needs."
}
```

```check
{
  "tag": "Exam style",
  "q": "The chat bot told a customer that a shoe costs 89 dollars. The price in the database is 119. The prompt had only the question, with no product rows. What is the cause?",
  "options": [
    "The chat model invented a price, because it did not get the real data",
    "The embedding was stale",
    "The vector column was too small"
  ],
  "answer": 0,
  "hints": [null, "The price is not in the embedding.", "A size problem gives an error, not a wrong price."],
  "why": "A model does not know your catalog. Send the rows from the database in the prompt, and tell the model to answer only from them."
}
```

## 4. After the launch: keep the vectors correct

A vector describes the text **at the time it was made**.

| Event | What to do |
|---|---|
| New product | Make its chunks and embeddings |
| Description changed | Make the embeddings of that product **again** |
| Price or stock changed | **Nothing**. They are not in the vector |
| Product removed | Delete its chunks |
| New embedding model | Make **all** the embeddings again |

```check
{
  "tag": "Exam style",
  "q": "The price of 20,000 products changes each night. The embedding has Name, Category and Description. How many embeddings must you make again each night because of the prices?",
  "options": [
    "20,000",
    "0",
    "All the catalog"
  ],
  "answer": 1,
  "hints": ["Is the price in the text that was embedded?", null, "Nothing in the embedded text changed."],
  "why": "This is the practical reason to keep values that change out of the embedding: no calls, no cost, and the filter on the price is always correct."
}
```

```check
{
  "tag": "Exam style",
  "q": "The app must call the two models with no key in the app and no key in the database. Which design?",
  "options": [
    "The app calls a stored procedure. The database calls the models with the managed identity of the server",
    "The API key is in the app settings",
    "The API key is in a table of the database"
  ],
  "answer": 0,
  "hints": [null, "That is a key in the app.", "That is a key in the database, readable with a SELECT."],
  "why": "Managed identity + a role on the Foundry resource: no secret anywhere. The app only needs permission to run the procedure."
}
```

> [!WARNING]
> **Exam traps**
>
> - "Customer uses different words than the data" → **embeddings**
>   and a search by meaning, not `LIKE`.
> - **Text** → the vector. **Exact facts that change** (price,
>   stock, size) → **`WHERE`**.
> - Embed the data **one time**. Embed the **question** on each
>   request.
> - Question and data: the **same embedding model**.
> - New model → **all** embeddings again.
> - Text changed → the embedding of that row again.
> - The chat model gets the **question + the rows that the search
>   found**. Not the catalog, and not the question alone.
> - Search + answer from the rows = **RAG**.

Next section: [The vector data type](/learn/intelligent-search/the-vector-data-type).

## Key takeaways

- Two phases: **prepare** (columns → chunks → embeddings → store)
  and **answer** (embed the question → search + filter → generate).
- The database selects. The chat model only writes.
- Design the embedding so that it changes rarely.
- No secret in the app or the database: managed identity.
