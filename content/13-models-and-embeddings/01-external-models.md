---
title: "External models: what to examine"
lede: The database does not contain an AI model. It calls a model that runs outside, for example in Azure OpenAI. This lesson gives the words that describe a model. The exam gives a need and asks which type of model or which property answers it.
quiz:
  - q: "Which type of model changes text in to a vector?"
    options:
      - "A chat model"
      - "An embedding model"
      - "An image generation model"
    answer: 1
    why: "Text in, vector out: an embedding model, on the embeddings endpoint."
  - q: "What is a token?"
    options:
      - "One full sentence"
      - "A small part of text, and the unit of the price"
      - "A password for the model"
    answer: 1
    why: "Models count and charge in tokens: input tokens and output tokens."
  - q: "A model accepts text and images as input. What is the word for it?"
    options:
      - "Multimodal"
      - "Multilingual"
      - "Structured"
    answer: 0
    why: "More than one type of input = multimodal. Multilingual is about languages."
  - q: "What does the context window limit?"
    options:
      - "The number of tokens that the model can read in one request"
      - "The number of users"
      - "The number of languages"
    answer: 0
    why: "It is the maximum input, with the earlier parts of the conversation included."
  - q: "The application must get the answer of the model as JSON with a fixed form. Which feature?"
    options:
      - "Structured outputs"
      - "Cached input"
      - "Knowledge cutoff"
    answer: 0
    why: "Structured outputs make the model answer in a JSON form that you give."
  - q: "Which one is an embedding model?"
    options:
      - "text-embedding-3-small"
      - "A GPT chat model"
      - "An image generation model"
    answer: 0
    why: "The name says it. Also text-embedding-3-large and text-embedding-ada-002."
---

# External Models: What to Examine

## 1. Two types of model

> **External model**: an AI model that runs outside the database. The
> database (or the application) sends it a request and gets a result.

```check
{
  "tag": "Predict",
  "q": "A table has 10,000 product descriptions. You want a search that finds 'bike for rain' when the description says 'disc brakes for a wet road'. You must store the meaning of each description as numbers. Which model do you call?",
  "options": [
    "A chat model, because it understands text",
    "An embedding model, because it gives a vector for each text",
    "An image model"
  ],
  "answer": 1,
  "hints": ["It understands text, but its output is new text, not numbers that you can compare.", null, "There are no images here."],
  "why": "An embedding is a vector: a list of numbers that holds the meaning of a text. Only an embedding model makes it."
}
```

![A chat model uses the chat completions endpoint: text in, text out. An embedding model, for example text-embedding-3-small, uses the embeddings endpoint: text in, a vector out. A chat model cannot make the vector, and an embedding model cannot write the answer.](model-1-two-model-types.svg)

| | Chat model | Embedding model |
|---|---|---|
| **Endpoint** | Chat completions | Embeddings |
| **Output** | Text | A vector (numbers) |
| **Use** | Answer, summary, JSON | Search by meaning |
| **Examples** | GPT models | `text-embedding-3-small`, `text-embedding-3-large`, `text-embedding-ada-002` |

Other companies have embedding models too, for example Cohere
(`embed-english`, `embed-multilingual`).

```check
{
  "tag": "Exam style",
  "q": "A solution has two steps. Step 1: find the five products with a description nearest in meaning to the question of the user. Step 2: write a short answer for the user from those five products. Which model for each step?",
  "options": [
    "Step 1: embedding model. Step 2: chat model",
    "Step 1: chat model. Step 2: embedding model",
    "An embedding model for the two steps"
  ],
  "answer": 0,
  "hints": [null, "Which one gives numbers that you can compare?", "An embedding model gives only numbers. It cannot write a sentence."],
  "why": "Search by meaning needs vectors: embedding model. To write text: chat model. This pair is the base of RAG."
}
```

## 2. Tokens

> **Token**: a small part of text, approximately a syllable or a short
> word. A model counts in tokens, has its limits in tokens, and has
> its price in tokens.

| Word | Meaning |
|---|---|
| **Input tokens** | What you send to the model |
| **Output tokens** | What the model sends back. Usually the highest price |
| **Cached input** | Input that the model got before. A lower price |
| **Context window** | The maximum number of tokens that the model can read in one request. Earlier messages of the conversation count |
| **Maximum output tokens** | The maximum length of one answer |

```check
{
  "tag": "Predict",
  "q": "A chat application sends all the earlier messages with each new question. After a very long conversation, the total is larger than the context window. What happens?",
  "options": [
    "The model makes its context window larger",
    "The oldest messages do not fit, so the model does not see them and 'forgets' them",
    "The price becomes zero"
  ],
  "answer": 1,
  "hints": ["The size is a fixed property of the model.", null, "You pay for each token that you send."],
  "why": "A model has no memory between requests. It knows only what is in the context window of this request."
}
```

```check
{
  "tag": "Exam style",
  "q": "A model must summarize contracts of 200 pages in one request. Which property do you examine first?",
  "options": [
    "The size of the context window",
    "The knowledge cutoff date",
    "The number of languages"
  ],
  "answer": 0,
  "hints": [null, "The contract is in the request. The model does not need to know it from training.", "The scenario does not speak about languages."],
  "why": "A long input must fit in the context window. If it does not fit, you must divide the text in to parts (chunks)."
}
```

## 3. The properties of a model

![The need and the property. Images or audio in the input: modalities. Long input: context window. Long answer: maximum output tokens. Low cost: price per one million tokens for input, cached input and output. Text to a vector: the embeddings endpoint. An answer that the application reads as data: structured outputs. Many languages: a multilingual model. Facts newer than the model: the knowledge cutoff date.](model-2-evaluate-a-model.svg)

```check
{
  "tag": "Exam style",
  "q": "Customers upload a photo of a broken part, and write a text about the problem. One model must read the two. What must the model be?",
  "options": [
    "Multilingual",
    "Multimodal",
    "An embedding model with 3072 dimensions"
  ],
  "answer": 1,
  "hints": ["That is about languages. A photo is not a language.", null, "The need is two types of input."],
  "why": "Modal = type of input (text, image, audio, video). More than one = multimodal."
}
```

```check
{
  "tag": "Exam style",
  "q": "A stored procedure calls a chat model and must read the fields category and priority from the answer with OPENJSON. Sometimes the model answers with a free sentence, and the procedure fails. Which feature of the model solves this?",
  "options": [
    "A larger context window",
    "Structured outputs",
    "Cached input"
  ],
  "answer": 1,
  "hints": ["The input fits. The problem is the form of the output.", null, "That is a lower price for repeated input."],
  "why": "With structured outputs you give a JSON schema, and the answer always has that form."
}
```

```check
{
  "tag": "Exam style",
  "q": "Product descriptions are in English, Spanish and Japanese. A search in English must also find the Spanish and Japanese products. What do you examine in the embedding model?",
  "options": [
    "That it is multilingual",
    "That it is multimodal",
    "Its maximum output tokens"
  ],
  "answer": 0,
  "hints": [null, "All the input is text. It is one type of input.", "An embedding model gives a vector of a fixed size."],
  "why": "A multilingual embedding model gives near vectors to texts with the same meaning in different languages."
}
```

```check
{
  "tag": "Exam style",
  "q": "The knowledge cutoff of a chat model is one year ago. Users ask about products that the company added last month. The model gives wrong answers. What is the correct solution?",
  "options": [
    "Wait for a newer model",
    "Find the related rows in the database and send them to the model in the prompt",
    "Make the context window smaller"
  ],
  "answer": 1,
  "hints": ["A newer model also does not know your private data.", null, "That gives the model less information."],
  "why": "The model knows nothing after its cutoff date and nothing about your private data. You give it the data in the request. That is retrieval-augmented generation (RAG)."
}
```

> [!WARNING]
> **Exam traps**
>
> - **Embedding model**: text → **vector**. **Chat model**: text →
>   **text**. They are not interchangeable.
> - Embedding models: **`text-embedding-3-small`**,
>   **`text-embedding-3-large`**, **`text-embedding-ada-002`**.
> - **Multimodal** = many types of input. **Multilingual** = many
>   languages.
> - **Context window** = limit of the **input**. **Maximum output
>   tokens** = limit of the **answer**.
> - Price is **per token**, different for **input**, **cached input**
>   and **output**.
> - JSON with a fixed form → **structured outputs**.
> - The model does not know data after its **cutoff date** or your
>   private data. Send the data in the request.

Next: [Give the database access to a model](/learn/models-and-embeddings/give-the-database-access-to-a-model).

## Key takeaways

- The model is **outside** the database.
- Two types: **embedding** (vector, for search) and **chat** (text,
  for answers).
- **Tokens** are the unit of the limits and of the price.
- Select a model from the need: input types, input size, cost,
  languages, output form.
