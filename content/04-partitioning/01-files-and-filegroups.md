---
title: "Files and filegroups: where the pages live"
lede: Before a table can be stored in parts, you must know what it is stored in. A database is files on a disk, and the files are put in named groups. This lesson has no partitioning in it. It is the ground that the next lessons stand on.
quiz:
  - q: "Which files does a new SQL Server database have?"
    options:
      - One file for each table
      - A data file and a transaction log file
      - Only a log file
    answer: 1
    why: The data file (.mdf) holds the pages of the tables and indexes. The log file (.ldf) holds a record of each change.
  - q: "What is a filegroup?"
    options:
      - A named group of data files
      - A backup of the database
      - A group of tables
    answer: 0
    why: It is a name. Tables and indexes are created on a filegroup, and their pages go into the data files of that group.
  - q: "Which filegroup does each database have?"
    options:
      - FG_DEFAULT
      - PRIMARY
      - None, until you create one
    answer: 1
    why: PRIMARY always exists. A table that you create with no ON clause goes there.
  - q: "ALTER DATABASE ShopDB ADD FILEGROUP FG_2024; Can a table store rows in FG_2024 now?"
    options:
      - Yes
      - No. The filegroup has no data file yet
      - Only a partitioned table
    answer: 1
    why: A filegroup is only a name. You must add a data file to it with ALTER DATABASE … ADD FILE … TO FILEGROUP.
  - q: "Is the transaction log file in a filegroup?"
    options:
      - Yes, in PRIMARY
      - Yes, in its own filegroup
      - No. Filegroups are for data files only
    answer: 2
    why: The log is managed separately. It has no tables or indexes in it.
  - q: "Which filegroups can you use for a table in Azure SQL Database?"
    options:
      - PRIMARY only
      - As many as you create
      - None
    answer: 0
    why: Azure manages the files. You cannot add filegroups or files, so all the objects are in PRIMARY.
---

# Files and Filegroups: Where the Pages Live

In [Pages](/learn/indexes/pages) you saw that a table is stored in pages
of 8 KB, and that the pages are in "the database file". That was enough
for indexes.

For partitioning it is not enough. You must know that there can be
**more than one file**, and that the files are in **groups**.

Partitioning has five ideas. Each lesson of this section adds one:

| Lesson | The idea |
|---|---|
| This one | Files and filegroups |
| 2 | What a partition is |
| 3 | The partition function |
| 4 | The partition scheme |
| 5 | The partitioned table |
| 6 | Partitioned indexes |

## The files of a database

```sql
CREATE DATABASE ShopDB;
```

On a SQL Server that you install on a computer, this makes two files on
the disk:

| File | What it holds |
|---|---|
| `ShopDB.mdf` | The **data file**. The pages of all the tables and indexes. |
| `ShopDB_log.ldf` | The **transaction log**. A record of each change, so that the engine can undo or repeat it. |

A database can have more data files. By habit, the first one has the
extension `.mdf` and the others have `.ndf`.

## Filegroups

> **Filegroup**: a named group of data files.

![The database ShopDB with four filegroups. PRIMARY holds ShopDB.mdf. FG_2024, FG_2025 and FG_2026 each hold one .ndf file. The log file is separate and is not in a filegroup.](part-1-files-and-filegroups.svg)

The engine does not put a table "in a file". It puts a table **on a
filegroup**, and the pages go into the files of that group.

Why a group, and not the file directly? A name is easier to move. The
administrator can add a file to the group, or put the files on a faster
disk, and no table definition changes.

Three facts:

- Each database has the filegroup **`PRIMARY`**. It holds the first data
  file.
- A filegroup can hold one file or many.
- The **log file is not in a filegroup**.

## Make a filegroup

Two steps. The first one makes the name:

```sql
ALTER DATABASE ShopDB
ADD FILEGROUP FG_2024;
```

The filegroup is empty. No table can store a row in it yet. The second
step gives it a file:

```sql
ALTER DATABASE ShopDB
ADD FILE (
    NAME = 'Orders2024',
    FILENAME = 'D:\SQLData\Orders2024.ndf',
    SIZE = 100MB,
    FILEGROWTH = 50MB
)
TO FILEGROUP FG_2024;
```

| Part | What it is |
|---|---|
| `NAME` | The name of the file inside the database. |
| `FILENAME` | The path on the disk. |
| `SIZE` | How large the file is at the start. |
| `FILEGROWTH` | How much the engine adds when the file is full. |

## A table on a filegroup

The `ON` at the end of a `CREATE TABLE` says which filegroup:

```sql
CREATE TABLE dbo.Orders2024 (
    OrderId   INT,
    OrderDate DATE,
    Amount    DECIMAL(10, 2)
)
ON FG_2024;
```

With no `ON`, the table goes to the default filegroup, which is
`PRIMARY`.

You saw `ON` one time before, in a different place:
`CREATE INDEX … ON school.Scores (PupilID)`. That `ON` names the table.
The `ON` at the **end** of a statement names where the object is stored.

> [!IMPORTANT]
> Filegroups and partitioning are **two separate things**. This table is
> on a filegroup and it is not partitioned. And the next lessons make a
> partitioned table with no extra filegroup.

## Your database: Azure SQL Database

Your `dp-800` database is an Azure SQL Database. Microsoft manages its
files. So:

- You cannot run `ADD FILEGROUP` or `ADD FILE`.
- All the tables and indexes are in **`PRIMARY`**.

This is not a problem for the section. Partitioning works with one
filegroup, and all the examples that you run use `PRIMARY`.

To see the files and the filegroups of a database:

```sql
SELECT fg.name AS filegroup_name, f.name AS file_name, f.type_desc
FROM sys.database_files AS f
LEFT JOIN sys.filegroups AS fg ON fg.data_space_id = f.data_space_id;
```

The log file has `NULL` for the filegroup.

## Key takeaways

- A database is **files**: a data file (`.mdf`), possibly more data
  files (`.ndf`), and a transaction log (`.ldf`).
- A **filegroup** is a named group of data files. Tables and indexes are
  created **on a filegroup**.
- Each database has the filegroup **`PRIMARY`**.
- `ADD FILEGROUP` makes the name. `ADD FILE … TO FILEGROUP` gives it a
  file. You need the two.
- The `ON` at the end of `CREATE TABLE` says which filegroup. With no
  `ON`: `PRIMARY`.
- The log file is not in a filegroup.
- Filegroups and partitioning are separate. Each can be used without the
  other.
- **Azure SQL Database has `PRIMARY` only.**
