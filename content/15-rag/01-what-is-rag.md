---
title: "What is RAG"
lede: A search returns rows. A person wants an answer. Retrieval-augmented generation (RAG) puts the two together. The database finds the rows, and a language model writes the answer from them. The exam asks what RAG is, when to use it, and why it is better than training a model.
quiz:
  - q: "What do the three words of RAG mean, in order?"
    options:
      - "Retrieve the relevant data, augment the prompt with it, generate the answer"
      - "Read, analyze, group"
      - "Rank, aggregate, generate"
    answer: 0
    why: "Retrieval-augmented generation."
  - q: "Which type of model writes the answer in RAG?"
    options:
      - "A chat (language) model"
      - "An embedding model"
    answer: 0
    why: "An embedding model gives only vectors. It is used in the retrieve step."
  - q: "The data changes each hour. Which approach always answers from the newest data?"
    options:
      - "RAG"
      - "A fine-tuned model"
    answer: 0
    why: "RAG reads the data at question time. A fine-tuned model must be trained again."
  - q: "What does 'grounded' mean?"
    options:
      - "The answer is based on the data that you give in the prompt"
      - "The model runs on a local server"
      - "The model was trained on your data"
    answer: 0
    why: "Grounding = the answer comes from supplied data, not from the memory of the model."
  - q: "What goes in the prompt of a RAG request?"
    options:
      - "Instructions, the retrieved rows as context, and the question"
      - "Only the question"
      - "The full database"
    answer: 0
    why: "The rows are the context. With only the question, the model answers from its training."
  - q: "Which one is an advantage of RAG over fine-tuning?"
    options:
      - "No training time and no training cost"
      - "It needs no database"
      - "It needs no model"
    answer: 0
    why: "The queries are ready immediately. Fine-tuning takes hours and money, and again after each change."
---

# What Is RAG

## 1. From a search to an answer

```check
{
  "tag": "Predict",
  "q": "You ask a chat model, with no other data: 'Which laptop in our shop is good for work?' The model has never seen the catalog of the shop. What does it answer?",
  "options": [
    "It says that it has no data, always",
    "A general answer from its training, or product names and prices that it invents",
    "The correct products of the shop"
  ],
  "answer": 1,
  "hints": ["Sometimes. But a model usually tries to give an answer.", null, "It cannot know the catalog."],
  "why": "A model knows only its training data and the text in the prompt. To answer about YOUR data, the data must be in the prompt. That is RAG."
}
```

> **Retrieval-augmented generation (RAG)**: retrieve the relevant
> rows from your data, put them in the prompt as context, and let a
> language model generate the answer from them.
> **Grounded**: the answer is based on that supplied data.

![An animated picture. A user asks for a good laptop for work. Step 1, retrieve: a stored procedure searches the table Reviews for the relevant rows. Step 2, augment: it builds a prompt with instructions, the rows as context, and the question. Step 3, generate: a chat model in the Foundry resource writes the answer from the rows. Step 4, convert: the response is JSON, and the procedure takes the answer text from it.](rag-1-flow.svg)

A prompt of a RAG request has three parts:

```text
You are an assistant of a shop. Answer only from the reviews below.
If the reviews do not have the answer, say that you do not know.      ← instructions

Reviews:
- Contoso Book 14: fast, quiet keyboard, 10 hours of battery …
- Fabrikam Air: light, but it becomes hot with video calls …           ← context: the rows

Question: What is a good laptop for me to use for work?               ← the question
```

```check
{
  "tag": "Exam style",
  "q": "Put the steps of a RAG request in the correct order. A: Send the prompt to the language model. B: Search the database for relevant rows. C: Take the answer from the response. D: Build a prompt that includes the rows.",
  "options": [
    "B, D, A, C",
    "A, B, D, C",
    "D, B, A, C",
    "B, A, D, C"
  ],
  "answer": 0,
  "hints": [null, "The model must get the rows. So the search is before the call.", "The prompt needs the rows, so the search comes first.", "The prompt must exist before you send it."],
  "why": "Retrieve → augment → generate → convert the response."
}
```

## 2. Two models, two tasks

| Step | Model | Why |
|---|---|---|
| Retrieve (vector search) | **Embedding** model, for example `text-embedding-3-small` | Changes the question in to a vector to compare |
| Generate | **Chat** model, for example a GPT mini model | Reads the prompt and writes text |

The embedding model of the earlier sections **cannot** answer a
question. RAG needs a second deployment in Microsoft Foundry: a chat
model.

```check
{
  "tag": "Exam style",
  "q": "A database has an external model for text-embedding-3-small, and the vector search works. The team now wants answers in natural language from the rows that the search finds. What must they add?",
  "options": [
    "A deployment of a chat model, and a call to it with the rows in the prompt",
    "A second embedding model with more dimensions",
    "A full-text index"
  ],
  "answer": 0,
  "hints": [null, "More dimensions give better vectors. They still do not write text.", "That adds a second type of search, not an answer."],
  "why": "Search = embedding model. Answer = chat model."
}
```

## 3. RAG or a custom model

![RAG: the model is not changed and the data goes in the prompt. No training, ready immediately, and a new row is in the next answer. Fine-tuning: the model is trained again, which takes hours and hundreds of dollars, and a new row is not known until you train again. A question that says answers from the latest data with no training means RAG.](rag-2-rag-or-fine-tune.svg)

```check
{
  "tag": "Exam style",
  "q": "A company wants a chat bot that answers questions about orders. New orders arrive each minute. The answers must include the newest orders. Which approach?",
  "options": [
    "Fine-tune a model on the orders table each night",
    "RAG: retrieve the relevant orders at question time and send them in the prompt",
    "Use a larger model with no additional data"
  ],
  "answer": 1,
  "hints": ["Then an order from this morning is not known until tomorrow.", null, "A larger model still does not know the orders."],
  "why": "RAG reads the database when the question arrives, so the data is always current."
}
```

```check
{
  "tag": "Exam style",
  "q": "Which TWO are reasons to select RAG and not a fine-tuned model?",
  "options": [
    "No training time and no training cost before the first answer",
    "When the data changes, the next answer uses the new data with no more work",
    "The model becomes smaller",
    "No database is necessary"
  ],
  "answer": [0, 1],
  "hints": [null, null, "RAG does not change the model.", "RAG needs a place to retrieve from."],
  "why": "The two usual reasons: time and cost, and data that stays current."
}
```

## 4. When to use RAG

| Need | RAG? |
|---|---|
| Questions in natural language about conference sessions and handouts | Yes |
| A summary or a presentation from your sales data | Yes |
| Solutions from your troubleshooting guides and company policies | Yes |
| Answers about the purchases of a customer or the latest sales | Yes |
| A list of the 10 nearest products, with no text | No. That is only a search |

```check
{
  "tag": "Exam style",
  "q": "An app shows 'similar products' as a list of 5 rows under each product. No sentence is written. Is RAG necessary?",
  "options": [
    "Yes. All AI features need RAG",
    "No. A vector search is sufficient. There is nothing to generate",
    "Yes, to make the vectors"
  ],
  "answer": 1,
  "hints": ["RAG adds a language model to write text. Is text needed?", null, "Vectors come from the embedding model, with or without RAG."],
  "why": "RAG = search + a written answer. With only a list, stop after the search and do not pay for a chat model."
}
```

## 5. In a real application

The chat bot of the ordering app is RAG. The customer writes "I am
looking for gym shoes". The stored procedure:

1. **Retrieves** the 5 nearest products that are in stock (hybrid
   search and a `WHERE`).
2. **Augments**: builds a prompt with the instructions, the 5
   products with name and price, and the question.
3. Sends it to the chat model, which **generates** a short answer
   that names real products.
4. **Converts** the JSON response to text for the app.

```check
{
  "tag": "Exam style",
  "q": "The chat bot recommends a shoe that the shop stopped selling last year. The retrieve step returns only products that are in stock, but the prompt says only: 'Answer the question of the customer.' What is the best correction?",
  "options": [
    "Add an instruction: answer only from the products in the context, and say when none of them fits",
    "Fine-tune the model on the catalog",
    "Send more products in the prompt"
  ],
  "answer": 0,
  "hints": [null, "Then the model still has old products in its memory, and the catalog changes each day.", "More rows do not stop the model from using its training."],
  "why": "Retrieval gives the correct data. The instruction makes the model stay with that data. The two together are grounding."
}
```

> [!WARNING]
> **Exam traps**
>
> - **RAG** = **retrieve** → **augment** (the prompt) →
>   **generate**. Then convert the response.
> - **Grounded** = the answer comes from **your data in the
>   prompt**.
> - RAG needs a **chat model**. The **embedding model** only helps
>   to retrieve.
> - **RAG over fine-tuning**: no training **time**, no training
>   **cost**, and data that **changes** is used immediately.
> - Fine-tuning: hours, money, and **train again** after each
>   change.
> - "Latest data", "natural language answer", "your documents" →
>   **RAG**.
> - Only a list of similar rows → a **search**, not RAG.

Next: [Rows to JSON for the model](/learn/rag/rows-to-json).

## Key takeaways

- A model knows its training and the prompt. RAG puts your data in
  the prompt.
- Three words, in order: retrieve, augment, generate.
- Two models: one to search, one to answer.
- The model is not trained, so the answer follows the data.
