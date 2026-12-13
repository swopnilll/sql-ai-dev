---
title: "Key column order: which column goes first"
lede: An index with three key columns is sorted by the first, then the second, then the third. That one fact decides which queries can seek in it. This lesson takes one query and builds its index, column by column.
quiz:
  - q: "An index has the key (PupilID, Subject, DateTaken). How is it sorted?"
    options:
      - By DateTaken, then Subject, then PupilID
      - By PupilID. Inside one pupil, by Subject. Inside one subject, by DateTaken
      - Each column has its own sorted list
    answer: 1
    why: It is one list. The first column decides the order. The next column only decides the order between entries that are equal in the first.
  - q: "The index key is (PupilID, Subject, DateTaken). Which WHERE clause cannot seek?"
    options:
      - "WHERE PupilID = 1"
      - "WHERE PupilID = 1 AND Subject = 'Maths'"
      - "WHERE Subject = 'Maths'"
    answer: 2
    why: The first key column is not in the condition. The Maths entries are in a block for each pupil, all over the index.
  - q: "WHERE PupilID = 1 AND Subject = 'Maths' ORDER BY DateTaken DESC. Which key gives one seek and no sort step?"
    options:
      - "(DateTaken DESC, PupilID, Subject)"
      - "(PupilID, Subject, DateTaken DESC)"
      - "(Subject, DateTaken DESC)"
    answer: 1
    why: The columns of the equal conditions go first, so the rows are one block. The ORDER BY column goes after them, so the block is in order already.
  - q: "Why does the ORDER BY column go after the WHERE columns?"
    options:
      - The engine filters first and sorts after. The index must give the block first, in order
      - ORDER BY columns cannot be the first key column
      - It makes the index smaller
    answer: 0
    why: With the date first, the entries for one pupil and one subject are in many places. With the date last, they are one block that is sorted by the date.
  - q: "The index key is (PupilID, Subject, DateTaken). The query is WHERE PupilID = 1 AND DateTaken >= '20320501'. What can the engine do?"
    options:
      - Seek on the two columns
      - Seek on PupilID, then test the date of each entry of that pupil
      - Nothing. It must scan the table
    answer: 1
    why: There is a gap. Subject is between the two columns in the key, so inside pupil 1 the dates are not in one order.
  - q: "You must index a table of pupils for WHERE LastName = 'Jones'. PupilID is the primary key. Do you add PupilID to the index?"
    options:
      - Yes, as the first key column
      - Yes, as the last key column
      - No. The clustered key is in each nonclustered index already
    answer: 2
    why: The engine adds the clustered key to each entry as the pointer to the row. To write it again is duplication.
---

# Key Column Order: Which Column Goes First

In [Create an index](/learn/indexes/create-an-index) the index had one key
column. That lesson said: with more than one, the order is important.
Here is why.

## The table for this lesson

`school.Scores`, with a date for each score:

| ScoreID | PupilID | Subject | Score | DateTaken |
|---|---|---|---|---|
| 3 | 1 | Maths | 64 | 2032-02-11 |
| 9 | 1 | Maths | 71 | 2032-05-20 |
| 12 | 1 | Art | 92 | 2032-06-02 |
| 14 | 1 | Maths | 88 | 2032-06-20 |
| … | … | … | … | … |

`ScoreID` is the primary key, so the table is a clustered index on
`ScoreID`.

## The query

```sql
SELECT PupilID, Subject, DateTaken
FROM school.Scores
WHERE PupilID = 1
  AND Subject = 'Maths'
ORDER BY DateTaken DESC;
```

"The Maths scores of pupil 1, newest first."

Use what you know from [lesson 1](/learn/indexes/why-an-index): an index
helps a column in `WHERE` and in `ORDER BY`. So three columns are
candidates: `PupilID`, `Subject`, `DateTaken`.

One index can have all three. The question is the **order**.

## Background: how a multi-column key is sorted

It is one list, not three.

> An index on `(A, B, C)` is sorted by `A`. Entries with the same `A` are
> sorted by `B`. Entries with the same `A` and `B` are sorted by `C`.

A phone book is this. It is sorted by last name. Inside one last name, by
first name. You can find all the people named *Jones*. You can find
*Jones, Anna*. You cannot find all the *Annas*: they are on each page.

## Two orders, the same entries

![The same ten entries in two sort orders. Left: (PupilID, Subject, DateTaken DESC), where the three entries for pupil 1 and Maths are one block in date order. Right: (DateTaken DESC, PupilID, Subject), where the same three entries are in three places.](keys-1-two-orders.svg)

| Key | Where are the rows for pupil 1 and Maths? | What the engine does |
|---|---|---|
| `(PupilID, Subject, DateTaken DESC)` | **One block**, and in date order | One seek. Reads 3 entries. No sort. |
| `(DateTaken DESC, PupilID, Subject)` | **All over the list** | Reads all the entries and tests each one. |

Why not the date first? The query asks for *newest first*, so it looks
like the date is the important column.

Think about what the engine does, in order. It **finds the rows first**
(`WHERE`). It **puts them in order after** (`ORDER BY`). The index must
help in that order too:

1. `PupilID`, `Subject`: go to the block.
2. `DateTaken DESC`: the block is in the correct order already.

```sql
CREATE NONCLUSTERED INDEX IX_Scores_PupilID_Subject_DateTaken
ON school.Scores (PupilID, Subject, DateTaken DESC);
```

`DESC` after a column makes that column sorted from large to small in the
index. The default is `ASC`.

> [!TIP]
> The pattern: columns of **equal** conditions first. Then the column of
> the **`ORDER BY`** or of a **range** condition.

## From the left, with no gap

The index is built for one query. Which other queries can use it?

![Five WHERE clauses against the key (PupilID, Subject, DateTaken). PupilID alone: seek on 1 column. PupilID and Subject: 2 columns. All three: 3 columns. Subject alone: no seek. PupilID and DateTaken with no Subject: seek on PupilID only.](keys-2-from-the-left.svg)

The engine can seek on the key columns **from the left**, and it stops at
the first column that the condition does not have.

| The `WHERE` has | Seek on |
|---|---|
| `PupilID` | `PupilID` |
| `PupilID`, `Subject` | `PupilID`, `Subject` |
| `PupilID`, `Subject`, `DateTaken` | All three |
| `Subject` only | Nothing. The first column is missing. |
| `PupilID`, `DateTaken` | `PupilID` only. There is a gap at `Subject`. |

Look at the last line. Inside pupil 1, the entries are sorted by subject
first. So the dates of pupil 1 are not in one order: Art dates, then
Maths dates. The engine seeks to pupil 1 and tests the date of each entry.

So one index with three columns does the work of three:
`(PupilID)`, `(PupilID, Subject)` and
`(PupilID, Subject, DateTaken)`. You do not need the first two.

## A column you do not write: the clustered key

```sql
SELECT PupilID, FirstName, LastName
FROM school.Pupils
WHERE LastName = 'Jones';
```

The index:

```sql
CREATE NONCLUSTERED INDEX IX_Pupils_LastName_FirstName
ON school.Pupils (LastName, FirstName);
```

`FirstName` is not in the `WHERE`. It is in the key because a search for
a last name and a first name is the next query that someone will write.
An index is for the queries of the application, not for one statement.

The query also shows `PupilID`. It is not in the index definition. Is it
missing?

No. `PupilID` is the primary key of `school.Pupils`, so it is the
**clustered key**. You saw in
[Create an index](/learn/indexes/create-an-index) that each entry of a
nonclustered index has the clustered key: it is the pointer to the row.
So `PupilID` is in the index already.

> [!NOTE]
> Do not add the clustered key to a nonclustered index "to be safe". It
> is there. In the index on `school.Scores` above, `ScoreID` is in each
> entry too.

## Key takeaways

- A multi-column key is **one sorted list**: by the first column, then
  the second inside the first, then the third.
- The engine seeks on the key columns **from the left, with no gap**.
- Put the columns of **equal** conditions first. Put the **`ORDER BY`**
  or **range** column after them.
- With that order, the rows are one block and the block is sorted: one
  seek and **no sort step**.
- An index on `(A, B, C)` also serves queries on `A` and on `A, B`. Not
  on `B` alone.
- `DESC` in the key sorts that column from large to small.
- The **clustered key** is in each nonclustered index. Do not write it
  again.
- Choose the columns for the queries of the application, not for one
  query alone.
