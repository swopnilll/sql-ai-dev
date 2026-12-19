---
title: "Partitioned indexes: aligned or not"
lede: A table in four parts can have an index in four parts, cut at the same places. That is an aligned index. It is what you get by default, and this lesson shows why you want it.
quiz:
  - q: "What is an aligned index?"
    options:
      - An index that is sorted in the order of the table
      - An index that is partitioned in the same way as its table, with the same boundaries
      - An index with all the columns of the table
    answer: 1
    why: Each partition of the index is for one partition of the table.
  - q: "On a partitioned table you run CREATE NONCLUSTERED INDEX … ON dbo.OrdersPartitioned (CustomerId), with no ON clause at the end. Where is the index stored?"
    options:
      - On PRIMARY, as one index
      - On the partition scheme of the table. It is aligned
      - Nowhere. The statement fails
    answer: 1
    why: With no ON clause, the engine uses the scheme and the partitioning column of the table.
  - q: "The index is ON (CustomerId) and aligned on OrderDate. Is OrderDate in the index?"
    options:
      - No
      - Yes. The engine adds the partitioning column, so that it knows the partition of each entry
      - Only if you write it in INCLUDE
    answer: 1
    why: To put an entry in the correct part, the engine needs the value of the partitioning column. It adds the column if you did not.
  - q: "Why is an aligned index better when you empty an old partition?"
    options:
      - The engine can empty the same partition of the index. No rebuild
      - The index is not changed at all
      - It is not better
    answer: 0
    why: Table and index are cut at the same place, so one part of each goes together. A nonaligned index has entries for all the partitions in one tree.
  - q: "A query has WHERE CustomerId = 101 and no condition on OrderDate. The index on CustomerId is aligned, with 4 partitions. What does the engine do?"
    options:
      - One seek
      - A seek in each of the 4 partitions of the index
      - A scan of the table
    answer: 1
    why: An aligned index is one tree for each partition. With no condition on the partitioning column, the engine cannot eliminate a partition.
  - q: "You want a UNIQUE index on OrderCode alone, on a table partitioned by OrderDate. What must be true?"
    options:
      - It must be a nonaligned index, stored on a filegroup
      - It must be aligned
      - It is not possible
    answer: 0
    why: An aligned unique index must have the partitioning column in its key. A unique index on OrderCode alone can exist only as a nonaligned index.
---

# Partitioned Indexes: Aligned or Not

In [the last lesson](/learn/partitioning/partitioned-table) the table got
its partitions. Its clustered index is the table, so that index is in
four parts too.

What about the nonclustered indexes of the table?

## Background: an index has storage too

You know from [Create an index](/learn/indexes/create-an-index) that a
nonclustered index is a separate object with its own pages. So it has
the same choice as a table: its pages can be on a **filegroup**, or on a
**partition scheme**.

```sql
CREATE NONCLUSTERED INDEX IX_Orders_CustomerId
ON dbo.OrdersPartitioned (CustomerId)
ON PS_Orders (OrderDate);
```

There are two `ON` in this statement. Do not confuse them:

| `ON` | What it names |
|---|---|
| The first: `ON dbo.OrdersPartitioned (CustomerId)` | The table, and the key columns |
| The second: `ON PS_Orders (OrderDate)` | The storage: a scheme, and the partitioning column |

## Aligned

> **Aligned index**: an index that is partitioned in the same way as its
> table. The same partitioning column, and the same boundaries.

![The table in four partitions. Below it, an aligned index on CustomerId in four partitions with the same boundaries. Below that, a nonaligned index: one tree for all the rows.](part-7-aligned-index.svg)

Each part of the index has the entries for one part of the table. The
2025 part of the index points only to rows in the 2025 part of the
table.

You get this **by default**. On a partitioned table, this statement:

```sql
CREATE NONCLUSTERED INDEX IX_Orders_CustomerId
ON dbo.OrdersPartitioned (CustomerId);
```

has no second `ON`, and the engine uses the scheme of the table. The
index is aligned.

### The column that the engine adds

The key of the index is `CustomerId`. The index is cut by `OrderDate`.
So for each entry, the engine must know the date, to put the entry in
the correct part.

It adds `OrderDate` to the index for you. You saw the same thing with
the clustered key in
[Key column order](/learn/indexes/key-column-order): a column that is in
the index and not in your statement.

## Why aligned is what you want

The reason for partitioning was to work on **one part** of a large
table. An aligned index lets the index go with its part.

```flow
{
  "title": "Animation: empty the partition of the old orders",
  "actors": [
    { "id": "y", "label": "You", "icon": "user" },
    { "id": "t", "label": "The table: 4 partitions", "icon": "database" },
    { "id": "i", "label": "Aligned index: 4 partitions", "icon": "log" }
  ],
  "steps": [
    { "title": "You empty partition 1 of the table.", "text": "TRUNCATE TABLE … WITH (PARTITIONS (1)).", "from": "y", "to": "t", "label": "partition 1",
      "status": { "t": { "text": "P1 empty", "tone": "ok" } } },
    { "title": "The index has a partition 1 too.", "text": "It has the entries for those rows, and only for them.", "focus": "i",
      "status": { "i": { "text": "P1: entries of the old rows", "tone": "info" } } },
    { "title": "The engine empties partition 1 of the index.", "text": "It gives the pages back. The other three parts are not touched.", "from": "t", "to": "i", "label": "partition 1",
      "status": { "i": { "text": "P1 empty · P2, P3, P4 not changed", "tone": "ok" } } },
    { "title": "A moment, for 10 million rows.", "text": "With a nonaligned index, the entries of the old rows are all over one large tree. The engine does not permit this operation.", "focus": "y" }
  ]
}
```

| | Aligned index | Nonaligned index |
|---|---|---|
| Storage | The scheme of the table | A filegroup, or a different scheme |
| Structure | One tree for each partition | One tree for all the rows |
| Empty or switch one partition of the table | Works. The index part goes with it. | Not permitted while the index exists |
| Rebuild the index of one partition | `ALTER INDEX … REBUILD PARTITION = 3` | Only the full index |

## When an index is not aligned

```sql
CREATE NONCLUSTERED INDEX IX_Orders_CustomerId_All
ON dbo.OrdersPartitioned (CustomerId)
ON [PRIMARY];
```

The second `ON` names a filegroup, so the index is one tree. There are
two reasons to do this.

### 1. A query with no date

```sql
SELECT OrderId, Amount
FROM dbo.OrdersPartitioned
WHERE CustomerId = 101;
```

There is no condition on `OrderDate`. With an aligned index, the engine
cannot eliminate a partition, so it does a seek in **each** of the four
trees. With one tree, it is one seek.

Four seeks are nothing. With one partition for each day of ten years, it
is 3,650 seeks.

### 2. A unique rule on one column

You saw in [the last lesson](/learn/partitioning/partitioned-table) that
a unique index on a partitioned table must have the partitioning column
in its key. That rule is for **aligned** indexes.

Say the table also has an `OrderCode` column, the public code of
[Two identifiers](/learn/indexes/two-identifiers). If the code must be
unique in the full table, by itself, the index must be one tree:

```sql
CREATE UNIQUE NONCLUSTERED INDEX UX_Orders_OrderCode
ON dbo.OrdersPartitioned (OrderCode)
ON [PRIMARY];
```

One tree can check all the rows with one look.

> [!WARNING]
> A nonaligned index takes away the main benefit of partitioning. While
> it exists, you cannot empty or switch one partition of the table. Use
> one only when the query or the rule needs it.

## See how an index is stored

```sql
SELECT i.name, ds.name AS stored_on, ds.type_desc
FROM sys.indexes AS i
JOIN sys.data_spaces AS ds ON ds.data_space_id = i.data_space_id
WHERE i.object_id = OBJECT_ID('dbo.OrdersPartitioned');
```

`PARTITION_SCHEME` in `type_desc` means partitioned. `ROWS_FILEGROUP`
means one tree on a filegroup.

## Key takeaways

- An index has storage, as a table has: a filegroup or a partition
  scheme. The **second `ON`** of `CREATE INDEX` says which.
- An **aligned index** is partitioned as its table is: the same column
  and the same boundaries.
- An index on a partitioned table is **aligned by default**.
- The engine adds the **partitioning column** to an aligned index.
- Aligned: one part of the index goes with one part of the table. You
  can empty, switch or rebuild **one partition**.
- A **nonaligned** index is one tree. It is better for queries with no
  condition on the partitioning column, and it is the only way to a
  unique rule that does not have the partitioning column.
- A nonaligned index stops the partition operations on the table.
