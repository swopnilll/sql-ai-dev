---
title: "Create a partitioned table"
lede: The function and the scheme exist, and no table uses them. One line at the end of CREATE TABLE connects them. Then you insert rows, and you see which partition each one went to.
quiz:
  - q: "Which part of CREATE TABLE makes the table partitioned?"
    options:
      - PARTITION BY (OrderDate)
      - ON PS_Orders (OrderDate), at the end
      - PRIMARY KEY CLUSTERED
    answer: 1
    why: The ON clause names a partition scheme, where a filegroup name can also be, and the column whose value goes to the function.
  - q: "ON PS_Orders (OrderDate). What is OrderDate here?"
    options:
      - The name of the filegroup
      - The partitioning column. Its value is given to the partition function
      - A boundary value
    answer: 1
    why: The scheme knows the function. The table says which of its columns the function must look at.
  - q: "The table is partitioned by OrderDate. Why is the primary key (OrderId, OrderDate) and not (OrderId) alone?"
    options:
      - A primary key must have two columns
      - A unique index on a partitioned table must have the partitioning column in its key
      - OrderId is not unique
    answer: 1
    why: The engine checks for a duplicate inside one partition. With OrderDate in the key, the row with the same key can only be in the same partition.
  - q: "With the key (OrderId, OrderDate), can two rows have OrderId 7?"
    options:
      - No
      - Yes, if their OrderDate is different
      - Only in different tables
    answer: 1
    why: The rule is for the two columns together. This is the price of the composite key.
  - q: "You insert an order with OrderDate '20250310'. How do you say which partition it goes to?"
    options:
      - With INSERT … INTO PARTITION 3
      - You do not. The engine uses the partition function
      - With a hint in the scheme
    answer: 1
    why: The INSERT is the same as for a table with no partitions. The engine finds the partition from the value.
  - q: "Which query shows the partition number of each row?"
    options:
      - "SELECT *, $PARTITION.PF_Orders(OrderDate) FROM dbo.OrdersPartitioned"
      - "SELECT *, PARTITION(OrderDate) FROM dbo.OrdersPartitioned"
      - "SELECT * FROM dbo.OrdersPartitioned PARTITION BY OrderDate"
    answer: 0
    why: $PARTITION runs the function on the value of the column in each row.
---

# Create a Partitioned Table

Three lessons, three objects, and still no partitioned table:

| Object | It says |
|---|---|
| The filegroup `PRIMARY` | Where pages can be stored |
| The function `PF_Orders` | Which partition a date is in |
| The scheme `PS_Orders` | Which filegroup each partition is in |

This lesson connects them to a table.

## The statement

```sql
CREATE TABLE dbo.OrdersPartitioned (
    OrderId    INT NOT NULL,
    CustomerId INT,
    OrderDate  DATE NOT NULL,
    Amount     DECIMAL(10, 2),

    CONSTRAINT PK_OrdersPartitioned
        PRIMARY KEY CLUSTERED (OrderId, OrderDate)
)
ON PS_Orders (OrderDate);
```

All of it is a usual `CREATE TABLE`, with one line that is new:

```sql
ON PS_Orders (OrderDate);
```

In [lesson 1](/learn/partitioning/files-and-filegroups), the `ON` at the
end named a **filegroup**: `ON FG_2024`. Here it names a **partition
scheme**, and a column.

| Part | What it tells the engine |
|---|---|
| `PS_Orders` | Use this scheme. The scheme knows the function and the filegroups. |
| `(OrderDate)` | This is the **partitioning column**. Give its value to the function. |

The data type of the column must be the type of the function. `OrderDate`
is `DATE`, and the function is `PF_Orders (DATE)`.

![The full chain. 1: the partitioning column OrderDate. 2: the partition function PF_Orders. 3: the partition scheme PS_Orders. 4: the filegroup PRIMARY. 5: the data file. For order 4 with the date 10 March 2025: partition 3, PRIMARY, the data file, the pages.](part-6-the-chain.svg)

## Why the primary key has two columns

The key is `(OrderId, OrderDate)`. You would write `(OrderId)`. Why the
date?

> [!IMPORTANT]
> A **unique** index on a partitioned table must have the **partitioning
> column in its key**. A primary key is a unique index, so the rule is
> for it too.

The reason is how the engine checks for a duplicate. Each partition has
its own tree. When a row comes in, the engine looks in **one** tree: the
one of the partition of the row. If the key did not have `OrderDate`,
an order 7 of 2024 and an order 7 of 2025 would be in two different
trees, and the engine would not see that the number is used two times.

With `OrderDate` in the key, two rows with the same key have the same
date, so they are in the same partition, and one look is enough.

The price: the rule is now for the **two columns together**.

| OrderId | OrderDate | Permitted? |
|---|---|---|
| 7 | 2024-06-15 | Yes |
| 7 | 2025-03-10 | **Yes.** The pair is different. |
| 7 | 2024-06-15 | No. The pair exists. |

If `OrderId` comes from `IDENTITY`, the database does not give the same
number two times, so this is not a problem in practice. But the
constraint does not make it impossible.

## Insert rows

```sql
INSERT INTO dbo.OrdersPartitioned (OrderId, CustomerId, OrderDate, Amount)
VALUES
    (1, 101, '20231215',  50.00),
    (2, 102, '20240101',  75.00),
    (3, 103, '20240615',  90.00),
    (4, 104, '20250310', 120.00),
    (5, 105, '20261120', 200.00);
```

There is no partition in the statement. You do not say where a row goes.
Press play.

```flow
{
  "title": "Animation: where does order 4 go?",
  "actors": [
    { "id": "r", "label": "INSERT order 4", "icon": "user" },
    { "id": "f", "label": "PF_Orders", "icon": "log" },
    { "id": "s", "label": "PS_Orders", "icon": "log" },
    { "id": "p", "label": "The partitions", "icon": "database" }
  ],
  "steps": [
    { "title": "The row has OrderDate 2025-03-10.", "text": "OrderDate is the partitioning column of the table.", "focus": "r",
      "status": { "r": { "text": "2025-03-10", "tone": "info" } } },
    { "title": "The engine gives the date to the function.", "text": "The boundaries are 2024, 2025, 2026. The date is after the second one and before the third.", "from": "r", "to": "f", "label": "2025-03-10",
      "status": { "f": { "text": "partition 3", "tone": "ok" } } },
    { "title": "The scheme says where partition 3 is.", "from": "f", "to": "s", "label": "partition 3",
      "status": { "s": { "text": "PRIMARY", "tone": "ok" } } },
    { "title": "The row goes into the pages of partition 3.", "text": "Inside the partition, it goes to its place in the clustered index, as in a table with no partitions.", "from": "s", "to": "p", "label": "write",
      "status": { "p": { "text": "P1: 1 row · P2: 2 · P3: 1 · P4: 1", "tone": "ok" } } }
  ]
}
```

## See the partition of each row

```sql
SELECT OrderId, OrderDate, Amount,
       $PARTITION.PF_Orders(OrderDate) AS PartitionNumber
FROM dbo.OrdersPartitioned;
```

| OrderId | OrderDate | Amount | PartitionNumber |
|---|---|---|---|
| 1 | 2023-12-15 | 50.00 | 1 |
| 2 | 2024-01-01 | 75.00 | **2** |
| 3 | 2024-06-15 | 90.00 | 2 |
| 4 | 2025-03-10 | 120.00 | 3 |
| 5 | 2026-11-20 | 200.00 | 4 |

Look at order 2. Its date is the boundary value `'20240101'`. The
function is `RANGE RIGHT`, so the boundary goes to the right: partition
2.

To count the rows of each partition:

```sql
SELECT $PARTITION.PF_Orders(OrderDate) AS PartitionNumber,
       COUNT(*) AS TotalRows
FROM dbo.OrdersPartitioned
GROUP BY $PARTITION.PF_Orders(OrderDate);
```

Or ask the catalog. It is faster on a large table, because it reads no
rows:

```sql
SELECT partition_number, rows
FROM sys.partitions
WHERE object_id = OBJECT_ID('dbo.OrdersPartitioned')
  AND index_id = 1;          -- 1 is the clustered index
```

## Do it in your database

All of this works in your `dp-800` database, because it uses only
`PRIMARY`. Run the statements in this order:

```sql
-- 1. the rule
CREATE PARTITION FUNCTION PF_Orders (DATE)
AS RANGE RIGHT
FOR VALUES ('20240101', '20250101', '20260101');

-- 2. the place
CREATE PARTITION SCHEME PS_Orders
AS PARTITION PF_Orders
ALL TO ([PRIMARY]);

-- 3. the table
CREATE TABLE dbo.OrdersPartitioned (
    OrderId    INT NOT NULL,
    CustomerId INT,
    OrderDate  DATE NOT NULL,
    Amount     DECIMAL(10, 2),
    CONSTRAINT PK_OrdersPartitioned
        PRIMARY KEY CLUSTERED (OrderId, OrderDate)
)
ON PS_Orders (OrderDate);
```

Then the `INSERT` and the `SELECT` with `$PARTITION` from above.

To remove all of it, go in the opposite order. Each object is used by
the one after it, so the table goes first:

```sql
DROP TABLE dbo.OrdersPartitioned;
DROP PARTITION SCHEME PS_Orders;
DROP PARTITION FUNCTION PF_Orders;
```

## Key takeaways

- **`ON scheme (column)`** at the end of `CREATE TABLE` makes the table
  partitioned.
- The column is the **partitioning column**. Its type must be the type
  of the function.
- The chain: column → function → scheme → filegroup → file.
- A **unique index**, and so a primary key, must have the partitioning
  column in its key. The rule is then for the columns together.
- An `INSERT` does not name a partition. The engine finds it.
- **`$PARTITION.function(column)`** shows the partition of each row.
  **`sys.partitions`** shows the row count of each partition.
- Create in the order function, scheme, table. Drop in the opposite
  order.
