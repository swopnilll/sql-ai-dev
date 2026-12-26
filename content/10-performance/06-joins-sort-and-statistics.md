---
title: "Joins, sorts and statistics in a plan"
lede: The last lesson showed how to read a plan. This lesson is about three things that you find in it. The join operator, the sort, and the statistics that the optimizer used to select them. For each one the exam asks what it tells you and which setting controls it.
quiz:
  - q: "A join has one small input, and the other input has an index on the join column. Which operator does the optimizer usually select?"
    options:
      - "Nested Loops"
      - "Merge Join"
      - "Hash Match"
    answer: 0
    why: "Small + indexed: for each row of the small input, a seek in the other."
  - q: "Two large inputs are sorted on the join column by their indexes. Which join operator?"
    options:
      - "Nested Loops"
      - "Merge Join"
      - "Hash Match"
    answer: 1
    why: "Large + sorted: the engine reads the two lists together in one pass."
  - q: "Two large inputs, not sorted, no index on the join column. Which join operator?"
    options:
      - "Nested Loops"
      - "Merge Join"
      - "Hash Match"
    answer: 2
    why: "Large + not sorted: a hash table in memory."
  - q: "An adaptive join decides between which two operators during the run?"
    options:
      - "Merge Join and Hash Match"
      - "Nested Loops and Hash Match"
      - "Nested Loops and Merge Join"
    answer: 1
    why: "Few rows: Nested Loops. Many rows: Hash Match. Merge Join is not part of it."
  - q: "A query gets a Sort operator with 52 % of the cost because of ORDER BY LastName. What can remove the Sort?"
    options:
      - "A higher MAXDOP"
      - "An index with LastName as the key, so the rows come in order"
      - "WITH (NOLOCK)"
    answer: 1
    why: "An index is a sorted list. If the rows come from it in the right order, no sort is necessary."
  - q: "AUTO_UPDATE_STATISTICS_ASYNC is ON. A query arrives and the statistics are old. What happens?"
    options:
      - "The query waits for the update"
      - "The query runs now with the old statistics. The update runs in the background"
      - "The statistics are not updated"
    answer: 1
    why: "Asynchronous: no wait. The next query gets the new statistics."
  - q: "Which statement updates the statistics of a table now?"
    options:
      - "UPDATE STATISTICS SalesLT.Customer;"
      - "ALTER DATABASE SCOPED CONFIGURATION SET STATISTICS = ON;"
      - "SET STATISTICS XML ON;"
    answer: 0
    why: "UPDATE STATISTICS is the manual update. SET STATISTICS XML ON gives an actual plan. The names are near, the tasks are not."
---

# Joins, Sorts and Statistics in a Plan

In [Query execution plans](/learn/performance/execution-plans) you
learned to read a plan. Now, three things in it that the exam asks
about.

## 1. A sort is expensive

```check
{
  "tag": "Predict",
  "q": "Two queries in one batch have 50 % of the cost each. You add ORDER BY LastName to the second, and there is no index on LastName. What do you expect?",
  "options": [
    "No change. ORDER BY only changes the display",
    "The second query gets most of the cost. The engine must sort all the rows",
    "The first query gets most of the cost"
  ],
  "answer": 1,
  "hints": ["To give the rows in order, the engine must do work: a Sort operator.", null, "The first query did not change."],
  "why": "The plan gets a Sort operator, and a sort of many rows is expensive: CPU and memory. Group and aggregate operations have the same problem."
}
```

An index is a sorted list. If the plan reads the rows from an index
that has the `ORDER BY` column as its key, the rows are already in
order and there is **no Sort operator**.

```check
{
  "tag": "Exam style",
  "q": "A report has ORDER BY OrderDate. The plan shows a Sort operator with 60 % of the cost, and a warning that the sort used tempdb. Which change removes the Sort?",
  "options": [
    "Remove the WHERE clause",
    "Create an index with OrderDate as the key column",
    "Change the isolation level to SNAPSHOT"
  ],
  "answer": 1,
  "hints": ["Then there are more rows to sort.", null, "The isolation level does not change the order of the rows."],
  "why": "Rows that come from an index on OrderDate are in the order of OrderDate. The optimizer does not need to sort them."
}
```

## 2. Three join operators

In T-SQL you write `INNER JOIN` or `LEFT JOIN`. That is the **logical**
join. In the plan you see **how** the engine does it: one of three
operators.

![Nested Loops: one input is small and the other has an index on the join column. Merge Join: the two inputs are large and sorted on the join column. Hash Match: large inputs, not sorted, no index, with a hash table in memory. An adaptive join, from compatibility level 140, reads the first input and then selects Nested Loops for few rows or Hash Match for many rows.](perf-13-three-joins.svg)

```check
{
  "tag": "Exam style",
  "q": "A plan joins Orders (10 million rows) and OrderLines (40 million rows) with a Hash Match that has 70 % of the cost. No table has an index on the join column OrderID. Which change can give a cheaper join?",
  "options": [
    "Create indexes on OrderID in the two tables, so a Merge Join is possible",
    "Set MAXDOP to 1",
    "Turn off AUTO_UPDATE_STATISTICS"
  ],
  "answer": 0,
  "hints": [null, "With one processor the hash join is slower.", "Then the optimizer has worse data to select a plan."],
  "why": "Hash Match = large, not sorted, no index. With an index on the join column the two inputs come sorted, and a Merge Join can read them in one pass."
}
```

### Adaptive join

The optimizer selects the join **before** the query runs, from an
estimate of the rows. If the estimate is wrong, the join is wrong. An
**adaptive join** waits: it reads the first input, counts the rows,
and then selects.

```sql
ALTER DATABASE SCOPED CONFIGURATION
SET BATCH_MODE_ADAPTIVE_JOINS = OFF;          -- for the database

SELECT ... FROM ...
OPTION (USE HINT('DISABLE_BATCH_MODE_ADAPTIVE_JOINS'));   -- for one query
```

```check
{
  "tag": "Exam style",
  "q": "A database came from SQL Server 2014 and is at compatibility level 120. Queries never get an adaptive join. What is the smallest change that makes adaptive joins possible?",
  "options": [
    "Change the compatibility level to 140 or higher",
    "Set MAXDOP to 0",
    "Turn on OPTIMIZE_FOR_AD_HOC_WORKLOADS"
  ],
  "answer": 0,
  "hints": [null, "Parallelism does not turn on the feature.", "That is about the plan cache."],
  "why": "Adaptive joins start at compatibility level 140 (SQL Server 2017). A lower level keeps the old behavior of the optimizer."
}
```

## 3. Statistics

**Statistics**: data about the data. How many rows a table has, and
how frequent each value in a column is. The optimizer uses them to
estimate the rows, and from that it selects scan or seek, and the
join.

Old statistics give a wrong estimate, and a wrong estimate gives a bad
plan. You saw the sign in the last lesson: estimated rows far from
actual rows.

| Database option | Default | Meaning |
|---|---|---|
| `AUTO_CREATE_STATISTICS` | ON | The engine makes statistics for a column when a query needs them |
| `AUTO_UPDATE_STATISTICS` | ON | The engine updates statistics when many rows changed |
| `AUTO_UPDATE_STATISTICS_ASYNC` | OFF | **Who waits** during that update |

![With AUTO_UPDATE_STATISTICS_ASYNC off, the default, the query waits while the statistics are updated, then gets a plan from the new statistics. With it on, the query runs now with a plan from the old statistics, the update runs in the background, and the next query gets the new statistics.](perf-14-statistics-sync-async.svg)

```sql
ALTER DATABASE [dp-800] SET AUTO_UPDATE_STATISTICS_ASYNC ON;

UPDATE STATISTICS SalesLT.Customer;                    -- all statistics of the table
UPDATE STATISTICS SalesLT.Customer IX_Customer_Name;   -- one index only
```

```check
{
  "tag": "Exam style",
  "q": "A table gets millions of new rows each hour. Some times each day, a short query that usually takes 1 second takes 40 seconds and the application times out. At those moments the engine updates the statistics of the table. The statistics must stay automatic. What do you change?",
  "options": [
    "ALTER DATABASE ... SET AUTO_UPDATE_STATISTICS OFF",
    "ALTER DATABASE ... SET AUTO_UPDATE_STATISTICS_ASYNC ON",
    "Run UPDATE STATISTICS before each query"
  ],
  "answer": 1,
  "hints": ["Then the statistics get old and the plans get bad. It is not recommended, and the scenario says 'stay automatic'.", null, "That makes each query wait."],
  "why": "The query waits for a synchronous update. With ASYNC ON, the query runs now with the old statistics and the update runs in the background."
}
```

```check
{
  "tag": "Exam style",
  "q": "After a load of 20 million rows at night, the first reports of the morning have bad plans: estimated rows 100, actual rows 20 million. What do you add at the end of the load job?",
  "options": [
    "UPDATE STATISTICS on the tables that were loaded",
    "SET SHOWPLAN_XML ON",
    "ALTER DATABASE ... SET AUTO_CREATE_STATISTICS OFF"
  ],
  "answer": 0,
  "hints": [null, "That shows a plan. It changes nothing.", "That removes help from the optimizer."],
  "why": "After a large change of data, do not wait for the automatic update. Update the statistics manually, then the first query of the morning gets a good plan."
}
```

> [!WARNING]
> **Exam traps**
>
> - A **Sort** is expensive. An index in the order of the `ORDER BY`
>   removes it.
> - **Nested Loops**: small + indexed. **Merge Join**: large + sorted.
>   **Hash Match**: large + not sorted + no index.
> - **Adaptive join**: Nested Loops **or** Hash Match, selected during
>   the run. Compatibility level **140** or higher. Never Merge Join.
> - `BATCH_MODE_ADAPTIVE_JOINS` is a **database scoped configuration**.
>   For one query: `OPTION (USE HINT('DISABLE_BATCH_MODE_ADAPTIVE_JOINS'))`.
> - The statistics options are `ALTER DATABASE name SET ...`, not
>   scoped configurations.
> - **ASYNC OFF** (default): the query waits, gets new statistics.
>   **ASYNC ON**: the query runs now with old statistics.
> - Do not turn `AUTO_UPDATE_STATISTICS` off as a fix.
> - `UPDATE STATISTICS` (manual update) is not `SET STATISTICS XML ON`
>   (actual plan).
> - **Table Scan** in a plan: the table has no clustered index. An
>   index can help.

Next: [Dynamic management views](/learn/performance/dynamic-management-views),
from one query to the database.

## Key takeaways

- In a plan, a **Sort** and a **Hash Match** with a high cost are the
  two places where an **index** frequently helps.
- The join operator comes from the **size** of the inputs and if they
  are **sorted or indexed**.
- **Statistics** feed all the decisions of the optimizer. Keep them
  automatic, and update them manually after a large load.
- **Async** changes who waits: the query, or nobody.
