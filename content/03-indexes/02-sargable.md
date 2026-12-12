---
title: "SARGable: which conditions can use an index"
lede: An index is there, but not each WHERE condition can use it. A condition that can use an index is SARGable. This lesson shows how to see the difference, and how to rewrite a condition that cannot.
quiz:
  - q: "What does SARGable mean?"
    options:
      - The table has an index
      - The condition is written in a form that lets the engine seek in an index
      - The query has no WHERE clause
    answer: 1
    why: SARG is Search ARGument. SARGable is a property of a condition, not of a table or an index.
  - q: "The Name column has an index. Which condition is SARGable?"
    options:
      - "WHERE Name LIKE '%son'"
      - "WHERE Name LIKE 'A%'"
      - "WHERE UPPER(Name) = 'ALICE'"
    answer: 1
    why: The index is sorted from the first character. The names that start with A are one block. A pattern that starts with a wildcard, and a function on the column, cannot seek.
  - q: "Why is WHERE YEAR(DateTaken) = 2032 not SARGable?"
    options:
      - YEAR is not a permitted function in WHERE
      - The engine must calculate the year of each row before it can compare
      - An index cannot hold dates
    answer: 1
    why: The index is sorted by DateTaken, not by YEAR(DateTaken). The function hides the sort order, so the engine reads each entry.
  - q: "Which condition finds all of the year 2032, also rows with a time, and is SARGable?"
    options:
      - "WHERE DateTaken BETWEEN '20320101' AND '20321231'"
      - "WHERE YEAR(DateTaken) = 2032"
      - "WHERE DateTaken >= '20320101' AND DateTaken < '20330101'"
    answer: 2
    why: "'20321231' is midnight at the start of 31 December, so BETWEEN loses a row at 16:40 on that day. Less than the start of the next year gets all of them."
  - q: "How do you make WHERE Score + 1 = 50 SARGable?"
    options:
      - "WHERE Score = 49"
      - "WHERE 50 = Score + 1"
      - "WHERE (Score + 1) = (50)"
    answer: 0
    why: Move the work to the value. The column must be alone on its side of the operator. The other two options still calculate on the column.
  - q: "A table has 1 million rows. 20 have Name = 'Alice'. Why does the index not help WHERE Name <> 'Alice'?"
    options:
      - The engine cannot read an index for a not-equal condition
      - 999,980 rows pass. To read almost all the table, a scan is as good
      - The index has no entry for Alice
    answer: 1
    why: An index pays when it lets the engine skip most of the table. Here there is almost nothing to skip.
  - q: "Name BETWEEN 'D' AND 'G'. Is the name Gerald in the result?"
    options:
      - Yes, it starts with G
      - No. In sort order, Gerald is after G
      - It depends on the index
    answer: 1
    why: "BETWEEN includes the end value 'G' itself. 'Gerald' is longer, so it sorts after 'G' and is outside the range."
---

# SARGable: Which Conditions Can Use an Index

In [Why an index](/learn/indexes/why-an-index) you saw that an
index **can** help a `WHERE` clause. The note at the end said: it is not a
promise.

This lesson is that note. One idea only: the **form of the condition**
decides if the engine can use the index.

## The word

> **SARGable**: a condition is SARGable when the engine can use an index
> **seek** to find the rows that pass.

SARG is short for **S**earch **ARG**ument. You will see it written
*SARGable* and *sargable*. Say it as one word: "sar-ga-bul".

Be exact about what the word describes:

| Thing | Can it be SARGable? |
|---|---|
| A **condition** (`Name = 'Dina'`) | Yes. This is what the word is for. |
| A column, a table, an index | No. A column *has* an index. A condition *is* SARGable. |

A condition is also called a **predicate**. "A SARGable predicate" and "a
SARGable condition" are the same thing.

## The picture to keep

An index is a sorted list. A seek goes to **one place** in the list and
reads until the values stop matching.

So ask one question about each condition: **are the rows that pass one
small block of the sorted list?**

![The same sorted index on Name, three times. Name = 'Dina' is one entry. Name BETWEEN 'D' AND 'G' is four entries next to each other. Name <> 'Dina' is nine of the ten entries.](sarg-1-one-block.svg)

- `Name = 'Dina'`: one block. **Seek.**
- `Name BETWEEN 'D' AND 'G'`: one block. **Seek.**
- `Name <> 'Dina'`: almost all the list. The index gives nothing.

> [!NOTE]
> Look at Gerald in the middle panel. `BETWEEN 'D' AND 'G'` includes the
> value `'G'` itself. `'Gerald'` sorts **after** `'G'`, so it is outside.
> The range gets all the names that start with D, E and F, and the one
> name that is exactly `G`.

## The conditions that can seek

All of these give one block, or a small number of blocks.

| Condition | Example | The block |
|---|---|---|
| `=` | `Name = 'Alice'` | The entries for Alice |
| `>` `>=` `<` `<=` | `Score >= 80` | From 80 to the end |
| `BETWEEN` | `Name BETWEEN 'D' AND 'G'` | From D to G |
| `IN` | `Name IN ('Alice', 'Ben')` | Two small blocks |
| `IS NULL` | `Score IS NULL` | The NULL entries are together |
| `LIKE` with fixed text at the start | `Name LIKE 'A%'` | All the entries that start with A |

## The conditions that usually cannot

### 1. NOT: most of the table passes

`<>`, `NOT IN`, `NOT LIKE`.

A table has 1 million rows. 20 are for Alice. `Name <> 'Alice'` asks for
the other **999,980**. The index knows where the 20 are, but the engine
must read almost all the rows anyway. A scan is as good.

An index pays when it lets the engine **skip** most of the table. With
`NOT`, there is almost nothing to skip.

### 2. LIKE with a wildcard at the start

You saw this in [the LIKE lesson](/learn/foundations/like). Think of the
index of a book:

- Words that **start** with A: go to A. One block.
- Words that **end** with A, or have A in the middle: they are on each
  page of the index. You must read all of it.

| Pattern | Seek? |
|---|---|
| `LIKE 'A%'` | Yes |
| `LIKE '%a'` | No |
| `LIKE '%a%'` | No |

### 3. A function or a calculation on the column

This is the one that people write by accident. It is also the one you can
repair.

Add a `DateTaken` column to `school.Scores`, with an index on it. You want
the scores of the year 2032.

![Left: with YEAR(DateTaken) = 2032 the engine calculates the year of each of the 8 index entries. Right: with a range on DateTaken, the 3 entries of 2032 are one block and the engine seeks to them.](sarg-2-function-on-column.svg)

The index is sorted by `DateTaken`. It is **not** sorted by
`YEAR(DateTaken)`. When you put the column inside a function, the engine
cannot use the sort order. It must calculate the function for each row and
then compare.

Press play.

```flow
{
  "title": "Animation: a function on the column",
  "counter": { "label": "Index entries read", "expected": 8 },
  "actors": [
    { "id": "q", "label": "WHERE YEAR(DateTaken) = 2032", "icon": "user" },
    { "id": "i", "label": "Index on DateTaken: 8 entries", "icon": "log" },
    { "id": "r", "label": "Result", "icon": "database" }
  ],
  "steps": [
    { "title": "The engine wants the year 2032.", "text": "But the index has dates, not years.", "focus": "q", "count": 0 },
    { "title": "It takes the first entry and calculates YEAR.", "text": "2031-03-14 gives 2031. Not equal. Next entry.", "from": "q", "to": "i", "label": "YEAR( ) = 2032?", "count": 1,
      "status": { "i": { "text": "1 read · 0 match", "tone": "bad" } } },
    { "title": "It does this for each entry.", "text": "It cannot stop early. It does not know that the results of YEAR are in order.", "from": "q", "to": "i", "label": "YEAR( ) = 2032?", "count": 8,
      "status": { "i": { "text": "8 read · 3 match", "tone": "bad" } } },
    { "title": "3 rows go to the result.", "text": "The answer is correct. But it was a scan: 8 entries read for 3 rows.", "from": "i", "to": "r", "label": "3 rows",
      "status": { "r": { "text": "3 rows · 8 read", "tone": "warn" } } }
  ]
}
```

Now the same question, with the column alone.

```flow
{
  "title": "Animation: the column alone",
  "counter": { "label": "Index entries read", "expected": 3 },
  "actors": [
    { "id": "q", "label": "DateTaken >= '20320101' AND < '20330101'", "icon": "user" },
    { "id": "i", "label": "Index on DateTaken: 8 entries", "icon": "log" },
    { "id": "r", "label": "Result", "icon": "database" }
  ],
  "steps": [
    { "title": "The engine wants the dates from 1 January 2032.", "text": "The index is sorted by date. This is a place in the list.", "focus": "q", "count": 0 },
    { "title": "It seeks to the first entry of 2032.", "text": "It does not read the entries of 2031.", "from": "q", "to": "i", "label": "seek to 20320101", "count": 1,
      "status": { "i": { "text": "at 2032-01-01", "tone": "ok" } } },
    { "title": "It reads until it sees 1 January 2033. Then it stops.", "text": "The entries after that are not read.", "from": "q", "to": "i", "label": "read the block", "count": 3,
      "status": { "i": { "text": "3 read · 3 match", "tone": "ok" } } },
    { "title": "3 rows go to the result.", "text": "The same rows. No entry was read for nothing.", "from": "i", "to": "r", "label": "3 rows",
      "status": { "r": { "text": "3 rows · 3 read", "tone": "ok" } } }
  ]
}
```

> [!IMPORTANT]
> Use `<` the start of the **next** year, not `<=` the last day of this
> year. `'20321231'` is midnight at the start of 31 December. A score taken
> at 16:40 on that day is after it, and `<=` loses the row. This is the
> rule from [WHERE with dates](/learn/foundations/where-with-dates).

## The repair: move the work to the value

A calculation is the same problem as a function. `Score + 1 = 50` makes
the engine add 1 to the score of each row.

![Two rewrites. Score + 1 = 50 becomes Score = 49. YEAR(DateTaken) = 2032 becomes a range on DateTaken. The work moves from the column to the value.](sarg-3-move-the-work.svg)

| Not SARGable | SARGable |
|---|---|
| `WHERE Score + 1 = 50` | `WHERE Score = 49` |
| `WHERE YEAR(DateTaken) = 2032` | `WHERE DateTaken >= '20320101' AND DateTaken < '20330101'` |
| `WHERE LEFT(Name, 1) = 'A'` | `WHERE Name LIKE 'A%'` |

The rule is about the **column side** only. A function on the **value**
side is no problem, because the engine calculates it one time:

```sql
WHERE DateTaken >= DATEADD(DAY, -7, GETDATE())   -- SARGable
```

> [!NOTE]
> SARGable means the engine **can** seek. It does not mean it will. The
> engine also looks at how many rows pass. If a SARGable condition passes
> half the table, a scan can be the better plan.

## Key takeaways

- **SARGable** is a property of a **condition** (a predicate): the engine
  can use an index seek for it. SARG = Search ARGument.
- The test: are the rows that pass **one small block** of the sorted
  index?
- SARGable: `=`, `>`, `>=`, `<`, `<=`, `BETWEEN`, `IN`, `IS NULL`, and
  `LIKE 'text%'`.
- Usually not: `<>`, `NOT IN`, `NOT LIKE`. Most of the table passes, so
  there is nothing to skip.
- Not SARGable: `LIKE '%text'` and `LIKE '%text%'`.
- Not SARGable: a **function or a calculation on the column**. The engine
  must calculate it for each row.
- The repair: keep the column **alone** on its side of the operator, and
  do the work on the value.
- For a full year, use `>=` the start of the year and `<` the start of the
  next year.
