---
title: "Which columns to embed"
lede: A table has many columns, and the model takes one text. This lesson shows which columns go in that text and which stay out. The exam gives a table and a search need, and asks which columns to include.
quiz:
  - q: "Which column is the best candidate for an embedding?"
    options:
      - "ReviewId, an integer key"
      - "ReviewText, free text that a customer wrote"
      - "Price, a decimal number"
    answer: 1
    why: "Embed text that has meaning, and whose meaning you want to search."
  - q: "You embed the columns category, product name and review. What do you send to the model for one row?"
    options:
      - "Three separate texts, so the row has three vectors"
      - "One text: the three values joined together"
      - "Only the longest value"
    answer: 1
    why: "Join the values with a space or punctuation. One text, one vector for the row."
  - q: "Users will always filter on the exact category. What is the best use of the column Category?"
    options:
      - "Only in the embedding"
      - "A normal column with WHERE Category = ..."
      - "Delete it"
    answer: 1
    why: "An exact value is a filter. A vector is for meaning."
  - q: "What is the approximate maximum input of an OpenAI embedding model, for one text?"
    options:
      - "About 800 tokens"
      - "About 8,000 tokens"
      - "About 8 million tokens"
    answer: 1
    why: "8,192 tokens. A longer text must be divided in to chunks."
  - q: "A review is much longer than the input limit of the model. What must you do?"
    options:
      - "Divide the text in to chunks and embed each chunk"
      - "Use a chat model"
      - "Store the review as an integer"
    answer: 0
    why: "Chunks are the subject of the next lesson."
  - q: "What can you do with two embeddings?"
    options:
      - "Compare them to see if the two texts have a similar meaning"
      - "Read the original text from them"
      - "Sort them alphabetically"
    answer: 0
    why: "Near vectors = similar meaning. That is semantic search."
---

# Which Columns to Embed

## 1. What an embedding is for

> **Embedding**: a vector of decimal numbers that holds the meaning
> of a text. Two texts with a similar meaning have vectors that are
> near.

```check
{
  "tag": "Predict",
  "q": "A customer writes: 'My product is not working, what should I do?' Which review has the nearest embedding?",
  "options": [
    "'One star. Trackpad not working.'",
    "'Best laptop in this price segment.'",
    "'Working from home is good with this product desk.'"
  ],
  "answer": 0,
  "hints": [null, "This is about a good product. The meaning is the opposite.", "It has the words 'working' and 'product', but a different meaning."],
  "why": "An embedding compares meaning, not words. This is semantic search. A text search would also find the third answer, because of the words."
}
```

## 2. The rule

**Embed the columns that have meaning, and whose meaning you want to
search.**

![The table Reviews. id: no, a number with no meaning. category: maybe, metadata that is frequently better as a filter. product_name: maybe, if users search for it in their own words. review: yes, free text with meaning. The selected columns are joined in to one string, the model gets that string, and one vector comes back for the row.](model-7-which-columns.svg)

| Type of column | Embed? | Use it for |
|---|---|---|
| Free text: review, description, comment, the body of a document | **Yes** | Semantic search |
| Metadata: title, category, tags, author, language | **It depends** on the purpose | Frequently a filter (`WHERE`) or a text search |
| Identifier: a key, a number, a GUID, a code | **No** | Join and look up the row |
| A number or a date with no text meaning: price, quantity | **No** | Filter and sort |

```check
{
  "tag": "Exam style",
  "q": "A table Products has ProductID (int), SKU (char(10)), Name, Description (long text), Price and ModifiedDate. Users search with sentences such as 'a light bike for long mountain roads'. Which columns do you include in the embedding?",
  "options": [
    "ProductID and SKU",
    "Name and Description",
    "Price and ModifiedDate",
    "All six columns"
  ],
  "answer": 1,
  "hints": ["Keys and codes have no meaning to compare.", null, "A number and a date do not describe the product in words.", "Values with no meaning add noise, so the vector describes the product less well."],
  "why": "Name and Description are text with meaning, and that meaning is what the user searches."
}
```

```check
{
  "tag": "Exam style",
  "q": "Users always select one category from a list, and then write a free question. How do you use the columns Category and ReviewText?",
  "options": [
    "Embed the two columns together, and use no WHERE",
    "Filter with WHERE Category = @c, and do the vector search on the embedding of ReviewText",
    "Embed Category only"
  ],
  "answer": 1,
  "hints": ["A vector search gives 'near', not 'exactly this category'. Wrong categories can come back.", null, "Then the review text is not searched."],
  "why": "An exact value is a filter. Meaning is for the vector. The two work together in one query."
}
```

## 3. One row, one string

The model takes **one text** and gives **one vector**. When you
embed more than one column, join them first:

```sql
SELECT AI_GENERATE_EMBEDDINGS(
         CONCAT_WS('. ', category, product_name, review)
         USE MODEL EmbeddingModel)
FROM dbo.Reviews;
```

```check
{
  "tag": "Exam style",
  "q": "You want one embedding for each row, from the columns category, product_name and review. Which expression do you give to AI_GENERATE_EMBEDDINGS?",
  "options": [
    "CONCAT_WS('. ', category, product_name, review)",
    "category, product_name, review",
    "id"
  ],
  "answer": 0,
  "hints": [null, "The function takes one text, not a list of three.", "The key has no meaning."],
  "why": "Join the values to one string, with a space or punctuation between them, so the model sees where one value stops."
}
```

## 4. The limits of the model

| Limit | Value |
|---|---|
| Length of **one** input text | **8,192 tokens** for the OpenAI embedding models. One token ≈ 4 characters |
| Number of inputs in **one** request | **2,048** |
| Speed | Each deployment has a limit of **tokens for each minute** |

```check
{
  "tag": "Exam style",
  "q": "Most rows have a review of some sentences. One row has a review of 60 pages. The call for that row fails. What is the cause, and the solution?",
  "options": [
    "The text is longer than the input limit of the model. Divide it in to chunks and embed each chunk",
    "The master key is missing. Make a master key",
    "The model does not know the language. Use a chat model"
  ],
  "answer": 0,
  "hints": [null, "The other rows work, so the objects are correct.", "The other rows are in the same language."],
  "why": "An embedding model has a maximum input in tokens. Long text must go in parts."
}
```

```check
{
  "tag": "Exam style",
  "q": "A job makes embeddings for 2 million rows as fast as possible. After a short time, many calls fail with an error 'too many requests'. What is the most probable cause?",
  "options": [
    "The tokens-per-minute limit of the deployment",
    "The 8,192 token limit of one input",
    "The table has no primary key"
  ],
  "answer": 0,
  "hints": [null, "That limit is about the length of one text. Here the problem starts after many calls.", "A key does not change the number of calls."],
  "why": "A deployment accepts a fixed number of tokens each minute. Send the rows in batches, or make the limit of the deployment higher."
}
```

> [!WARNING]
> **Exam traps**
>
> - Embed **text with meaning** that you want to **search by
>   meaning**.
> - **Do not** embed keys, identifiers, codes, or numbers with no
>   meaning.
> - Metadata (category, tags, author): **depends on the purpose**.
>   An exact value is a **filter**.
> - Many columns → **one joined string** → **one vector**.
> - One input: **8,192 tokens** maximum. One request: **2,048**
>   inputs maximum.
> - Too long → **chunks**. Too fast → **tokens-per-minute** limit.

Next: [Chunks: divide long text](/learn/models-and-embeddings/chunks).

## Key takeaways

- An embedding is for **meaning**. Ask: will a user search this
  column in their own words?
- Free text: yes. Identifier: no. Metadata: it depends.
- Join the columns before the call.
- A long text does not fit: divide it.
