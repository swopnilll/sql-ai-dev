---
title: "Call the model and read the answer"
lede: The context is ready. Now the prompt goes to the chat model, and its answer comes back as JSON. One stored procedure makes the call, and one function takes the text out. The exam asks for the procedure, its parameters, and the JSON path.
quiz:
  - q: "Which stored procedure sends a prompt to a chat model from T-SQL?"
    options:
      - "sys.sp_invoke_external_rest_endpoint"
      - "sys.sp_executesql"
      - "AI_GENERATE_EMBEDDINGS"
    answer: 0
    why: "It calls a REST endpoint. AI_GENERATE_EMBEDDINGS only makes embeddings."
  - q: "Which @method do you use to send a prompt?"
    options:
      - "POST"
      - "GET"
      - "DELETE"
    answer: 0
    why: "A request with a body, the payload, is a POST."
  - q: "Which path gives the answer text of the first choice?"
    options:
      - "$.result.choices[0].message.content"
      - "$.response.choices[1].content"
      - "$.result.message"
    answer: 0
    why: "result → choices → item 0 → message → content."
  - q: "What does HTTP code 200 in the response mean?"
    options:
      - "The call was successful"
      - "The model was not found"
      - "Too many requests"
    answer: 0
    why: "200 = OK. It is at $.response.status.http.code."
  - q: "The call fails: the database scoped credential cannot be used to invoke this endpoint. What is the most probable cause?"
    options:
      - "The URL does not start with the name of the credential"
      - "The payload is too long"
      - "The method is POST"
    answer: 0
    why: "The credential name is a URL. The @url must start with it."
  - q: "On SQL Server 2025, what can be necessary before the procedure works?"
    options:
      - "sp_configure 'external rest endpoint enabled', 1"
      - "A full-text catalog"
      - "A vector index"
    answer: 0
    why: "On Azure SQL Database it is on already."
---

# Call the Model and Read the Answer

## 1. The procedure

```check
{
  "tag": "Predict",
  "q": "AI_GENERATE_EMBEDDINGS sends a text to an embedding model and gives a vector. You now want to send a prompt to a CHAT model and get text back. Can you use the same function?",
  "options": [
    "Yes. It works with all models",
    "No. It makes only embeddings. You need a general way to call a REST endpoint",
    "Yes, with MODEL_TYPE = CHAT"
  ],
  "answer": 1,
  "hints": ["Look at its name.", null, "There is no such model type for this function."],
  "why": "A chat completion is a normal HTTPS request. T-SQL has one stored procedure that can call any permitted REST endpoint: sp_invoke_external_rest_endpoint."
}
```

![An animated picture. Step 1: the payload, a JSON text with the messages, goes to sp_invoke_external_rest_endpoint. Step 2: the database scoped credential says how to sign in, and its name must be the start of the URL. Step 3: the procedure sends a POST request to the chat model deployment, at a URL that ends with chat/completions. Step 4: the answer comes back in the output parameter response, as JSON.](rag-4-invoke.svg)

```sql
DECLARE @response nvarchar(max);

EXEC sys.sp_invoke_external_rest_endpoint
     @url        = N'https://dp800-foundry.openai.azure.com/openai/deployments/gpt-mini/chat/completions?api-version=2024-10-21',
     @method     = 'POST',
     @payload    = @payload,
     @credential = [https://dp800-foundry.openai.azure.com/],
     @response   = @response OUTPUT;
```

| Parameter | Content |
|---|---|
| `@url` | The endpoint + `/openai/deployments/` + the **deployment name** + `/chat/completions` + the API version |
| `@method` | **`'POST'`** for a request that sends a prompt |
| `@payload` | The request body, as JSON |
| `@credential` | The **database scoped credential**, in square brackets. The `@url` must **start** with its name |
| `@response` | **`OUTPUT`**: the answer, as JSON |

The payload has the messages. This is the "augment" step:

```sql
DECLARE @payload nvarchar(max) = JSON_OBJECT(
  'messages': JSON_ARRAY(
     JSON_OBJECT('role': 'system',
                 'content': 'You are an assistant of a shop. Answer only from the reviews.'),
     JSON_OBJECT('role': 'user',
                 'content': CONCAT('Reviews: ', @context, ' Question: ', @question))
  ));
```

| Fact | Detail |
|---|---|
| Azure SQL Database | The procedure is available |
| SQL Server 2025 | Turn it on: `EXEC sp_configure 'external rest endpoint enabled', 1; RECONFIGURE;` |
| Embeddings | The procedure can call an embeddings endpoint too, but one text for each call. For a table, `AI_GENERATE_EMBEDDINGS` is the correct tool |

```check
{
  "tag": "Exam style",
  "q": "The credential is [https://dp800-foundry.openai.azure.com/]. A developer copies the other endpoint of the same resource in to @url: https://dp800-foundry.services.ai.azure.com/…. The call fails with a message about the credential. What is the correction?",
  "options": [
    "Use the URL that starts with https://dp800-foundry.openai.azure.com/, or make a credential for the other URL",
    "Change @method to GET",
    "Remove the @credential parameter"
  ],
  "answer": 0,
  "hints": [null, "The method is not the problem. The message names the credential.", "Then the call has no identity, and the model refuses it."],
  "why": "The name of a credential is the URL that it is for. The procedure uses a credential only for a URL that starts with that name."
}
```

```check
{
  "tag": "Exam style",
  "q": "Complete the call: EXEC sys.sp_invoke_external_rest_endpoint @url = @u, @method = 'POST', @payload = @p, @credential = [https://…/], @response = @r ____;",
  "options": [
    "OUTPUT",
    "INPUT",
    "RETURN"
  ],
  "answer": 0,
  "hints": [null, "Parameters are input by default. This one must bring a value back.", "RETURN is a statement, not a parameter keyword."],
  "why": "With no OUTPUT keyword, the variable stays empty after the call."
}
```

## 2. The response

```json
{
  "response": { "status": { "http": { "code": 200, "description": "" } }, "headers": { … } },
  "result":   { "choices": [ { "finish_reason": "stop",
                               "message": { "role": "assistant", "content": "For work, the best match is …" } } ] }
}
```

Two parts: **`response`** is about the HTTP call (the status and the
headers). **`result`** is what the model sent.

![An animation that builds the path. Dollar sign: the start of the JSON. Dot result: the answer of the model. Dot choices: a list. 0 in square brackets: the first item, because the list starts at 0. Dot message. Dot content: the text. The full expression is JSON_VALUE of the response with the path dollar dot result dot choices 0 dot message dot content.](rag-5-json-path.svg)

```sql
SELECT JSON_VALUE(@response, '$.result.choices[0].message.content') AS answer,
       JSON_VALUE(@response, '$.response.status.http.code')         AS http_code;
```

```check
{
  "tag": "Exam style",
  "q": "Which expression gives the text that the chat model wrote?",
  "options": [
    "JSON_VALUE(@response, '$.result.choices[0].message.content')",
    "JSON_VALUE(@response, '$.result.choices[1].message.content')",
    "JSON_VALUE(@response, '$.response.message.content')"
  ],
  "answer": 0,
  "hints": [null, "[1] is the SECOND item. A list in a JSON path starts at 0.", "The key 'response' has the HTTP status. The answer of the model is under 'result'."],
  "why": "result, then the first item of the list choices, then message, then content."
}
```

```check
{
  "tag": "Exam style",
  "q": "A procedure must stop with an error message when the call to the model was not successful. Which value do you examine?",
  "options": [
    "JSON_VALUE(@response, '$.response.status.http.code'), and compare it with 200",
    "JSON_VALUE(@response, '$.result.choices[0].finish_reason')",
    "@@ROWCOUNT"
  ],
  "answer": 0,
  "hints": [null, "That tells why the model stopped writing. It exists only when the call was successful.", "The call changes no rows."],
  "why": "The HTTP status is in the 'response' part. 200 = OK. For example, 429 = too many requests."
}
```

## 3. In a real application

The chat bot of the ordering app puts the four steps in one stored
procedure: embed the question, retrieve the rows as JSON, call the
model, return the text. The app only runs
`EXEC dbo.AskShop @question`.

| Decision | Reason |
|---|---|
| Examine the HTTP code before you read the answer | A limit or a time-out must give a clear message, not an empty answer |
| A user needs the permission `EXECUTE ANY EXTERNAL ENDPOINT` | A call to the outside is a privilege. Give it to the procedure owner, not to all users |
| The answer has `**` around some words | The model writes Markdown. `**text**` is bold. The app shows it or removes it |
| A long answer | `JSON_VALUE` gives a maximum of 4,000 characters. For a longer text, use `OPENJSON` with a column of the type `nvarchar(max)` |

```check
{
  "tag": "Exam style",
  "q": "The chat bot works in tests. In production, at busy hours, some customers get an empty answer. The procedure reads the content with JSON_VALUE and does not examine anything else. What do you add first?",
  "options": [
    "A test of $.response.status.http.code, with a clear message or a retry when it is not 200",
    "A larger vector column",
    "A second full-text catalog"
  ],
  "answer": 0,
  "hints": [null, "The vector is for the search. The empty answer comes from the call.", "Full-text search is not part of the call to the model."],
  "why": "At busy hours the deployment reaches its limit and returns a code such as 429. Then there is no 'result' to read, and JSON_VALUE gives NULL."
}
```

> [!WARNING]
> **Exam traps**
>
> - Chat call from T-SQL: **`sys.sp_invoke_external_rest_endpoint`**.
> - Parameters: **`@url`**, **`@method`** (`'POST'`),
>   **`@payload`**, **`@credential`**, **`@response OUTPUT`**.
> - The **`@url`** must **start with the credential name**. If not:
>   "credential cannot be used".
> - Chat URL: `…/openai/deployments/<deployment>/chat/completions`.
> - Response: **`response`** = HTTP status and headers.
>   **`result`** = the answer of the model.
> - **`$.result.choices[0].message.content`**. Lists start at
>   **0**.
> - **`$.response.status.http.code`** = **200** when it is OK.
> - SQL Server 2025: `sp_configure 'external rest endpoint
>   enabled', 1`. Azure SQL Database: not necessary.
> - Embeddings for a table → `AI_GENERATE_EMBEDDINGS`. Chat →
>   the stored procedure.

Next: [Retrieval decides the answer](/learn/rag/retrieval-decides-the-answer).

## Key takeaways

- One procedure calls the model. One function reads the answer.
- The credential and the URL must agree.
- The response has two parts: the HTTP call, and the result.
- Know the path to the text by heart.
