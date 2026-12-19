---
title: "The partition scheme: where each part is stored"
lede: The function says which partition a row is in. It does not say where that partition is on the disk. A partition scheme is the list that gives each partition a filegroup.
quiz:
  - q: "What does a partition scheme do?"
    options:
      - It divides the rows into partitions
      - It maps each partition of a function to a filegroup
      - It creates the data files
    answer: 1
    why: The function is the rule. The scheme is the storage. It takes the partitions of one function and says where each one goes.
  - q: "Which object must exist before you create a partition scheme?"
    options:
      - The partitioned table
      - The partition function
      - A nonclustered index
    answer: 1
    why: The scheme names the function in AS PARTITION. The order is function, scheme, table.
  - q: "What does ALL TO ([PRIMARY]) mean?"
    options:
      - All the tables go to PRIMARY
      - All the partitions go to the filegroup PRIMARY
      - The scheme has one partition
    answer: 1
    why: The table still has all its partitions. They are all stored in the files of one filegroup.
  - q: "The function has 3 boundary values. The scheme has a list of filegroups, not ALL TO. How many filegroups must be in the list?"
    options:
      - 3
      - 4
      - 1
    answer: 1
    why: One for each partition. 3 boundaries make 4 partitions.
  - q: "Two schemes use the same function. One has ALL TO ([PRIMARY]). The other has four filegroups. What is different?"
    options:
      - Which partition a row goes to
      - Only where each partition is stored
      - The number of partitions
    answer: 1
    why: The rules are in the function, and it is the same. The scheme changes the place and nothing more.
  - q: "Which scheme can you create in Azure SQL Database?"
    options:
      - One with a filegroup for each partition
      - One where all the partitions go to PRIMARY
      - None. Azure SQL Database has no partitioning
    answer: 1
    why: Azure SQL Database has only the filegroup PRIMARY. Partitioning works, with all the partitions there.
---

# The Partition Scheme: Where Each Part Is Stored

You have two things now:

- **Filegroups**: named places for pages
  ([lesson 1](/learn/partitioning/files-and-filegroups)).
- A **partition function**: a rule that gives each row a partition
  number ([lesson 3](/learn/partitioning/partition-function)).

They do not know each other. The function says "partition 3". It does
not say where partition 3 is.

## The idea: a list that connects the two

> **Partition scheme**: an object that maps each partition of one
> partition function to a filegroup.

Think of the filing cabinet again. The function is the rule on the
front: "2025 goes in drawer 3". The scheme says in which room drawer 3
stands.

![Left: ALL TO ([PRIMARY]). The four partitions all go to the filegroup PRIMARY. Right: TO ([PRIMARY], FG_2024, FG_2025, FG_2026). Each partition goes to a different filegroup.](part-5-scheme.svg)

## All the partitions in one filegroup

```sql
CREATE PARTITION SCHEME PS_Orders
AS PARTITION PF_Orders
ALL TO ([PRIMARY]);
```

| Part | What it is |
|---|---|
| `PS_Orders` | The name of the scheme. |
| `AS PARTITION PF_Orders` | The function whose partitions it places. The function must exist. |
| `ALL TO ([PRIMARY])` | All the partitions go to the filegroup `PRIMARY`. |

The brackets around `PRIMARY` are necessary. `PRIMARY` is a reserved
word, as in `PRIMARY KEY`, and the brackets say: this is a name.

The table has four partitions with this scheme. They are four separate
sets of pages. They are in the same files.

> [!NOTE]
> This is the scheme for your `dp-800` database. Azure SQL Database has
> only `PRIMARY`. You get partition elimination and you can empty one
> partition. You cannot put a partition on a different disk.

## One filegroup for each partition

On a SQL Server that you manage, with the filegroups of lesson 1:

```sql
CREATE PARTITION SCHEME PS_Orders_Separate
AS PARTITION PF_Orders
TO ([PRIMARY], FG_2024, FG_2025, FG_2026);
```

The list is in the **order of the partitions**:

| Partition | OrderDate | Filegroup |
|---|---|---|
| 1 | Before 2024 | `PRIMARY` |
| 2 | 2024 | `FG_2024` |
| 3 | 2025 | `FG_2025` |
| 4 | 2026 onwards | `FG_2026` |

The function has 3 boundary values and 4 partitions, so the list must
have **4 filegroups**. With less, the statement fails.

Why would you do this? Each filegroup can have its files on a different
disk. The orders of this year on fast disks. The old years on slow,
cheap ones. And an old filegroup can be made read-only and left out of
the daily backup.

## Same rules, different place

Look at the two schemes. The two use `PF_Orders`.

| | `PS_Orders` | `PS_Orders_Separate` |
|---|---|---|
| The function | `PF_Orders` | `PF_Orders` |
| The partition of an order of March 2025 | 3 | 3 |
| Where partition 3 is | `PRIMARY` | `FG_2025` |

The scheme does not change which partition a row is in. It changes only
**where that partition is stored**.

That is the reason for two objects and not one. The rule and the place
are separate, so you can change one without the other.

## The order of creation

Each object names the one before it.

| Order | You create | It names |
|---|---|---|
| 1 | Filegroups (if you use more than `PRIMARY`) | |
| 2 | The partition function | |
| 3 | The partition scheme | The function, and the filegroups |
| 4 | The table | The scheme. This is the next lesson. |

Still no table is partitioned.

## Key takeaways

- A **partition scheme** maps each partition of one function to a
  **filegroup**.
- The **function** says which partition. The **scheme** says where that
  partition is stored.
- `AS PARTITION function` names the function. It must exist first.
- **`ALL TO ([PRIMARY])`**: all the partitions in one filegroup. The
  only choice in Azure SQL Database.
- **`TO (fg1, fg2, …)`**: one filegroup for each partition, in the order
  of the partitions. The list needs one filegroup for each partition.
- Two schemes on one function divide the rows in the same way. Only the
  place is different.
- The order: filegroups, function, scheme, table.
