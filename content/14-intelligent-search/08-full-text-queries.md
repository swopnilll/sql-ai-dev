---
title: "Full-text queries: CONTAINS and FREETEXT"
lede: The catalog and the index exist. Now the queries. Four functions, in two pairs. This lesson is syntax, and the exam asks it as syntax. Which function, which search string, and what comes back.
quiz:
  - q: "Which function matches a precise word, phrase or prefix, as a condition in WHERE?"
    options:
      - "CONTAINS"
      - "FREETEXT"
      - "CONTAINSTABLE"
    answer: 0
    why: "CONTAINS = precise, and a condition."
  - q: "Which two columns does CONTAINSTABLE return?"
    options:
      - "[KEY] and [RANK]"
      - "id and distance"
      - "word and count"
    answer: 0
    why: "KEY for the join, RANK for the quality of the match."
  - q: "A row has RANK 800 and a second row has RANK 120. Which one is the better match?"
    options:
      - "800"
      - "120"
    answer: 0
    why: "RANK goes from 0 to 1000, and higher is better. A vector distance is the opposite."
  - q: "Which search string finds 'works', 'working' and 'worked'?"
    options:
      - "'FORMSOF(INFLECTIONAL, work)'"
      - "'work%'"
      - "'NEAR(work)'"
    answer: 0
    why: "Inflectional forms. The % wildcard is for LIKE, not for full-text."
  - q: "Which wildcard does a full-text prefix term use?"
    options:
      - "* inside double quotation marks: '\"beg*\"'"
      - "%"
      - "_"
    answer: 0
    why: "A star, and the term is in double quotation marks."
  - q: "Which function can use NEAR, FORMSOF and a prefix wildcard?"
    options:
      - "CONTAINS (and CONTAINSTABLE)"
      - "FREETEXT (and FREETEXTTABLE)"
    answer: 0
    why: "FREETEXT takes plain words and does the forms and synonyms by itself."
---

# Full-Text Queries: CONTAINS and FREETEXT

## 1. Four functions, two pairs

You do not name the catalog or the index in a query. SQL Server
finds them.

```check
{
  "tag": "Predict",
  "q": "You want the 3 reviews that match the word 'sound' BEST, with the best one first. A condition in WHERE gives only true or false for each row. What more do you need from the function?",
  "options": [
    "Nothing. WHERE is sufficient",
    "A number for each row that says how good the match is, so that you can sort",
    "A second index"
  ],
  "answer": 1,
  "hints": ["True or false cannot be sorted from best to worst.", null, "The full-text index has what is necessary."],
  "why": "That number is RANK. Only the table functions, CONTAINSTABLE and FREETEXTTABLE, return it."
}
```

![A grid of four functions. CONTAINS: precise match, a condition in WHERE. CONTAINSTABLE: precise match, a table in FROM with KEY and RANK. FREETEXT: loose match on the meaning, a condition in WHERE. FREETEXTTABLE: loose match, a table in FROM. In the animation, CONTAINSTABLE gives three rows of KEY and RANK, and a join on the id and the KEY gives the full rows, sorted by RANK from high to low. RANK is 0 to 1000, and higher is better.](search-12-fulltext-functions.svg)

## 2. CONTAINS: the precise one

```sql
SELECT id, review
FROM dbo.Reviews
WHERE CONTAINS(review, 'sound');
```

The first argument: **one column**, a **list** `(col1, col2)`, or
**`*`** for all the columns of the full-text index.

The second argument is the search string. It is always in single
quotation marks.

| Need | Search string | Term |
|---|---|---|
| One word | `'sound'` | Simple |
| A phrase | `'"three star"'` | Simple. The phrase is in **double** quotation marks |
| One of two words | `'sound OR Mac'` | Boolean: `AND`, `OR`, `AND NOT` |
| Words that start with … | `'"beg*"'` | Prefix. **`*`**, in double quotation marks |
| Forms of a word | `'FORMSOF(INFLECTIONAL, work)'` | Generation |
| Synonyms from the thesaurus | `'FORMSOF(THESAURUS, car)'` | Thesaurus |
| A word near a word | `'NEAR((not, working), 3)'` | Proximity |
| … in this order | `'NEAR((not, working), 3, TRUE)'` | Proximity, ordered |

In `NEAR`, the number is the **maximum distance** in words between
the terms. `TRUE` means the terms must be in the given order. The
default is `FALSE`.

```check
{
  "tag": "Exam style",
  "q": "Which query finds reviews that have the exact phrase 'battery life'?",
  "options": [
    "WHERE CONTAINS(review, '\"battery life\"')",
    "WHERE CONTAINS(review, 'battery life')",
    "WHERE CONTAINS(review, 'battery* life*')"
  ],
  "answer": 0,
  "hints": [null, "Two words with no operator and no double quotation marks is a syntax error in CONTAINS.", "A prefix term must be in double quotation marks, and it finds 'batteries lifetime' too."],
  "why": "A phrase goes in double quotation marks, inside the single quotation marks."
}
```

```check
{
  "tag": "Exam style",
  "q": "A search must find the reviews where 'screen' and 'broken' are a maximum of 4 words apart, with 'screen' first. Which search string?",
  "options": [
    "'NEAR((screen, broken), 4, TRUE)'",
    "'NEAR((screen, broken), 4)'",
    "'screen AND broken'"
  ],
  "answer": 0,
  "hints": [null, "That accepts 'broken … screen' too. The default for the order is FALSE.", "AND finds the two words anywhere in the review."],
  "why": "NEAR((terms), maximum distance, TRUE for the order)."
}
```

```check
{
  "tag": "Exam style",
  "q": "A developer writes WHERE CONTAINS(review, 'deliver%') to find 'delivery' and 'delivered'. It finds nothing. What is the correct search string?",
  "options": [
    "'\"deliver*\"'",
    "'deliver_'",
    "'%deliver%'"
  ],
  "answer": 0,
  "hints": [null, "The underscore is a LIKE wildcard.", "The percent sign is a LIKE wildcard."],
  "why": "Full-text search uses * for a prefix, and the term must be in double quotation marks."
}
```

## 3. FREETEXT: the loose one

```sql
SELECT id, review
FROM dbo.Reviews
WHERE FREETEXT(review, 'price too high');
```

`FREETEXT` takes plain words. It divides them, finds the **forms**
of each word and its **synonyms** from the thesaurus, and matches
rows that have some of them. The result is wider and less precise.

In a `FREETEXT` search string you **cannot** use `FORMSOF`, `NEAR`,
a `*` wildcard or a weight.

```check
{
  "tag": "Exam style",
  "q": "Users type a free sentence in the search box, for example 'laptop gets hot when charging'. The query must match reviews with related word forms, and the developer does not want to build a search string with operators. Full-text search must be used. Which function?",
  "options": [
    "FREETEXT",
    "CONTAINS",
    "LIKE"
  ],
  "answer": 0,
  "hints": [null, "CONTAINS needs a precise search string with operators between the words.", "LIKE compares characters and uses no full-text index."],
  "why": "A free sentence, word forms, no operators: FREETEXT."
}
```

## 4. The table functions

```sql
SELECT r.id, r.review, ct.[RANK]
FROM dbo.Reviews AS r
INNER JOIN CONTAINSTABLE(dbo.Reviews, review, 'sound', 3) AS ct
        ON r.id = ct.[KEY]
ORDER BY ct.[RANK] DESC;
```

| Argument | Meaning |
|---|---|
| 1 | The **table** |
| 2 | The column, a list of columns, or `*` |
| 3 | The search string |
| 4 | Optional: the **maximum number of rows** (the best ones) |

`FREETEXTTABLE` has the same arguments and the same two columns.

Only `CONTAINSTABLE` can use a **weighted term**:

```sql
CONTAINSTABLE(dbo.Reviews, review,
    'ISABOUT(fast WEIGHT(0.8), cheap WEIGHT(0.2))')
```

A weight is from 0.0 to 1.0. A higher weight gives the word more
effect on the `RANK`.

```check
{
  "tag": "Exam style",
  "q": "Complete the join: FROM dbo.Reviews AS r INNER JOIN CONTAINSTABLE(dbo.Reviews, review, 'sound') AS ct ON r.id = ____",
  "options": [
    "ct.[KEY]",
    "ct.[RANK]",
    "ct.id"
  ],
  "answer": 0,
  "hints": [null, "RANK is the quality of the match, not an identifier.", "The function does not return your column names."],
  "why": "[KEY] has the value of the key index column of the matched row."
}
```

```check
{
  "tag": "Exam style",
  "q": "A query needs the 5 best matches for 'price too high' by meaning, with the best first. Which FROM clause and ORDER BY?",
  "options": [
    "FREETEXTTABLE(dbo.Reviews, review, 'price too high', 5) AS ft … ORDER BY ft.[RANK] DESC",
    "FREETEXTTABLE(dbo.Reviews, review, 'price too high', 5) AS ft … ORDER BY ft.[RANK]",
    "WHERE FREETEXT(review, 'price too high') ORDER BY RANK DESC"
  ],
  "answer": 0,
  "hints": [null, "Ascending puts the WORST match first. RANK is not a distance.", "FREETEXT is a condition. It gives no RANK column."],
  "why": "A table function for the rank, the fourth argument for the number of rows, and DESC because a higher rank is better."
}
```

## 5. In a real application

The search box of the ordering app, with full-text search only:

| Feature | Query |
|---|---|
| Find the product code `GS-4420` | `CONTAINS(SKU, '"GS-4420"')` |
| Suggestions while the customer types `sneak` | `CONTAINS(Name, '"sneak*"')` |
| Free sentence, best 10 first | `FREETEXTTABLE(dbo.Products, *, @text, 10)` and `ORDER BY [RANK] DESC` |
| Reviews that complain: "not" near "working" | `CONTAINS(review, 'NEAR((not, working), 3, TRUE)')` |

`FREETEXT` matches **word forms and listed synonyms**. It does not
understand a sentence in the way an embedding does. "Shoes for the
gym" does not find "indoor training sneaker" with `FREETEXT`. For
that you need vector search.

```check
{
  "tag": "Exam style",
  "q": "A search for 'trainer' must find products that say 'sneaker'. No word list of synonyms exists, and the team will not maintain one. Which search?",
  "options": [
    "FREETEXT, because it matches meaning",
    "Vector search with embeddings",
    "CONTAINS with a prefix term"
  ],
  "answer": 1,
  "hints": ["FREETEXT gets its synonyms from the thesaurus, which is a list that someone maintains.", null, "'sneaker' does not start with 'trainer'."],
  "why": "Full-text 'meaning' is word forms plus a thesaurus list. A model that knows that the two words are similar is vector search."
}
```

> [!WARNING]
> **Exam traps**
>
> - **CONTAINS** = precise. **FREETEXT** = loose (forms + synonyms).
> - **…TABLE** = in **`FROM`**, returns **`[KEY]`** and
>   **`[RANK]`**. Join **`ON table.key = ct.[KEY]`**.
> - **`RANK`**: 0 to 1000, **higher is better**: `ORDER BY [RANK]
>   DESC`. A vector distance: lower is better.
> - Fourth argument of a table function = **top N**.
> - Phrase: **`'"three star"'`**. Prefix: **`'"beg*"'`**. The
>   wildcard is **`*`**, not `%`.
> - **`FORMSOF(INFLECTIONAL, word)`**, **`FORMSOF(THESAURUS, word)`**.
> - **`NEAR((a, b), distance, TRUE)`**. `TRUE` = in this order.
> - **`ISABOUT(word WEIGHT(0.8), …)`**: only with **CONTAINSTABLE**.
> - FREETEXT: **no** `NEAR`, `FORMSOF`, `*` or weight.
> - Columns: one, a list in parentheses, or **`*`**.

Next: [Hybrid search with reciprocal rank fusion](/learn/intelligent-search/hybrid-search-with-rrf).

## Key takeaways

- Two questions select the function: precise or loose, condition or
  table.
- The search string has its own small language, inside single
  quotation marks.
- The table functions give KEY and RANK. Join and sort.
- Full-text "meaning" is not AI meaning.
