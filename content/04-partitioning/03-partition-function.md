---
title: "The partition function: how the rows are divided"
lede: A partition function is a list of boundary values. It takes a value and gives a partition number. It does not know your table. This lesson shows the statement, and the one detail that people get wrong, LEFT or RIGHT.
quiz:
  - q: "What does a partition function do?"
    options:
      - It takes a value and gives the number of a partition
      - It moves rows between tables
      - It makes a filegroup
    answer: 0
    why: It is a rule. Give it an OrderDate, and it says 1, 2, 3 or 4.
  - q: "A partition function has 3 boundary values. How many partitions does it make?"
    options:
      - 2
      - 3
      - 4
    answer: 2
    why: Always one more than the number of boundaries. Three cuts in a line give four pieces.
  - q: "CREATE PARTITION FUNCTION PF (INT) AS RANGE RIGHT FOR VALUES (10, 20, 30). Which partition is the value 20 in?"
    options:
      - Partition 2
      - Partition 3
      - Partition 4
    answer: 1
    why: "RIGHT: a boundary value goes to the partition on its right. Partition 3 is 20 to 29."
  - q: "The same values with RANGE LEFT. Which partition is the value 20 in?"
    options:
      - Partition 2
      - Partition 3
      - Partition 1
    answer: 0
    why: "LEFT: a boundary value goes to the partition on its left. Partition 2 is 11 to 20."
  - q: "You partition by date, one partition for each year, and the boundaries are the first day of each year. Which do you use?"
    options:
      - RANGE LEFT
      - RANGE RIGHT
      - It makes no difference
    answer: 1
    why: With RIGHT, 1 January is the first value of its partition, so each partition is one full year. With LEFT, 1 January is in the partition of the year before.
  - q: "After CREATE PARTITION FUNCTION, is a table partitioned?"
    options:
      - Yes, all the tables with a column of that type
      - No. The function is an object by itself. No table uses it yet
      - Yes, the table that you used last
    answer: 1
    why: The function has no table name in it. A table uses it later, through a partition scheme.
  - q: "What does (DATE) in CREATE PARTITION FUNCTION PF_Orders (DATE) mean?"
    options:
      - The name of the partitioning column
      - The data type of the values that the function takes
      - The date on which the function was made
    answer: 1
    why: The function does not know a column. It knows a data type. The partitioning column must have that type.
---

# The Partition Function: How the Rows Are Divided

In [What is a partition](/learn/partitioning/what-is-a-partition) the
`Orders` table had four parts, one for each year. One question was left:
**how does the engine know the part of a row?**

It asks a partition function.

## The idea: cuts in a line

Put all the possible dates on a line. Make a cut at some dates. Each
piece between two cuts is a partition.

![A line of dates with three boundary values: 1 January 2024, 2025 and 2026. They make four partitions. Five orders are placed on the line. The order of 1 January 2024 is on a boundary and goes to partition 2.](part-3-boundaries.svg)

> **Partition function**: an object that takes a value and gives the
> number of a partition. It is a list of **boundary values**.
>
> **Boundary value**: a value where one partition ends and the next one
> starts.

Three cuts make four pieces. Always one more.

| Boundary values | Partitions |
|---|---|
| 1 | 2 |
| 3 | 4 |
| 11 (one for each month but the first) | 12 |
| *n* | *n* + 1 |

## The statement

```sql
CREATE PARTITION FUNCTION PF_Orders (DATE)
AS RANGE RIGHT
FOR VALUES ('20240101', '20250101', '20260101');
```

| Part | What it is |
|---|---|
| `PF_Orders` | The name of the function. |
| `(DATE)` | The **data type** of the values that it takes. Not a column name. |
| `RANGE RIGHT` | A boundary value goes to the partition on its **right**. |
| `FOR VALUES (…)` | The boundary values, from small to large. |

What the engine understands:

| Partition | OrderDate |
|---|---|
| 1 | Before 1 January 2024 |
| 2 | From 1 January 2024 to 31 December 2024 |
| 3 | From 1 January 2025 to 31 December 2025 |
| 4 | From 1 January 2026 |

Look at partition 1 and partition 4. They have no end on one side. A
partition function has **no hole**: each possible date has a partition,
also a date of the year 1900 and of the year 2090.

> [!IMPORTANT]
> After this statement, **no table is partitioned**. The function has no
> table name and no column name in it. It is a rule, ready to be used.
> One function can be used by many tables.

## RANGE LEFT or RANGE RIGHT

A row has exactly the value of a boundary. An order of 1 January 2024.
It is on the cut. Which side?

That is the only thing that `LEFT` and `RIGHT` decide.

![The boundary values 10, 20 and 30 with RANGE LEFT and with RANGE RIGHT. With LEFT, 10 is the last value of partition 1. With RIGHT, 10 is the first value of partition 2.](part-4-left-or-right.svg)

With the boundary values `(10, 20, 30)`:

| Partition | `RANGE LEFT` | `RANGE RIGHT` |
|---|---|---|
| 1 | to **10** | to 9 |
| 2 | 11 to **20** | **10** to 19 |
| 3 | 21 to **30** | **20** to 29 |
| 4 | from 31 | from **30** |

- **`LEFT`**: the boundary is the **last** value of the partition on its
  left. Each partition is `<=` its boundary.
- **`RIGHT`**: the boundary is the **first** value of the partition on
  its right. Each partition is `>=` its boundary.

The default, if you write only `AS RANGE`, is `LEFT`.

### For dates, use RIGHT

With `RANGE RIGHT` and the boundary `'20240101'`, partition 2 starts on 1
January. Each partition is one full year. Clean.

With `RANGE LEFT` and the same boundary, 1 January 2024 is the **last**
day of partition 1. The partition of "2024" would start on 2 January.
To get full years with `LEFT`, the boundary must be the last moment of
31 December, and with a time in the column that is hard to write
correctly.

It is the rule from
[WHERE with dates](/learn/foundations/where-with-dates) again: use the
**start of the next period**, not the end of this one.

## Ask the function

`$PARTITION` runs a partition function on a value:

```sql
SELECT $PARTITION.PF_Orders('20240101') AS p;   -- 2
SELECT $PARTITION.PF_Orders('20231231') AS p;   -- 1
SELECT $PARTITION.PF_Orders('20250310') AS p;   -- 3
```

You need no table for this. It is a good way to test a function before
a table uses it.

## Key takeaways

- A **partition function** takes a value and gives a **partition
  number**. It is a list of boundary values.
- ***n* boundary values make *n* + 1 partitions.** There is no hole:
  each value has a partition.
- `(DATE)` is the data type of the values, not a column.
- **`RANGE LEFT`**: a boundary value is the last value of the partition
  on its left. It is the default.
- **`RANGE RIGHT`**: a boundary value is the first value of the
  partition on its right.
- For dates, use **`RANGE RIGHT`** with the first day of each period.
- The function is an object by itself. It partitions no table until a
  scheme and a table use it.
- **`$PARTITION.function(value)`** gives the partition number of a
  value.
