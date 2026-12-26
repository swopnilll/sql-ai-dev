---
title: "Create an external model in T-SQL"
lede: The model is deployed, and the server has an identity with a role. Now the database needs three objects before one function can give a vector. The exam shows the statements with one part empty, or asks for the correct order.
quiz:
  - q: "Which object must exist before you can make a database scoped credential?"
    options:
      - "A database master key"
      - "An external model"
      - "A vector index"
    answer: 0
    why: "The master key encrypts the credentials. One for each database."
  - q: "What is the name of the database scoped credential for an external model?"
    options:
      - "A name that you select freely"
      - "The URL of the endpoint, in square brackets"
      - "The name of the managed identity"
    answer: 1
    why: "The name is the URL, and it must be the start of the LOCATION of the model."
  - q: "Which IDENTITY value uses the managed identity of the server?"
    options:
      - "'Managed Identity'"
      - "'HTTPEndpointHeaders'"
      - "'SHARED ACCESS SIGNATURE'"
    answer: 0
    why: "'Managed Identity', with SECRET = the resourceid of Cognitive Services."
  - q: "Which MODEL_TYPE do you write for text-embedding-3-small?"
    options:
      - "EMBEDDINGS"
      - "CHAT"
      - "VECTOR"
    answer: 0
    why: "MODEL_TYPE = EMBEDDINGS."
  - q: "Which function calls the external model and gives the vector?"
    options:
      - "AI_GENERATE_EMBEDDINGS"
      - "VECTOR_DISTANCE"
      - "OPENJSON"
    answer: 0
    why: "AI_GENERATE_EMBEDDINGS(text USE MODEL name)."
  - q: "Which line is correct?"
    options:
      - "SELECT AI_GENERATE_EMBEDDINGS(N'road bike', USE MODEL EmbeddingModel)"
      - "SELECT AI_GENERATE_EMBEDDINGS(N'road bike' USE MODEL EmbeddingModel)"
      - "SELECT AI_GENERATE_EMBEDDINGS(N'road bike', 'EmbeddingModel')"
    answer: 1
    why: "No comma before USE MODEL, and the model name has no quotes."
---

# Create an External Model in T-SQL

## 1. The order

```check
{
  "tag": "Predict",
  "q": "The database must call a URL outside Azure SQL. It needs (a) something that says HOW to sign in to that URL, and (b) something that says WHICH model is at that URL. Which one must you make first?",
  "options": [
    "(b), then (a)",
    "(a), then (b), because (b) refers to (a)",
    "The order is not important"
  ],
  "answer": 1,
  "hints": ["The model definition has an option that names the sign-in object.", null, "An object cannot refer to a thing that does not exist."],
  "why": "(a) is a database scoped credential. (b) is an external model, and it has CREDENTIAL = the name of (a)."
}
```

![Inside the SQL database: step 1 a master key that encrypts, step 2 a database scoped credential, step 3 an external model that uses the credential and has the URL of the deployment in the Foundry resource as its LOCATION, step 4 the function AI_GENERATE_EMBEDDINGS with USE MODEL, and the vector comes back.](model-5-objects-chain.svg)

All these statements run in the **user database**, not in `master`.

## 2. Master key and credential

```sql
CREATE MASTER KEY ENCRYPTION BY PASSWORD = '<strong password>';

CREATE DATABASE SCOPED CREDENTIAL [https://dp800-foundry.openai.azure.com/]
WITH IDENTITY = 'Managed Identity',
     SECRET   = '{"resourceid":"https://cognitiveservices.azure.com"}';
```

| Part | Rule |
|---|---|
| **Master key** | Encrypts the credentials. **One** for each database. If there is one, do not make a second |
| **Credential name** | The **URL of the endpoint**, in square brackets. Get it from the Foundry resource in the Azure portal: **Resource Management › Keys and Endpoint** |
| **IDENTITY** | `'Managed Identity'` = use the identity of the server |
| **SECRET** | With a managed identity it is not a password. It is the **resource** for which the token is: `{"resourceid":"https://cognitiveservices.azure.com"}` |

The other way is an API key. Then the credential has
`IDENTITY = 'HTTPEndpointHeaders'` and
`SECRET = '{"api-key":"<key>"}'`. It works, but there is a key to
store and to change.

```check
{
  "tag": "Exam style",
  "q": "You must make a credential so that the database calls the Foundry endpoint with the managed identity of the server. Which pair is correct?",
  "options": [
    "IDENTITY = 'Managed Identity', SECRET = '{\"resourceid\":\"https://cognitiveservices.azure.com\"}'",
    "IDENTITY = 'HTTPEndpointHeaders', SECRET = '{\"api-key\":\"...\"}'",
    "IDENTITY = 'Managed Identity', SECRET = '<the password of the server admin>'"
  ],
  "answer": 0,
  "hints": [null, "That is the pair for an API key.", "A managed identity has no password that you know."],
  "why": "Managed Identity + resourceid. The words 'no key' in a question point to this pair."
}
```

```check
{
  "tag": "Exam style",
  "q": "CREATE DATABASE SCOPED CREDENTIAL fails with a message that says a master key is necessary. What do you run first?",
  "options": [
    "CREATE MASTER KEY ENCRYPTION BY PASSWORD = '...' in the user database",
    "CREATE MASTER KEY in the master database",
    "CREATE EXTERNAL MODEL"
  ],
  "answer": 0,
  "hints": [null, "The name is 'master key', but it is a key of the database where the credential is.", "The model needs the credential, so it comes later."],
  "why": "The database master key encrypts the secrets of the credentials in that database."
}
```

## 3. The external model

![CREATE EXTERNAL MODEL with five options. LOCATION: the full URL of the deployment. API_FORMAT: Azure OpenAI. MODEL_TYPE: EMBEDDINGS. MODEL: the name of the model. CREDENTIAL: the database scoped credential in square brackets. The name of the credential is the start of the LOCATION URL.](model-6-create-external-model.svg)

```check
{
  "tag": "Exam style",
  "q": "Complete the statement: CREATE EXTERNAL MODEL EmbeddingModel WITH (LOCATION = '...', API_FORMAT = 'Azure OpenAI', MODEL_TYPE = ____, MODEL = 'text-embedding-3-small', CREDENTIAL = [...]);",
  "options": [
    "EMBEDDINGS",
    "'text-embedding'",
    "VECTOR(1536)"
  ],
  "answer": 0,
  "hints": [null, "That looks like a model name. The name goes in MODEL.", "That is a data type for a column."],
  "why": "MODEL_TYPE = EMBEDDINGS. MODEL has the name."
}
```

```check
{
  "tag": "Exam style",
  "q": "The credential is [https://dp800-foundry.openai.azure.com/]. Which LOCATION can use this credential?",
  "options": [
    "'https://dp800-foundry.openai.azure.com/openai/deployments/text-embedding-3-small/embeddings?api-version=2024-02-01'",
    "'https://other-resource.openai.azure.com/openai/deployments/text-embedding-3-small/embeddings?api-version=2024-02-01'",
    "'text-embedding-3-small'"
  ],
  "answer": 0,
  "hints": [null, "Compare the start of this URL with the name of the credential.", "LOCATION is a full URL."],
  "why": "The LOCATION must start with the name of the credential. It then continues to the deployment and the embeddings operation."
}
```

To change or remove the model: `ALTER EXTERNAL MODEL` and
`DROP EXTERNAL MODEL`. To list the models: `sys.external_models`.

## 4. Use the model

```sql
SELECT AI_GENERATE_EMBEDDINGS(N'Road bike with disc brakes' USE MODEL EmbeddingModel);
```

The result is a long list of numbers, usually between -1 and 1.
That list is the embedding.

```check
{
  "tag": "Exam style",
  "q": "Put the statements in the correct order. A: CREATE EXTERNAL MODEL. B: CREATE DATABASE SCOPED CREDENTIAL. C: SELECT AI_GENERATE_EMBEDDINGS(...). D: CREATE MASTER KEY.",
  "options": [
    "D, B, A, C",
    "B, D, A, C",
    "D, A, B, C",
    "A, B, D, C"
  ],
  "answer": 0,
  "hints": [null, "The credential needs the key that encrypts it.", "The model has CREDENTIAL = ..., so the credential comes before it.", "The model is not the first object."],
  "why": "Key → credential → model → function. Each object needs the one before it."
}
```

```check
{
  "tag": "Exam style",
  "q": "Which statement gives the embedding of the text in the variable @q, with the external model EmbeddingModel?",
  "options": [
    "SELECT AI_GENERATE_EMBEDDINGS(@q USE MODEL EmbeddingModel);",
    "SELECT AI_GENERATE_EMBEDDINGS(@q, 'EmbeddingModel');",
    "EXEC EmbeddingModel @q;"
  ],
  "answer": 0,
  "hints": [null, "There is no comma, and the model name is not a string.", "An external model is not a stored procedure."],
  "why": "The form is: text, a space, USE MODEL, the model name."
}
```

> [!WARNING]
> **Exam traps**
>
> - Order: **master key → database scoped credential → external
>   model → `AI_GENERATE_EMBEDDINGS`**.
> - Run in the **user database**, not `master`.
> - **One** master key for each database.
> - Credential **name = the URL** of the endpoint, in `[ ]`. The
>   **LOCATION** of the model must **start** with it.
> - Managed identity: **`IDENTITY = 'Managed Identity'`**,
>   **`SECRET = '{"resourceid":"https://cognitiveservices.azure.com"}'`**.
> - API key: `IDENTITY = 'HTTPEndpointHeaders'`,
>   `SECRET = '{"api-key":"..."}'`.
> - Five options: **LOCATION, API_FORMAT, MODEL_TYPE, MODEL,
>   CREDENTIAL**. `MODEL_TYPE = EMBEDDINGS`.
> - **`AI_GENERATE_EMBEDDINGS(text USE MODEL name)`**: no comma, no
>   quotes on the name.

Next: [Which columns to embed](/learn/models-and-embeddings/which-columns-to-embed).

## Key takeaways

- Three objects in the database: **key**, **credential**, **model**.
- The credential says **how to sign in**. The model says **where**
  and **which model**.
- The URL connects them: credential name = start of LOCATION.
- One function gives the vector: **`AI_GENERATE_EMBEDDINGS`**.
