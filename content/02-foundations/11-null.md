---
title: "NULL: the value that is not known"
lede: NULL does not mean empty, and it does not mean zero. It means nobody knows. So a test on it has a third answer, not true and not false, and WHERE keeps only the rows where the answer is true.
quiz:
  - q: What does NULL in the Color column mean?
    options:
      - The product has no colour
      - The colour is not known
      - The colour is an empty text
    answer: 1
    why: NULL is missing data. The product probably has a colour. The database does not know which one.
  - q: 295 products. 4 are white. 50 have NULL as colour. How many rows does WHERE Color <> 'White' return?
    options:
      - 291
      - 241
      - 245
    answer: 1
    why: "For the 50 NULL rows, the test is not true and not false. It is unknown, and WHERE drops them. 295 - 4 - 50 = 241."
  - q: "WHERE Color = NULL. What comes back?"
    options:
      - The 50 rows with NULL
      - No rows
      - An error
    answer: 1
    why: A comparison with NULL is always unknown, for every row. Write WHERE Color IS NULL.
  - q: "TRUE OR UNKNOWN. What is the result?"
    options:
      - TRUE
      - UNKNOWN
      - FALSE
    answer: 0
    why: One true side is enough for OR. It does not matter what the unknown side is.
  - q: "WHERE Color NOT IN ('White', NULL). How many rows?"
    options:
      - 241
      - 291
      - None
    answer: 2
    why: "It means Color <> 'White' AND Color <> NULL. The second test is unknown for every row, and AND with an unknown can never be true."
  - q: What is the difference between '' and NULL for a middle name?
    options:
      - There is none
      - "'' says that the person has no middle name. NULL says that we do not know"
      - "'' is for numbers and NULL is for text"
    answer: 1
    why: An empty string is a known value. NULL is a missing value. They are different facts about the person.
---

# NULL: The Value That Is Not Known

Scroll through the colours of the products. Some rows show `NULL`.

It is not the word "NULL". It has no quotation marks. It is a mark that says:
**there is no value here, because nobody knows it.**

## Not empty. Not zero. Not known.

A form asks for a given name, a middle name and a family name.

![Three people in a form. One has a middle name. One said that he has none. One left before he was asked.](null-1-three-people.svg)

| The fact | You store | It is |
|---|---|---|
| The middle name is *Alexander* | `'Alexander'` | A known value |
| He said: "I have no middle name" | `''` | A known value: *none* |
| He left before you asked | `NULL` | **Not known** |

The second and the third row look the same on a screen. They are different
facts. For the third person, the name could be *Alexander*, or nothing, or
anything.

The same for numbers and dates: `NULL` is not `0`, and it is not a very old
date. A balance of `0` is a known balance. A balance of `NULL` is not known.

So a product with the colour `NULL` probably **has** a colour. The database
does not know which.

## The missing rows

```sql
WHERE Color =  'White'             --   4 rows
WHERE Color <> 'White'             -- 241 rows
```

4 + 241 = 245. The table has **295** rows. Where are the other 50?

They are the rows with `NULL`. Ask the question as a person would: *is an
unknown colour equal to white?* You cannot say yes. You cannot say no. The
only correct answer is **"I do not know"**.

The engine gives the same answer. A predicate in SQL has **three** possible
results, not two:

| Result | Meaning |
|---|---|
| **TRUE** | Yes |
| **FALSE** | No |
| **UNKNOWN** | Cannot say, because a `NULL` is in the test |

And the rule of `WHERE`: it keeps a row **only if the result is TRUE**.
UNKNOWN is dropped, the same as FALSE.

![All 295 rows, split into three parts by each test. WHERE keeps only the part that is true. The 50 unknown rows are never in the true part of a comparison.](null-2-three-answers.svg)

Press play.

```flow
{
  "title": "WHERE Color <> 'White', on three rows",
  "counter": { "label": "Rows kept", "expected": 1 },
  "actors": [
    { "id": "t", "label": "Three rows", "icon": "database" },
    { "id": "p", "label": "Test: Color <> 'White'", "icon": "server" },
    { "id": "r", "label": "Result", "icon": "user" }
  ],
  "steps": [
    { "title": "Row 1: the colour is Black.", "from": "t", "to": "p", "label": "Black", "count": 0 },
    { "title": "Black is not White. TRUE.", "text": "The row is kept.", "from": "p", "to": "r", "label": "TRUE", "count": 1,
      "status": { "p": { "text": "TRUE", "tone": "ok" }, "r": { "text": "Black", "tone": "ok" } } },
    { "title": "Row 2: the colour is White.", "text": "White is not different from White. FALSE. The row is dropped.", "from": "t", "to": "p", "label": "White", "lost": true,
      "status": { "p": { "text": "FALSE", "tone": "bad" } } },
    { "title": "Row 3: the colour is NULL.", "from": "t", "to": "p", "label": "NULL" },
    { "title": "Is an unknown colour different from White?", "text": "It could be white. It could be red. The engine cannot say. UNKNOWN.", "focus": "p",
      "status": { "p": { "text": "UNKNOWN", "tone": "warn" } } },
    { "title": "UNKNOWN is not TRUE. The row is dropped.", "text": "No error and no warning. The row is only not there.", "from": "p", "to": "r", "label": "UNKNOWN", "lost": true,
      "status": { "r": { "text": "Black", "tone": "ok" } } },
    { "title": "The same happens with = 'White'.", "text": "And with <, >, LIKE, IN and BETWEEN. A NULL row never passes a comparison.", "focus": "p",
      "status": { "p": { "text": "NULL: always UNKNOWN", "tone": "warn" } } }
  ]
}
```

## IS NULL: the only test that works

```sql
WHERE Color = NULL                 -- 0 rows. Always.
WHERE Color IS NULL                -- 50 rows
WHERE Color IS NOT NULL            -- 245 rows
```

`Color = NULL` asks: *is this colour equal to something that is not known?*
The answer is UNKNOWN for **every** row, also for the rows that are NULL. So
it returns nothing.

`IS NULL` is not a comparison. It asks a different question: *is the value
missing?* That question always has an answer: TRUE or FALSE.

Now the problem from the start. You want all the products that are not white:

```sql
WHERE Color <> 'White' OR Color IS NULL       -- 291 rows
```

## UNKNOWN with AND, OR and NOT

One idea gives you all the rules: **think of UNKNOWN as "could be TRUE, could
be FALSE", and see if it matters.**

![The results of AND and OR when one side is unknown. A false side decides an AND. A true side decides an OR.](null-3-and-or-unknown.svg)

| Expression | Result | Why |
|---|---|---|
| `TRUE OR UNKNOWN` | **TRUE** | One true side is enough. |
| `FALSE OR UNKNOWN` | UNKNOWN | It depends on the unknown side. |
| `FALSE AND UNKNOWN` | **FALSE** | One false side is enough. |
| `TRUE AND UNKNOWN` | UNKNOWN | It depends on the unknown side. |
| `NOT UNKNOWN` | UNKNOWN | The opposite of "do not know" is "do not know". |

The last row is the reason why `NOT (Color = 'White')` also loses the 50 rows.
`NOT` does not turn UNKNOWN into TRUE.

## The trap: NOT IN with a NULL in the list

```sql
WHERE Color NOT IN ('White', 'Black')         -- works
WHERE Color NOT IN ('White', NULL)            -- 0 rows
```

The second query returns **nothing**, also not the red products. Open it up:

```sql
WHERE Color <> 'White' AND Color <> NULL
--    TRUE for red     AND UNKNOWN          =  UNKNOWN
```

`Color <> NULL` is UNKNOWN for every row. `AND` with an UNKNOWN can be FALSE or
UNKNOWN, but never TRUE. So no row passes.

> [!WARNING]
> You will not type `NULL` in a list. The trap comes when the list is a
> **query**: `WHERE CustomerID NOT IN (SELECT CustomerID FROM Blocked)`. One
> row with a `NULL` in that table, and the full result is empty. No error.

## How the engine stores a NULL

A NULL is not a special number or a special text in the column. It is **one
bit**.

![A row on a page has a small block of bits, one for each column. A bit that is set means that the column has no value in this row.](null-4-the-bitmap.svg)

Each row has a **NULL bitmap**: one bit for each column. The bit says "this
column has a value" or "this column has none". For a NULL, the engine does not
look at the bytes of the column at all. It reads the bit, and the result of
the comparison is UNKNOWN.

Two things follow:

- An index on a column **has the NULL rows in it**, together at one end. So
  `WHERE Color IS NULL` can **seek**, the same as `= 'White'`.
- A function that replaces NULL hides the column from the index:
  `WHERE ISNULL(Color, '') = ''` must calculate for each row, so it scans.
  `WHERE Color IS NULL OR Color = ''` gives the same rows and can seek.

> [!NOTE]
> Not all of SQL treats NULL the same way. A **comparison** with NULL is
> UNKNOWN. But `DISTINCT` and `GROUP BY` put all NULLs into **one group**, as
> you saw in [the DISTINCT lesson](06-distinct.md). There, the question is
> not "are they equal?" but "do they go together?".

## In an app with an ORM

NULL in the database becomes `null` in JavaScript. The three-answer logic does
not come with it: in JavaScript, `null === null` is `true`. So the ORM has a
special form for the test.

```ts
this.repo.findBy({ color: IsNull() });           // WHERE Color IS NULL
this.repo.findBy({ color: Not(IsNull()) });      // WHERE Color IS NOT NULL
this.repo.findBy([{ color: Not('White') }, { color: IsNull() }]);   // the 291 rows
```

> [!WARNING]
> Be careful with a filter value that is `null` or `undefined`. In many
> versions of TypeORM, `findOneBy({ id: undefined })` does **not** mean "find
> nothing". The condition is left out, and you get the first row of the
> table: the account of some other user. Check a value before you put it in a
> `where`, and read the SQL in the log.

Three real cases where the 50 missing rows hurt:

- **A report.** "Products that are not discontinued" with
  `Status <> 'Discontinued'` loses each product where the status was never
  filled in. The total is too low, and nobody sees why.
- **An exclusion list.** `NOT IN (SELECT …)` with one NULL in the list returns
  nothing. The page is empty.
- **A design decision.** For each column, decide: can this be unknown? If not,
  make the column `NOT NULL` when you create the table. Then the engine
  refuses a missing value, and none of this lesson can happen for that column.

## Key takeaways

- `NULL` means **not known**. It is not `''`, not `0`, and not the text
  "NULL".
- A comparison with NULL is **UNKNOWN**: not TRUE and not FALSE.
- `WHERE` keeps a row only if the result is **TRUE**. A NULL row passes no
  comparison: not `=`, not `<>`, not `LIKE`, not `IN`.
- `= NULL` never works. Use **`IS NULL`** and **`IS NOT NULL`**.
- To get "all but white": `Color <> 'White' OR Color IS NULL`.
- `TRUE OR UNKNOWN` is TRUE. `FALSE AND UNKNOWN` is FALSE. All other mixes
  with UNKNOWN, and `NOT UNKNOWN`, are UNKNOWN.
- **`NOT IN` with a NULL in the list returns no rows.**
- The engine stores a NULL as one bit in the row. An index has the NULL rows,
  so `IS NULL` can seek.
- If a column must always have a value, make it `NOT NULL`.
