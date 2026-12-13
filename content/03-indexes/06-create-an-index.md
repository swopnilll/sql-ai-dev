---
title: "Create an index"
lede: There are two kinds of index. One is the table itself in sorted order. The other is a separate list. Some indexes are made for you, and one statement makes the others.
quiz:
  - q: "How many clustered indexes can one table have?"
    options:
      - One
      - One for each column
      - As many as you want
    answer: 0
    why: A clustered index is the table itself, stored in sorted order. The rows can be stored in only one order.
  - q: "You add a PRIMARY KEY to a table and say nothing more. Which index does the engine make?"
    options:
      - No index
      - A nonclustered index
      - A clustered index
    answer: 2
    why: PRIMARY KEY makes a clustered index by default. UNIQUE makes a nonclustered index by default.
  - q: "CREATE INDEX IX_Scores_PupilID ON school.Scores (PupilID); Which kind of index is this?"
    options:
      - Clustered
      - Nonclustered
      - Unique
    answer: 1
    why: With no CLUSTERED or NONCLUSTERED word, CREATE INDEX makes a nonclustered index.
  - q: "The query joins Pupils and Scores ON s.PupilID = p.PupilID. PupilID is the primary key of Pupils. Which index do you add?"
    options:
      - An index on Pupils (PupilID)
      - An index on Scores (PupilID)
      - One on each table
    answer: 1
    why: Pupils.PupilID has an index already, from its primary key. Scores.PupilID has none.
  - q: "What does the word UNIQUE do in CREATE UNIQUE INDEX?"
    options:
      - It makes the index faster to build
      - It makes the index clustered
      - It does not permit two rows with the same value in the key columns
    answer: 2
    why: A unique index is also a rule about the data. An insert of a second row with the same key fails.
  - q: "What is the largest number of key columns in one index?"
    options:
      - 16
      - 32
      - 1,700
    answer: 1
    why: 32 key columns. 1,700 is the limit in bytes for the key of a nonclustered index.
---

# Create an Index

You know [what the engine builds](/learn/indexes/inside-an-index)
when it makes an index, and you
[followed the inserts](/learn/indexes/follow-the-inserts) into a
table with a primary key. Now you make an index of your own.

First, one fact that surprises people: your tables **have indexes
already**.

## Two kinds of index

![Left: a clustered index is the table itself, with its rows stored in the order of ScoreID. Right: a nonclustered index is a separate list sorted by PupilID, and each entry points to a row.](create-1-clustered-nonclustered.svg)

> **Clustered index**: the table itself, with its rows stored in the order
> of the key.
>
> **Nonclustered index**: a separate sorted list. Each entry points to a
> row of the table.

Two books make the difference clear:

- A **dictionary** is a clustered index. The words are in order, and the
  definition is there with the word. There is no second list.
- The **index at the back of a book** is a nonclustered index. It is a
  separate list. It gives you a page number, and you go to that page.

| | Clustered | Nonclustered |
|---|---|---|
| What it is | The table, in sorted order | A separate list about the table |
| How many for each table | **1** | Many |
| Why | Rows can be stored in only one order | A list is an extra object |

The index in lesson 1, the list on `PupilID`, was a nonclustered index.
So was the index on `Name` in the last lesson.

### The difference, in pages

The two kinds are the same tree: a root, upper levels, leaf pages. The
difference is **what is on the leaf pages**.

![Left: the leaf pages of a clustered index hold the full rows. Right: the leaf pages of a nonclustered index hold the key and a pointer, and the engine goes to the table for the other columns.](create-3-leaf-pages.svg)

| | On the leaf pages | To get the other columns |
|---|---|---|
| Clustered | The **full rows** | Nothing more. They are there. |
| Nonclustered | The **key** and a **pointer** to the row | One more step: the lookup |

A table with a clustered index is not a
[heap](/learn/indexes/pages). Its rows have an order, and its
leaf pages are the table.

## The indexes you have already

A key makes an index. You do not ask for it.

| You write | The engine makes, by default |
|---|---|
| `PRIMARY KEY` | A **clustered** index |
| `UNIQUE` | A **nonclustered** index |
| `FOREIGN KEY` | **No index** |

Why? The engine must make sure that no two rows have the same key. To do
that for each insert, it must find a value quickly. That is the job of an
index.

To see the indexes of a table, ask the catalog:

```sql
SELECT name, type_desc, is_primary_key, is_unique
FROM sys.indexes
WHERE object_id = OBJECT_ID('school.Scores');
```

When you run `CREATE INDEX`, the engine does the four steps of the last
lesson: read the table, copy the key, sort, write the pages.

> [!NOTE]
> Keys have their own lesson later, with the other constraints. Here you
> need only this: a primary key gives you a clustered index.

## The statement

![The CREATE INDEX statement with its four parts numbered: the kind, the name, the table, and the key columns.](create-2-the-parts.svg)

```sql
CREATE INDEX IX_Scores_PupilID
ON school.Scores (PupilID);
```

| Part | What it is |
|---|---|
| `NONCLUSTERED` | The kind. It is optional. `CREATE INDEX` with no word makes a nonclustered index. |
| `IX_Scores_PupilID` | The name. The engine does not care. A good habit is `IX`, the table, the columns. |
| `school.Scores` | The table. |
| `(PupilID)` | The **key columns**. The index is sorted by them. |

> **Key column**: a column that the index is sorted by.

For more than one key column, put a comma between them:
`(Subject, DateTaken)`. The **order of the columns is important**.
[Key column order](/learn/indexes/key-column-order) shows why.

The limits: **32** key columns, and **1,700 bytes** for the key of a
nonclustered index. A good index is much smaller than that.

## Which table gets the index?

Go back to the join from lesson 1.

```sql
SELECT p.Name, s.Subject, s.Score
FROM school.Pupils AS p
JOIN school.Scores AS s ON s.PupilID = p.PupilID;
```

The join uses `PupilID` on two tables. Ask the question for each one:
**is there an index on this column already?**

| Column | Index already? | Create one? |
|---|---|---|
| `Pupils.PupilID` | Yes. It is the primary key. | No |
| `Scores.PupilID` | No. The primary key of `Scores` is `ScoreID`. | **Yes** |

So the statement above is the correct one: an index on
`school.Scores (PupilID)`.

> [!TIP]
> Before you create an index, look at what is there. A second index on a
> primary key column gives you nothing. It only makes the writes slower.

## UNIQUE

```sql
CREATE UNIQUE INDEX IX_Pupils_Email
ON school.Pupils (Email);
```

`UNIQUE` adds a rule: no two rows can have the same value in the key
columns. An insert that breaks the rule fails.

Do not confuse the two words:

| Word | It is about |
|---|---|
| `UNIQUE` | The **data**: can a value occur two times? |
| `CLUSTERED` | The **storage**: is the index the table itself? |

An index can be one, the two, or none.

## Key takeaways

- A **clustered** index is the table itself, in sorted order. A table can
  have only **one**.
- A **nonclustered** index is a separate sorted list that points to the
  rows. A table can have many.
- `PRIMARY KEY` makes a **clustered** index by default. `UNIQUE` makes a
  **nonclustered** index by default. A foreign key makes **no index**.
- `CREATE INDEX name ON table (columns);` makes a **nonclustered** index.
- The **key columns** are the columns that the index is sorted by. Their
  order is important.
- Limits: 32 key columns, 1,700 bytes for a nonclustered key.
- Before you create an index, make sure the column does not have one
  already.
- `UNIQUE` is a rule about the data. `CLUSTERED` is about the storage.
