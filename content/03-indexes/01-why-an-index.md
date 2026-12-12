---
title: "Why an index"
lede: An index is a small sorted list that tells the engine where the rows are. It makes reads faster and writes slower. This lesson shows the two sides, before any syntax.
quiz:
  - q: "What is a table scan?"
    options:
      - The engine uses an index to go to the rows it needs
      - The engine reads all the rows of the table to find some of them
      - The engine sorts the table
    answer: 1
    why: A scan reads everything. A seek goes to the rows. The cost of a scan depends on the size of the table, not on the size of the result.
  - q: "A table has 200 rows. Will an index make its queries much faster?"
    options:
      - Yes, an index always helps
      - Usually not. A scan of a small table is fast already
      - Only for INSERT statements
    answer: 1
    why: An index pays when the table is large. On a small table, the engine can read all the rows in almost no time.
  - q: "Which of these does an index NOT make faster?"
    options:
      - A JOIN on the indexed column
      - A WHERE clause on the indexed column
      - An INSERT into the table
    answer: 2
    why: An insert must write the row and add an entry to each index. INSERT, UPDATE and DELETE become slower with each index.
  - q: "When does an index help an ORDER BY clause?"
    options:
      - Always
      - When the index has the same sort order as the ORDER BY clause
      - Never. An index is only for WHERE
    answer: 1
    why: The index is sorted already. If its order is the order you ask for, the engine reads it and does no sort step.
  - q: "Why not put all the columns of the table in one index?"
    options:
      - It is not permitted
      - The index becomes as large as the table, so it is not a shortcut
      - It makes the SELECT clause fail
    answer: 1
    why: A book index does not list each word. An index is useful because it is small and selective.
  - q: "A table has 12 indexes. 100,000 rows are inserted each night. What is the effect of the indexes?"
    options:
      - The insert is faster
      - No effect. Indexes are only used by SELECT
      - The insert is slower. Each row is also added to the 12 indexes
    answer: 2
    why: "Each index must stay correct. One new row is 13 writes, the table and the 12 indexes."
---

# Why an Index

You saw an index one time before. In
[the WHERE lesson](/learn/foundations/where), `ProductID = 710` was a
**seek**: the engine followed a map to one page. `Color = 'White'` was a
**scan**: the engine read all the rows.

This section is about that map. This first lesson has no syntax. It answers
two questions: *why do we want an index*, and *why not have a hundred of
them*.

## Two small tables

A school has pupils. Each pupil has scores.

| `school.Pupils` | | | `school.Scores` | | | |
|---|---|---|---|---|---|---|
| **PupilID** | **Name** | | **ScoreID** | **PupilID** | **Subject** | **Score** |
| 1 | Asha | | 1 | 3 | Maths | 71 |
| 2 | Ben | | 2 | 1 | Maths | 88 |
| 3 | Chen | | 3 | 4 | Art | 64 |
| 4 | Dina | | 4 | 2 | Maths | 59 |
| | | | 5 | 1 | Art | 92 |
| | | | … | … | … | … |

`Scores` has 8 rows. Look at its `PupilID` column: 3, 1, 4, 2, 1 … The rows
are **not in the order of the pupil**. They are in the order in which the
scores were written.

> [!NOTE]
> These tables are not in your `dp-800` database. They are small so that you
> can count the rows. With 4 and 8 rows, an index does nothing useful: the
> engine reads 8 rows in no time. Think of the same tables with **millions of
> rows**. That is where an index is important.

## The question: each pupil with their scores

```sql
SELECT p.Name, s.Subject, s.Score
FROM school.Pupils AS p
JOIN school.Scores AS s ON s.PupilID = p.PupilID;
```

A **join** puts the rows of two tables together. The `ON` part says which
rows go together: a score goes with the pupil that has the same `PupilID`.
Joins have their own lessons later. Here you need only that sentence.

The simplest way to do the work: take one pupil, find their scores, take the
next pupil.

## Without an index

*Find their scores* is the hard part. The engine has pupil 1. Where in
`Scores` are the rows of pupil 1? It does not know. So it reads all of them.

![The engine has pupil 1. It reads all 8 rows of the Scores table and tests each one. 2 match. It does the same for each pupil: 32 rows read.](index-1-no-index.svg)

Press play.

```flow
{
  "title": "Animation 1: no index",
  "counter": { "label": "Rows of Scores read", "expected": 32 },
  "actors": [
    { "id": "p", "label": "Pupils: 4 rows", "icon": "user" },
    { "id": "s", "label": "Scores: 8 rows", "icon": "database" },
    { "id": "r", "label": "Result", "icon": "log" }
  ],
  "steps": [
    { "title": "The engine takes pupil 1.", "text": "It needs the scores of pupil 1.", "focus": "p", "count": 0,
      "status": { "p": { "text": "Pupil 1: Asha", "tone": "info" } } },
    { "title": "It reads all 8 rows of Scores.", "text": "For each row it asks: is PupilID 1? This is a table scan.", "from": "p", "to": "s", "label": "PupilID = 1?", "count": 8,
      "status": { "s": { "text": "8 read · 2 match", "tone": "bad" } } },
    { "title": "2 rows go to the result.", "text": "The other 6 were read for nothing.", "from": "s", "to": "r", "label": "2 rows",
      "status": { "r": { "text": "2 rows", "tone": "info" } } },
    { "title": "Pupil 2. The engine starts at the top again.", "text": "It learned nothing from the first scan.", "from": "p", "to": "s", "label": "PupilID = 2?", "count": 16,
      "status": { "p": { "text": "Pupil 2: Ben", "tone": "info" }, "s": { "text": "8 read · 2 match", "tone": "bad" }, "r": { "text": "4 rows", "tone": "info" } } },
    { "title": "Pupil 3. All 8 rows again.", "from": "p", "to": "s", "label": "PupilID = 3?", "count": 24,
      "status": { "p": { "text": "Pupil 3: Chen", "tone": "info" }, "r": { "text": "6 rows", "tone": "info" } } },
    { "title": "Pupil 4. All 8 rows again.", "from": "p", "to": "s", "label": "PupilID = 4?", "count": 32,
      "status": { "p": { "text": "Pupil 4: Dina", "tone": "info" }, "r": { "text": "8 rows", "tone": "info" } } },
    { "title": "The result has 8 rows. The engine read 32.", "text": "4 pupils × 8 scores. With 1 million pupils and 5 million scores, the same sum is 5 million million.", "focus": "r",
      "status": { "r": { "text": "8 rows · 32 read", "tone": "warn" } } }
  ]
}
```

> **Table scan**: the engine reads **all the rows** of a table to find some
> of them.

The cost of a scan depends on the size of the **table**. The size of the
answer does not change it: 2 rows wanted, 8 rows read.

## With an index

Now give the engine a list. The list has one column of the table,
`PupilID`, **sorted**, and for each value it says where the row is.

![The index on PupilID is a small sorted list. The two entries for pupil 1 are together at the top and point to rows 2 and 5. The engine reads those 2 rows only.](index-2-sorted-list.svg)

That list is the index. Two things make it useful:

- **It is sorted.** All the 1s are together. The engine can go to them
  directly, and when it sees a 2, it stops.
- **It is small.** It has one column, not the full row.

Press play. Same question, same tables.

```flow
{
  "title": "Animation 2: with an index on Scores.PupilID",
  "counter": { "label": "Rows of Scores read", "expected": 8 },
  "actors": [
    { "id": "p", "label": "Pupils: 4 rows", "icon": "user" },
    { "id": "i", "label": "Index on PupilID", "icon": "log" },
    { "id": "s", "label": "Scores: 8 rows", "icon": "database" },
    { "id": "r", "label": "Result", "icon": "log" }
  ],
  "steps": [
    { "title": "The engine takes pupil 1.", "focus": "p", "count": 0,
      "status": { "p": { "text": "Pupil 1: Asha", "tone": "info" } } },
    { "title": "It asks the index, not the table.", "text": "The index is sorted. The entries for 1 are together.", "from": "p", "to": "i", "label": "where is 1?",
      "status": { "i": { "text": "1 → row 2, row 5", "tone": "ok" } } },
    { "title": "It reads only those 2 rows.", "text": "This is a seek. The other 6 rows are not read.", "from": "i", "to": "s", "label": "rows 2 and 5", "count": 2,
      "status": { "s": { "text": "2 read · 2 match", "tone": "ok" } } },
    { "title": "2 rows go to the result.", "from": "s", "to": "r", "label": "2 rows",
      "status": { "r": { "text": "2 rows", "tone": "info" } } },
    { "title": "Pupil 2: the index gives rows 4 and 7.", "from": "i", "to": "s", "label": "rows 4 and 7", "count": 4,
      "status": { "p": { "text": "Pupil 2: Ben", "tone": "info" }, "i": { "text": "2 → row 4, row 7", "tone": "ok" }, "r": { "text": "4 rows", "tone": "info" } } },
    { "title": "Pupil 3: rows 1 and 8.", "from": "i", "to": "s", "label": "rows 1 and 8", "count": 6,
      "status": { "p": { "text": "Pupil 3: Chen", "tone": "info" }, "i": { "text": "3 → row 1, row 8", "tone": "ok" }, "r": { "text": "6 rows", "tone": "info" } } },
    { "title": "Pupil 4: rows 3 and 6.", "from": "i", "to": "s", "label": "rows 3 and 6", "count": 8,
      "status": { "p": { "text": "Pupil 4: Dina", "tone": "info" }, "i": { "text": "4 → row 3, row 6", "tone": "ok" }, "r": { "text": "8 rows", "tone": "info" } } },
    { "title": "The result has 8 rows. The engine read 8.", "text": "No row was read for nothing. With millions of rows, this is the difference between seconds and hours.", "focus": "r",
      "status": { "r": { "text": "8 rows · 8 read", "tone": "ok" } } }
  ]
}
```

> **Seek**: the engine uses an index to **go to the rows it needs**.

| | Table scan | Seek |
|---|---|---|
| Reads | All the rows | The rows it needs |
| Needs an index | No | Yes |
| Cost depends on | The size of the table | The size of the answer |
| In this example | 32 rows | 8 rows |

## It is the index of a book

You want the page about *deadlocks* in a 900-page book.

- **Scan**: read from page 1 until you find it.
- **Seek**: open the index at the back. It is sorted by letter. Go to D,
  read "deadlocks: 412", open page 412.

A database index is the same thing: a sorted list of values, and for each
value, where to find it.

## Where an index can help

The join was one example. There are five places in a query where an index
on the right column can help.

![One query with five parts marked: the JOIN, the WHERE clause, the GROUP BY clause, the ORDER BY clause, and the MAX function. For each, the reason an index helps.](index-3-where-it-helps.svg)

| Where the column is | Why the index helps |
|---|---|
| In a `JOIN` | The engine finds the matching rows of the other table without a scan. |
| In the `WHERE` clause | The engine goes to the rows that pass. It does not test each row. |
| In the `GROUP BY` clause | The index is sorted, so the rows of one group are next to each other. You saw this in [GROUP BY](/learn/foundations/group-by): the sorted way needs only one open group. |
| In the `ORDER BY` clause | The rows are in order already. No sort step. **Only if the index has the same sort order as the clause.** |
| In `MIN` or `MAX` | In a sorted list, the smallest value is the first entry and the largest is the last. |

All five have the same reason. An index helps when the engine must **find**
rows, or needs them **in order**.

The column list of the `SELECT` clause is not one of the five. A column
that the query only shows does not need to be found.

> [!NOTE]
> An index **can** help. It is not a promise. Some queries get no benefit
> from an index, and the engine will not use it. The next lessons show which
> queries can use one.

## Why not index everything

If an index is so good, there are two ideas that come to mind. The two of
them are wrong.

### Idea 1: one index with all the columns

Then the index is as large as the table. It is the table, written one more
time. You get nothing.

Think about the book again. Its index has *deadlocks* and *isolation
level*. It does not have the word *and* with all the pages where it occurs.
An index is useful because it is **selective**: a small number of entries
that people look for.

### Idea 2: many indexes, one for each query

Then each query has its index. Reads are fast. But look at what one
`INSERT` must do.

![One INSERT adds one row. The engine writes the row to the table, and then adds an entry to each of the five indexes. Six writes for one row.](index-4-the-cost.svg)

An index is a list **about** the rows. When a row is added, changed or
removed, each list must be made correct. So each index makes `INSERT`,
`UPDATE` and `DELETE` slower.

Put 100,000 new rows into a table with five indexes: the engine does
600,000 writes, not 100,000.

> [!IMPORTANT]
> An index makes **reads faster** and **writes slower**. That is the trade.
> A good set of indexes is small: the indexes that the important queries
> use, and no more.

## Key takeaways

- An **index** is a small sorted list of the values of a column, with the
  place of each row. It is the index at the back of a book.
- Without it, the engine does a **table scan**: it reads all the rows to
  find some of them. With it, the engine can **seek**: go to the rows it
  needs.
- A scan costs the size of the table. A seek costs the size of the answer.
- An index can help a column in a **`JOIN`**, in **`WHERE`**, in
  **`GROUP BY`**, in **`ORDER BY`** (if the sort order is the same), and in
  **`MIN` / `MAX`**.
- On a **small table**, an index gives no real benefit.
- An index with all the columns is a copy of the table. Be selective.
- Each index makes **`INSERT`, `UPDATE` and `DELETE` slower**, because each
  index must be updated.
- An index does not help each query. Which queries it helps is the next
  lesson.
