---
title: "What is a partition"
lede: A partitioned table is one table that the engine stores in parts. The application sees no difference. The engine does, and it can read or remove one part and not touch the others.
quiz:
  - q: "A table is partitioned into four partitions. How many tables does the application see?"
    options:
      - Four
      - One
      - Five. The four parts and the full table
    answer: 1
    why: The name of the table and its queries do not change. The parts are a storage detail.
  - q: "What is a partition?"
    options:
      - A copy of the table
      - A part of one table or index, with its own pages
      - A table in a different database
    answer: 1
    why: Each row is in one partition. The partitions together are the table.
  - q: "How many partitions does a table that you did not partition have?"
    options:
      - None
      - One
      - One for each index
    answer: 1
    why: Each table and each index has one partition at minimum. Partitioning is going from one to more.
  - q: "Orders is partitioned by OrderDate, one partition for each year. A query has WHERE OrderDate >= '20250101' AND OrderDate < '20260101'. What can the engine do?"
    options:
      - Read only the partition of 2025
      - It must read all the partitions
      - It must read the newest partition first
    answer: 0
    why: This is partition elimination. The condition is on the partitioning column, so the engine knows which partitions cannot have the rows.
  - q: "The same table. A query has WHERE CustomerId = 101 and no condition on OrderDate. What can the engine do?"
    options:
      - Read one partition
      - It cannot eliminate a partition. A customer can have orders in each year
      - Nothing. The query fails
    answer: 1
    why: Partitioning helps only the queries that filter on the partitioning column. For the others, the engine looks in each partition.
  - q: "What is the main benefit of partitioning for old data?"
    options:
      - Old rows use less space
      - A full partition can be removed or moved quickly, as one operation
      - Old rows cannot be changed
    answer: 1
    why: To delete 10 million rows one at a time is slow. To empty one partition is a small operation on the storage.
---

# What Is a Partition

In [the last lesson](/learn/partitioning/files-and-filegroups) you saw
where the pages live. Now the main idea of the section.

## The problem

The `Orders` table of a shop. After some years it has **40 million
rows**.

Most of the work is on the orders of this year. The orders of four years
ago are almost never read. But they are in the same table, in the same
tree of pages, as the orders of today.

- To remove the orders of 2021, the engine must delete 10 million rows,
  one at a time.
- To rebuild an index, it must rebuild all of it, the old part too.
- A report on one year can read pages of all the years.

## The idea

Keep **one table**. Store it in **parts**.

![Left: dbo.Orders with no partitioning, 40 million rows in one partition. Right: dbo.Orders partitioned by OrderDate into four partitions of 10 million rows: before 2024, 2024, 2025, 2026 onwards.](part-2-one-table-four-partitions.svg)

> **Partition**: a part of one table or index, with its own pages. Each
> row is in one partition. The partitions together are the table.

A filing cabinet makes it clear. One cabinet for the orders. It has four
drawers, one for each year. It is one cabinet. But you can open one
drawer and not the others, and you can take a full drawer out.

Three things to keep:

- It is **not four tables**. There is one `dbo.Orders`.
- The application runs **the same SQL**. `SELECT … FROM dbo.Orders`
  reads all the partitions.
- A table that you did not partition has **one partition**. Partitioning
  goes from one to more.

## The partitioning column

The engine must know which part a row goes to. It looks at **one column**
of the row.

> **Partitioning column**: the column whose value decides the partition
> of a row.

Here it is `OrderDate`. An order of 10 March 2025 goes to the partition
of 2025.

A date is the usual choice, because old data and new data are used in
different ways. How the engine goes from a date to a partition is the
next lesson.

## What you get

### 1. The engine can skip partitions

```sql
SELECT SUM(Amount)
FROM dbo.Orders
WHERE OrderDate >= '20250101'
  AND OrderDate <  '20260101';
```

```flow
{
  "title": "Animation: a query for one year",
  "counter": { "label": "Partitions read", "expected": 1 },
  "actors": [
    { "id": "q", "label": "The query", "icon": "user" },
    { "id": "e", "label": "The engine", "icon": "log" },
    { "id": "p", "label": "The 4 partitions", "icon": "database" }
  ],
  "steps": [
    { "title": "The query asks for the orders of 2025.", "text": "The condition is on OrderDate, the partitioning column.", "from": "q", "to": "e", "label": "2025", "count": 0 },
    { "title": "The engine looks at the boundaries.", "text": "All the dates of 2025 are in partition 3. No other partition can have such a row.", "focus": "e",
      "status": { "e": { "text": "only partition 3", "tone": "ok" } } },
    { "title": "It reads partition 3.", "text": "Partitions 1, 2 and 4 are not opened.", "from": "e", "to": "p", "label": "partition 3", "count": 1,
      "status": { "p": { "text": "1 of 4 read", "tone": "ok" } } },
    { "title": "10 million rows read, not 40 million.", "from": "p", "to": "q", "label": "the sum" }
  ]
}
```

> **Partition elimination**: the engine does not read the partitions
> that cannot have the rows of the query.

### 2. A full partition is one unit

The old orders are in partition 1, and only they. So the engine can work
on that part alone:

```sql
-- remove all the rows of partition 1
TRUNCATE TABLE dbo.Orders WITH (PARTITIONS (1));
```

This does not delete 10 million rows one at a time. It gives the pages of
the partition back. It takes a moment.

In the same way, you can rebuild the index of one partition, or (on a
SQL Server that you manage) put the old partitions on slower, cheaper
disks.

## What you do not get

> [!WARNING]
> Partitioning is **not a general way to make queries faster**. It helps
> the queries that filter on the partitioning column. A query with
> `WHERE CustomerId = 101` and no date must look in each partition, and
> it can be slower than before.

For "find some rows quickly", the tool is an
[index](/learn/indexes/why-an-index). Partitioning is a tool to **manage
a large table**: to load, remove and maintain the data in parts.

| | An index | Partitioning |
|---|---|---|
| For | Finding rows | Managing a large table in parts |
| Helps | Queries on the key columns | Queries on the partitioning column, and maintenance |
| Table size where it matters | From some thousands of rows | Many millions of rows |

## Key takeaways

- A **partition** is a part of one table or index, with its own pages.
- A partitioned table is still **one table**. The SQL of the application
  does not change.
- Each table has one partition at minimum.
- The **partitioning column** decides the partition of each row. It is
  usually a date.
- **Partition elimination**: a query that filters on the partitioning
  column reads only the partitions that can have its rows.
- A full partition can be emptied, rebuilt or moved as **one unit**.
- Partitioning is for **managing** a very large table. It is not a
  replacement for an index.
