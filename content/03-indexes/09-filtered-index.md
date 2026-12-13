---
title: "Filtered index: an index on a part of the table"
lede: Some queries always ask for the same small part of a table. A filtered index has entries only for that part. It is smaller, cheaper to keep, and it is one WHERE clause more in the statement that you know.
quiz:
  - q: "What is a filtered index?"
    options:
      - An index that removes rows from the table
      - A nonclustered index with a WHERE clause. It has entries only for the rows that pass
      - An index that can be used by one user only
    answer: 1
    why: The filter is part of the index definition. Rows that do not pass the filter have no entry.
  - q: "A table has 10 million scores. 2,000 of them have DateRecorded IS NULL. You create an index WHERE DateRecorded IS NULL. About how many entries does it have?"
    options:
      - 10 million
      - 2,000
      - It depends on the queries
    answer: 1
    why: One entry for each row that passes the filter, and no more.
  - q: "A score gets a DateRecorded. What happens to its entry in the index WHERE DateRecorded IS NULL?"
    options:
      - It stays, with the new date
      - The engine removes it. The row does not pass the filter now
      - The UPDATE fails
    answer: 1
    why: The engine keeps the index correct. An update can put a row into a filtered index or take it out.
  - q: "The index has WHERE DateRecorded IS NULL. Which query can use it?"
    options:
      - "SELECT … WHERE DateRecorded IS NULL AND PupilID = 2"
      - "SELECT … WHERE PupilID = 2"
      - "SELECT … WHERE DateRecorded = '20320601'"
    answer: 0
    why: The engine can use the index only when the query cannot need a row that is not in the index. The other two can.
  - q: "When is a filtered index a good choice?"
    options:
      - When the queries ask for a small, known part of the table again and again
      - When the table has less than 100 rows
      - Always. It is better than a full index
    answer: 0
    why: The benefit comes from the size. If the filter passes most of the table, there is little to gain.
  - q: "Can a clustered index have a filter?"
    options:
      - Yes
      - No. A clustered index is the table, so it must have all the rows
      - Only on a heap
    answer: 1
    why: Only nonclustered indexes can be filtered.
---

# Filtered Index: an Index on a Part of the Table

The indexes until now had one entry for **each row** of the table. That
is not always what the queries need.

## The situation

A teacher writes a score into `school.Scores` when the test is done. The
office **records** it later, and sets the `DateRecorded` column. Until
then, the column is `NULL`.

| ScoreID | PupilID | Subject | Score | DateRecorded |
|---|---|---|---|---|
| 1 | 3 | Maths | 71 | 2032-05-21 |
| 4 | 2 | Maths | 59 | NULL |
| 5 | 1 | Art | 92 | 2032-06-03 |
| 7 | 2 | Art | 75 | NULL |

Each morning, the office runs this:

```sql
SELECT ScoreID, PupilID, Subject
FROM school.Scores
WHERE DateRecorded IS NULL;
```

"The scores that wait for us."

After some years the table has 10 million rows. The number that wait is
always small: some hundreds.

## The usual index

```sql
CREATE NONCLUSTERED INDEX IX_Scores_DateRecorded
ON school.Scores (DateRecorded);
```

`IS NULL` is [SARGable](/learn/indexes/sargable), so the query can seek.
The index works. But look at what it holds: **10 million entries**, to
find some hundreds. And each insert and each update of each score must
keep it correct.

## The same index, with a WHERE

```sql
CREATE NONCLUSTERED INDEX IX_Scores_NotRecorded
ON school.Scores (PupilID, Subject)
WHERE DateRecorded IS NULL;
```

> **Filtered index**: a nonclustered index with a `WHERE` clause. It has
> entries only for the rows that pass the filter.

![A table of ten scores, three of them with DateRecorded NULL. An index on all the rows has ten entries. A filtered index WHERE DateRecorded IS NULL has three.](filter-1-part-of-the-table.svg)

The key columns are `PupilID` and `Subject`, not `DateRecorded`. Why?
Each row in this index has `DateRecorded IS NULL`. To sort by a column
that has the same value in each entry gives nothing. The key columns are
free for something useful: the office wants the list by pupil and by
subject.

## What the engine does with it

```flow
{
  "title": "Animation: the life of one score",
  "counter": { "label": "Entries in the filtered index", "expected": 3 },
  "actors": [
    { "id": "u", "label": "Teacher and office", "icon": "user" },
    { "id": "t", "label": "The table", "icon": "database" },
    { "id": "f", "label": "Index WHERE DateRecorded IS NULL", "icon": "log" }
  ],
  "steps": [
    { "title": "The index has 3 entries. The table has millions of rows.", "focus": "f", "count": 3,
      "status": { "f": { "text": "3 entries", "tone": "info" } } },
    { "title": "The teacher inserts a new score. No date yet.", "from": "u", "to": "t", "label": "INSERT, DateRecorded NULL",
      "status": { "t": { "text": "new row", "tone": "info" } } },
    { "title": "The row passes the filter. The engine adds an entry.", "from": "t", "to": "f", "label": "add", "count": 4,
      "status": { "f": { "text": "4 entries", "tone": "warn" } } },
    { "title": "The office records the score.", "text": "UPDATE … SET DateRecorded = '20320622'.", "from": "u", "to": "t", "label": "UPDATE",
      "status": { "t": { "text": "has a date", "tone": "ok" } } },
    { "title": "The row does not pass the filter now. The engine removes the entry.", "from": "t", "to": "f", "label": "remove", "count": 3,
      "status": { "f": { "text": "3 entries", "tone": "ok" } } },
    { "title": "The index stays small, for all time.", "text": "Its size is the number of scores that wait, not the size of the table.", "focus": "f" }
  ]
}
```

| | Full index | Filtered index |
|---|---|---|
| Entries | One for each row: 10 million | One for each row that passes: some hundreds |
| Pages | Many | A few |
| A write to a row that does not pass the filter | Updates the index | Does not touch the index |
| The morning query | A seek | A read of a very small index |

## Which queries can use it

The engine uses a filtered index only when it is sure that the query does
not need a row that is not in the index.

| Query | Can use `IX_Scores_NotRecorded`? |
|---|---|
| `WHERE DateRecorded IS NULL` | Yes |
| `WHERE DateRecorded IS NULL AND PupilID = 2` | Yes, and it seeks on `PupilID` |
| `WHERE PupilID = 2` | No. Scores with a date are not in the index. |
| `WHERE DateRecorded = '20320601'` | No |

> [!WARNING]
> A filtered index helps only the queries that have its filter. For all
> the other queries, it is not there. If you drop a full index and put a
> filtered one in its place, make sure that no other query used it.

## It is not only for NULL

The filter is a simple comparison on columns of the table.

```sql
-- only the science scores
CREATE NONCLUSTERED INDEX IX_Scores_Science
ON school.Scores (PupilID, DateTaken)
WHERE Subject = 'Science';

-- only the orders that are not done
CREATE NONCLUSTERED INDEX IX_Orders_Open
ON Orders (CreatedAt)
WHERE Status = 'pending';
```

The second one is the `Orders` table of
[the Stripe lesson](/learn/indexes/an-id-sent-to-stripe). Most orders are
paid and done. The app asks again and again for the few that are open.

Rules to know:

- Only a **nonclustered** index can have a filter. A clustered index is
  the table, so it must have all the rows.
- The filter is a simple condition: `=`, `<>`, `>`, `<`, `IN`,
  `IS NULL`, `IS NOT NULL`, with `AND`. No functions and no `OR`.
- A filtered index can be `UNIQUE`. Then the rule is only for the rows
  that pass the filter. The usual example: a value must be unique, but
  many rows can have no value.

```sql
CREATE UNIQUE NONCLUSTERED INDEX UX_Pupils_Email
ON school.Pupils (Email)
WHERE Email IS NOT NULL;
```

> [!NOTE]
> If the query has a parameter and not a fixed value
> (`WHERE Status = @Status`), the engine cannot always know that the
> parameter is the value of the filter, and it can decide not to use the
> index. If a filtered index is not used, look at this first.

## When to use one

Use a filtered index when the two things are true:

1. The queries ask for a **known part** of the table, with the same
   condition each time.
2. That part is **small** compared with the table.

If the filter passes most of the rows, you gain little. And as with each
index: look at all the queries of the application, not at one.

## Key takeaways

- A **filtered index** is a nonclustered index with a `WHERE` clause. It
  has entries only for the rows that pass.
- It is **small**: fewer pages to read, and writes to the other rows do
  not touch it.
- The engine **adds and removes** entries as rows start or stop to pass
  the filter.
- Only queries that **have the filter** can use it.
- The column of the filter does not need to be a key column. Use the key
  for the columns that you search and sort inside the part.
- Not only `IS NULL`: `WHERE Subject = 'Science'`,
  `WHERE Status = 'pending'`.
- Only nonclustered. Simple conditions only.
- `UNIQUE` with a filter makes the rule apply to a part of the rows.
