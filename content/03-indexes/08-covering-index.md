---
title: "Covering index: INCLUDE"
lede: An index finds the rows, but the query wants a column that the index does not have. So the engine goes to the table for each row. INCLUDE puts that column in the index, and the trip to the table goes away.
quiz:
  - q: "What is a covering index?"
    options:
      - An index on all the columns of the table
      - An index that has all the columns that one query needs, so the table is not read
      - A clustered index
    answer: 1
    why: Covering is about a query. The same index can cover one query and not a different one.
  - q: "The index key is (PupilID, Subject). The query is SELECT Score … WHERE PupilID = 1 AND Subject = 'Maths'. What does the engine do for the Score?"
    options:
      - It reads the Score from the index
      - It does a lookup. For each entry, it goes to the table
      - It returns NULL
    answer: 1
    why: Score is not in the index. The entry has the clustered key, and the engine uses it to get the row from the table.
  - q: "What is the difference between a key column and an included column?"
    options:
      - The index is sorted by key columns. Included columns are only stored at the leaf level
      - Included columns are faster to search
      - There is none
    answer: 0
    why: Key columns are for finding. Included columns are carried with the entry and are not used to seek or to sort.
  - q: "The query only shows the Score. It does not filter or sort by it. Where do you put Score?"
    options:
      - As the first key column
      - As the last key column
      - In INCLUDE
    answer: 2
    why: A key column makes all the levels of the index larger and must be kept in sort order. INCLUDE stores it at the leaf level only.
  - q: "Does the order of the columns in INCLUDE change the performance?"
    options:
      - Yes. The first one is the fastest
      - No. Included columns are not sorted
      - Only for dates
    answer: 1
    why: The order of key columns is the sort order. Included columns have no order that the engine uses.
  - q: "Score is an included column of an index. You run ALTER TABLE … DROP COLUMN Score. What is the result?"
    options:
      - The column and the index are dropped
      - The statement fails. You must drop the index first
      - The column is dropped and the index stays
    answer: 1
    why: The index depends on the column. The same rule stops most changes of its data type.
  - q: "What is the cost of many included columns?"
    options:
      - There is none
      - Queries cannot use the index
      - A larger index, and each write to those columns must also update the index
    answer: 2
    why: Each included column is one more copy of data. The index gets wider, so fewer entries go on a page.
---

# Covering Index: INCLUDE

[Inside an index](/learn/indexes/inside-an-index) ended with a step called
the **lookup**: the index gave the entry, and the engine went to the table
for a column that the index did not have. That lesson said a later lesson
shows how to remove it. This is the lesson.

## The query, with one more column

The query from
[Key column order](/learn/indexes/key-column-order), and now it shows the
`Score`:

```sql
SELECT PupilID, Subject, DateTaken, Score
FROM school.Scores
WHERE PupilID = 1
  AND Subject = 'Maths'
ORDER BY DateTaken DESC;
```

The index from that lesson:

```sql
CREATE NONCLUSTERED INDEX IX_Scores_PupilID_Subject_DateTaken
ON school.Scores (PupilID, Subject, DateTaken DESC);
```

What is in one leaf entry of this index?

| In the entry | Why |
|---|---|
| `PupilID`, `Subject`, `DateTaken` | The key columns. |
| `ScoreID` | The clustered key. The pointer to the row. |
| `Score` | **Not there.** |

## The lookup

Press play.

```flow
{
  "title": "Animation: the index does not have the Score",
  "counter": { "label": "Lookups into the table", "expected": 0 },
  "actors": [
    { "id": "q", "label": "The query", "icon": "user" },
    { "id": "i", "label": "The index", "icon": "log" },
    { "id": "t", "label": "The table", "icon": "database" }
  ],
  "steps": [
    { "title": "The engine seeks to pupil 1, Maths.", "text": "A small number of pages. It finds 3 entries, in date order.", "from": "q", "to": "i", "label": "seek", "count": 0,
      "status": { "i": { "text": "3 entries", "tone": "ok" } } },
    { "title": "The query wants the Score. The entry does not have it.", "text": "The entry has ScoreID 14. That is the way to the row.", "focus": "i",
      "status": { "i": { "text": "no Score", "tone": "warn" } } },
    { "title": "Lookup 1: the engine goes to the table for ScoreID 14.", "text": "A seek in the clustered index. Some pages more.", "from": "i", "to": "t", "label": "ScoreID 14", "count": 1,
      "status": { "t": { "text": "Score 88", "tone": "info" } } },
    { "title": "Lookup 2: ScoreID 9.", "from": "i", "to": "t", "label": "ScoreID 9", "count": 2,
      "status": { "t": { "text": "Score 71", "tone": "info" } } },
    { "title": "Lookup 3: ScoreID 3.", "from": "i", "to": "t", "label": "ScoreID 3", "count": 3,
      "status": { "t": { "text": "Score 64", "tone": "info" } } },
    { "title": "3 rows, 3 trips to the table.", "text": "With 1,000 rows it is 1,000 trips, each to a different page.", "focus": "t",
      "status": { "t": { "text": "3 lookups", "tone": "bad" } } }
  ]
}
```

> **Lookup**: the engine has an index entry, and goes to the table to get
> the columns that the index does not have. One lookup for each row.

For 3 rows, this is nothing. For many rows it is the expensive part of
the query. If there are too many, the engine can decide that a scan of
the table is cheaper, and it does not use your index.

## Idea 1: add Score to the key

```sql
ON school.Scores (PupilID, Subject, DateTaken DESC, Score)
```

It works. The `Score` is in the entry now. But `Score` is a **key
column**, and the query does not find rows by the score or sort by it.
You pay for a key column and get nothing for it:

- A key column is in **all the levels** of the index, not only in the
  leaf pages.
- The index must be kept in the sort order of the score too.
- It counts for the limits of 32 key columns and 1,700 bytes.

## Idea 2: INCLUDE

```sql
CREATE NONCLUSTERED INDEX IX_Scores_PupilID_Subject_DateTaken
ON school.Scores (PupilID, Subject, DateTaken DESC)
INCLUDE (Score);
```

> **Included column**: a column that is stored in the leaf entries of the
> index, but is not part of the key. The index is not sorted by it.

![Left: the index without Score. For each of the 3 entries, the engine goes to the table. Right: the index with INCLUDE (Score). The score is in the leaf entry and the table is not read.](cover-1-lookup-or-not.svg)

Now the engine has all four columns in the index. It does not read the
table.

> **Covering index**: an index that has all the columns that a query
> needs. The index **covers** the query.

"Covering" is a word about an index **and a query**. This index covers
this query. Add `Comment` to the `SELECT` and the same index does not
cover it.

## Three kinds of column

![A leaf page of the index. Each entry has key columns, the clustered key, and an included column. The upper levels have the key columns only.](cover-2-three-kinds.svg)

| | Key column | Included column |
|---|---|---|
| Where it is | All the levels | The leaf level only |
| Sorted | Yes | No |
| The engine can seek on it | Yes | No |
| Order in the definition | Important | Not important |
| Limit | 32 columns, 1,700 bytes | Not part of those limits |
| Use it for | `JOIN`, `WHERE`, `ORDER BY`, `GROUP BY`, `MIN`/`MAX` | Columns that the query only shows |

Almost all data types can be included. The exceptions are the old types
`text`, `ntext` and `image`.

## One index for two queries

A second query. It also shows `MaxScore`, a column with the highest
score that was possible in that test:

```sql
SELECT PupilID, Subject, DateTaken, Score, MaxScore
FROM school.Scores
WHERE PupilID = 1
  AND Subject = 'Maths';
```

By itself, it wants `(PupilID, Subject) INCLUDE (DateTaken, Score,
MaxScore)`. Now you have two indexes that start with the same two
columns. Each insert pays for the two of them.

Put them together:

```sql
CREATE NONCLUSTERED INDEX IX_Scores_PupilID_Subject_DateTaken
ON school.Scores (PupilID, Subject, DateTaken DESC)
INCLUDE (Score, MaxScore);
```

| Query | Covered? | Why |
|---|---|---|
| The first one, with `ORDER BY DateTaken DESC` | Yes | Seek on two columns, the block is in date order, `Score` is included. |
| The second one, with `MaxScore` | Yes | Seek on two columns. `DateTaken` is a key column, so it is in the entry. `Score` and `MaxScore` are included. |

`DateTaken` is not in the `INCLUDE` list. It is in the key, so it is in
each entry already.

## The cost

An included column is a **copy**. The score is in the table and in the
index.

- The index is wider, so fewer entries go on a page, so it has more
  pages.
- Each `UPDATE` of the score must change the table and the index.
- If you include all the columns, the index is the table a second time.
  [Lesson 1](/learn/indexes/why-an-index) said why that is wrong.

Cover the queries that run often. Not each query.

## A rule that surprises people later

The index depends on its columns. So for a column that is in an index, as
a key or as an included column:

| Change to the column | Permitted? |
|---|---|
| `DROP COLUMN` | **No.** Drop the index first. |
| Change the data type | **No.** Drop the index first. |
| Change `NULL` to `NOT NULL`, or the opposite | Yes |
| Make a `VARCHAR`, `NVARCHAR` or `VARBINARY` longer, for example `VARCHAR(10)` to `VARCHAR(20)` | Yes |

## Key takeaways

- A **lookup** is a trip from an index entry to the table, for a column
  that the index does not have. One for each row.
- **`INCLUDE (column)`** stores the column in the leaf entries. The
  index is not sorted by it.
- An index that has all the columns of a query **covers** the query. The
  table is not read.
- **Key columns**: for finding and for order. In all the levels. Their
  order is important.
- **Included columns**: for the columns that the query only shows. Leaf
  level only. Their order is not important, and they are not part of the
  limits of 32 columns and 1,700 bytes.
- The **clustered key** and the **key columns** are in each entry. Do not
  include them again.
- Each included column makes the index larger and the writes slower.
- You cannot drop a column that is in an index, or change its type. You
  can change its nullability and make a `VARCHAR` longer.
