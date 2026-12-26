---
title: "Full-text, vector or hybrid search"
lede: A vector search finds meaning. It is weak for an exact word or a product code. Full-text search is the opposite. Hybrid search uses the two. The exam describes what users search for, and asks which type of search, or which full-text term.
quiz:
  - q: "Users search for exact product codes such as GS-4420. Which search?"
    options:
      - "Full-text search"
      - "Vector search"
    answer: 0
    why: "A code has no meaning to compare. It is an exact word."
  - q: "A search for 'kitten' must also find 'young cat'. Which search?"
    options:
      - "Full-text search with a simple term"
      - "Vector search"
    answer: 1
    why: "Different words, the same meaning: semantic search."
  - q: "What does hybrid search do?"
    options:
      - "A full-text search and a vector search, joined in one result"
      - "Two vector searches with different metrics"
      - "A LIKE search and a full-text search"
    answer: 0
    why: "Words and meaning together. It costs more, because it runs two searches."
  - q: "Which full-text term finds 'begin' and 'begged' from 'beg*'?"
    options:
      - "A prefix term"
      - "A proximity term"
      - "A weighted term"
    answer: 0
    why: "A prefix term: words that start with the given letters."
  - q: "Which full-text term finds 'bought' when the search word is 'buy'?"
    options:
      - "A generation term (inflectional forms)"
      - "A prefix term"
      - "A simple term"
    answer: 0
    why: "Verb tenses, and singular and plural: a generation term."
  - q: "Why is full-text search faster than WHERE col LIKE '%word%'?"
    options:
      - "It uses an index of the words, so it does not read each row"
      - "It uses a GPU"
      - "It is not faster"
    answer: 0
    why: "A seek in the full-text index, in place of a scan of the table."
---

# Full-Text, Vector or Hybrid Search

## 1. Three types of search

```check
{
  "tag": "Predict",
  "q": "In the ordering app, a customer types the code from an old invoice in the search box: 'GS-4420'. The app uses only vector search. What does the customer probably see?",
  "options": [
    "The product GS-4420, first in the list",
    "Some products that are not related, because a code has no meaning that an embedding can compare",
    "An error"
  ],
  "answer": 1,
  "hints": ["What is the 'meaning' of GS-4420?", null, "The query is valid. It always returns the nearest rows."],
  "why": "Vector search is for meaning. For an exact word, a name or a code, you need a search on the words: full-text search."
}
```

![An animation of the question gym shoes on the same six products. Full-text search looks at the words and finds the two products that have the words gym shoes. Vector search looks at the meaning and finds the gym shoes, the indoor training sneaker and the running shoe. Hybrid search joins the two in one list, with the product that is in the two lists first. For the product code GS-4420, full-text search finds the exact code and vector search does not.](search-9-three-searches.svg)

| | Full-text search | Vector search | Hybrid search |
|---|---|---|---|
| **Looks at** | The **words** | The **meaning** | The two |
| **Finds** | Exact words, phrases, word forms, codes, names | Different words with the same meaning | The union, in one ranked list |
| **Needs** | A **full-text index** | Embeddings in a **vector** column | The two |
| **Weak point** | "sneaker" does not find "trainer" | A code or a rare name | It runs two searches, so it costs more |
| **Age** | In SQL Server for decades | New: AI models | New |

```check
{
  "tag": "Exam style",
  "q": "A support portal has 2 million documents. Users search with questions in their own words, for example 'my screen stays black after an update'. The documents use technical words such as 'display driver failure'. Which search?",
  "options": [
    "Full-text search with a simple term",
    "Vector search",
    "WHERE body LIKE '%screen stays black%'"
  ],
  "answer": 1,
  "hints": ["The documents do not have the words of the user.", null, "That finds only the exact sequence of characters."],
  "why": "The user and the document use different words for one meaning. That is semantic search."
}
```

```check
{
  "tag": "Exam style",
  "q": "A legal team searches contracts for the exact phrase 'force majeure' and for the contract number. A result with a similar meaning but different words is not acceptable. Which search?",
  "options": [
    "Vector search",
    "Full-text search",
    "Hybrid search"
  ],
  "answer": 1,
  "hints": ["Vector search returns 'similar meaning', which they do not want.", null, "The vector half adds results with different words."],
  "why": "Exact words and exact numbers: full-text search."
}
```

```check
{
  "tag": "Exam style",
  "q": "The search box of a shop gets all types of input: product codes, brand names, and free sentences such as 'something warm for a winter run'. One search must give good results for all of them. Which search?",
  "options": [
    "Full-text search only",
    "Vector search only",
    "Hybrid search"
  ],
  "answer": 2,
  "hints": ["The free sentences fail.", "The product codes fail.", null],
  "why": "When you do not know if the user wants exact words or a meaning, do the two and join the results."
}
```

## 2. Why full-text search is fast

`WHERE review LIKE '%keyboard%'` reads each row and each character:
a **scan**. Full-text search makes an **index of the words**. For
each word, the index says which rows have it: a **seek**.

```check
{
  "tag": "Exam style",
  "q": "A query with WHERE body LIKE '%invoice%' takes 40 seconds on 50,000 long documents. A normal nonclustered index on the column body exists. Why does it not help, and what does?",
  "options": [
    "A pattern that starts with % cannot seek in a normal index. A full-text index and a full-text query can",
    "The index is too small. Make a larger index",
    "LIKE is always fast. The problem is the network"
  ],
  "answer": 0,
  "hints": [null, "The size is not the problem. The order of the index is by the start of the value.", "A leading wildcard gives a scan."],
  "why": "A normal index is sorted from the first character. A word in the middle of a text needs an index of words."
}
```

## 3. The terms of a full-text search

Full-text search is more than "has this word". Each type of
question has a name. The exam uses these names.

| Term | It finds | Example |
|---|---|---|
| **Simple term** | One exact word or phrase | `keyboard`, `"gym shoes"` |
| **Prefix term** | Words that **start** with the letters | `"beg*"` → begin, begged |
| **Generation term** | Other **forms** of the word: tenses, singular and plural | buy → bought, goose → geese |
| **Proximity term** | A word **near** a second word | `keyboard` near `broken` |
| **Thesaurus** | **Synonyms** from a list | car → automobile |
| **Weighted term** | Words with an **importance** that you give | `fast` weight 0.8, `cheap` weight 0.2 |

```check
{
  "tag": "Exam style",
  "q": "A user searches for 'run'. The search must also find reviews with 'ran', 'runs' and 'running'. Which term?",
  "options": [
    "A simple term",
    "A generation term",
    "A proximity term"
  ],
  "answer": 1,
  "hints": ["That finds only 'run'.", null, "That is about the distance between two words."],
  "why": "Different forms of one word (inflections) = a generation term. Note that 'ran' does not start with 'run', so a prefix term does not find it."
}
```

```check
{
  "tag": "Exam style",
  "q": "A search must find reviews where the word 'battery' is in the same sentence as the word 'hot', not only somewhere in a long review. Which term?",
  "options": [
    "A proximity term",
    "A weighted term",
    "A prefix term"
  ],
  "answer": 0,
  "hints": [null, "That gives an importance to each word.", "That is about the start of one word."],
  "why": "Near = proximity."
}
```

```check
{
  "tag": "Exam style",
  "q": "A search for 'micro*' returns microphone, microwave and Microsoft. Which term is this?",
  "options": [
    "A prefix term",
    "A generation term",
    "A thesaurus term"
  ],
  "answer": 0,
  "hints": [null, "Those three words are not forms of one word.", "They are not synonyms."],
  "why": "The star after the letters: all words that start with them."
}
```

## 4. In a real application

The search box of the ordering app, by type of input:

| The customer types | What it is | Search |
|---|---|---|
| `GS-4420` | A product code | Full-text: simple term |
| `nike` | A brand name | Full-text: simple term |
| `sneak` (the customer is still typing) | The start of a word | Full-text: prefix term |
| `shoes for the gym` | A need, in free words | Vector search |
| Unknown: all of these, in one box | A mix | **Hybrid search** |

> [!WARNING]
> **Exam traps**
>
> - **Exact word, phrase, code, name** → **full-text search**.
> - **Meaning, different words** → **vector search**.
> - **You do not know which** → **hybrid** (the two; more cost).
> - Full-text needs a **full-text index**. It is a **seek**, where
>   `LIKE '%…%'` is a **scan**.
> - **Simple** = exact. **Prefix** = `"beg*"`. **Generation** =
>   word forms (buy, bought). **Proximity** = near. **Thesaurus** =
>   synonyms. **Weighted** = importance.
> - "bought" from "buy" is a **generation** term, not a prefix term.
> - Synonyms from a **list** = thesaurus (full-text). Synonyms from
>   a **model** = vector search.

Next: [Implement full-text search](/learn/intelligent-search/implement-full-text-search).

## Key takeaways

- Words → full-text. Meaning → vector. Unknown → hybrid.
- Full-text search is fast because of its index of words.
- Six term types. Know the name for each need.
- Real search boxes get mixed input, so real applications use
  hybrid search.
