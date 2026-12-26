---
title: "Query execution plans"
lede: You write what you want. The engine decides how to get it. The execution plan is that decision, drawn as a picture. The exam asks which kind of plan you need, which statement gives it, and what a scan, a seek and a thick arrow tell you.
quiz:
  - q: "You must see the plan of a query that runs for two hours, and you cannot run it now. Which plan?"
    options:
      - "The estimated plan"
      - "The actual plan"
      - "Live query statistics"
    answer: 0
    why: "The estimated plan does not run the query. The other two do."
  - q: "Which statement gives the estimated plan and does not run the query?"
    options:
      - "SET STATISTICS XML ON"
      - "SET SHOWPLAN_XML ON"
      - "DBCC USEROPTIONS"
    answer: 1
    why: "SHOWPLAN = show the plan only. STATISTICS XML runs the query and gives the actual plan."
  - q: "Which plan has the actual number of rows for each operator?"
    options:
      - "The estimated plan"
      - "The actual plan"
    answer: 1
    why: "The actual number is known only after the query ran."
  - q: "What does a thick arrow between two operators show?"
    options:
      - "A high cost of the CPU"
      - "Many rows move between the operators"
      - "A missing index"
    answer: 1
    why: "The thickness is the number of rows."
  - q: "What is the difference between a scan and a seek?"
    options:
      - "A scan reads all the rows. A seek goes to the rows that it needs"
      - "A scan uses an index. A seek does not"
      - "There is no difference"
    answer: 0
    why: "The two can use an index. The scan reads all of it. The seek uses the tree to go directly to the rows."
  - q: "In the actual plan, an operator shows estimated rows = 10 and actual rows = 900 000. What is the usual cause?"
    options:
      - "MAXDOP is too high"
      - "The statistics are old"
      - "The isolation level is too low"
    answer: 1
    why: "The estimate comes from the statistics. A large difference means that the statistics do not describe the data. Update them."
  - q: "You want to see the progress of a long query while it runs. What do you use?"
    options:
      - "The estimated plan"
      - "Live query statistics"
      - "SET SHOWPLAN_XML ON"
    answer: 1
    why: "Live query statistics show the rows that move through each operator during the run."
---

# Query Execution Plans

## 1. What a plan is

SQL says **what** you want. It does not say **how**. The part of the
engine that decides how is the **query optimizer**.

For one query the optimizer makes some possible plans and gives each
one an estimated **cost**. It selects a plan with a low cost. The plan
says:

- in which order it reads the tables
- how it reads each table (all the rows, or only some, with an index)
- how it joins, filters, groups and sorts

To estimate, the optimizer uses **statistics**: how many rows a table
has, and how frequent each value in a column is.

```check
{
  "tag": "Predict",
  "q": "A column IsActive has 1 in 990 000 rows and 0 in 10 000 rows. There is an index on it. Query A: WHERE IsActive = 1. Query B: WHERE IsActive = 0. Do the two get the same plan?",
  "options": [
    "Yes. The text is the same, only the value is different",
    "Not necessarily. For 0 the index is useful (few rows). For 1 a read of all the table can be cheaper",
    "Yes. An index is always used when there is one"
  ],
  "answer": 1,
  "hints": ["The optimizer looks at the data, not only at the text.", null, "To get 99 % of a table through an index is more work than to read all the table."],
  "why": "The statistics tell the optimizer how many rows each value gives. Few rows: seek. Almost all the rows: scan."
}
```

## 2. Estimated, actual, live

![Three kinds of plan. Estimated plan: the query does not run, estimated rows only, SET SHOWPLAN_XML ON. Actual plan: the query runs to the end, estimated and actual rows, SET STATISTICS XML ON. Live query statistics: the query runs and you see the rows move through the plan while it runs.](perf-11-three-plans.svg)

```sql
SET SHOWPLAN_XML ON;      -- from now: plans only, no query runs
GO
SELECT ... ;              -- gives the estimated plan
GO
SET SHOWPLAN_XML OFF;
```

```check
{
  "tag": "Exam style",
  "q": "A DELETE statement removes 2 million rows on production. You must examine its plan, and no row can be deleted. What do you use?",
  "options": [
    "SET STATISTICS XML ON, then the DELETE",
    "SET SHOWPLAN_XML ON, then the DELETE",
    "Include Live Query Statistics, then the DELETE"
  ],
  "answer": 1,
  "hints": ["STATISTICS XML runs the statement. The rows are deleted.", null, "Live statistics need the statement to run."],
  "why": "Only the estimated plan does not run the statement. SHOWPLAN = show the plan, and stop there."
}
```

```check
{
  "tag": "Exam style",
  "q": "You must compare the number of rows that the optimizer expected with the number that the query really read. Which TWO ways give this?",
  "options": [
    "Include Actual Execution Plan, then run the query",
    "SET STATISTICS XML ON, then run the query",
    "Display Estimated Execution Plan",
    "SET SHOWPLAN_XML ON"
  ],
  "answer": [0, 1],
  "hints": [null, null, "It has no actual rows. The query did not run.", "It has no actual rows. The query did not run."],
  "why": "Actual rows exist only after a run. The button and SET STATISTICS XML ON are the two ways to the actual plan."
}
```

## 3. Read a plan

![Read the plan from right to left. A Clustered Index Scan on Customer reads all the rows, cost 78 %, with a thick arrow to the join. An Index Seek on Address goes to the rows that it needs, cost 5 %, with a thin arrow. They meet in a Nested Loops join, then SELECT. Green text above the plan shows a missing index.](perf-12-read-a-plan.svg)

| Operator | Meaning |
|---|---|
| **Table Scan** | Reads all the rows of a table that has **no clustered index** (a heap) |
| **Clustered Index Scan** | Reads all the rows of a table that has a clustered index |
| **Clustered Index Seek** / **Index Seek** | Uses the tree of the index to go to the rows that it needs |
| **Key Lookup** | After a seek in a nonclustered index, goes to the table for the other columns. See [Covering index](/learn/indexes/covering-index) |
| **Nested Loops**, **Hash Match**, **Merge Join** | Three ways to do a join |

```check
{
  "q": "A plan shows 'Clustered Index Scan'. The table has an index, and the plan uses it. Is the query efficient?",
  "options": [
    "Yes. It uses an index",
    "Not necessarily. Scan means that it reads all the rows. The clustered index IS the table",
    "Yes. 'Clustered' means fast"
  ],
  "answer": 1,
  "hints": ["Look at the second word, not the first.", null, "Clustered tells how the table is stored. It does not tell how much is read."],
  "why": "A clustered index scan reads the full table. For a query that needs few rows, you want a seek."
}
```

```check
{
  "tag": "Exam style",
  "q": "A query has WHERE LastName = 'Adams' and returns 3 rows from a table of 5 million. The plan shows a Clustered Index Scan with a very thick arrow, and green text above the plan. What is the most probable fix?",
  "options": [
    "Change MAXDOP to 0",
    "Create the nonclustered index on LastName that the missing index text proposes",
    "Change the isolation level to SERIALIZABLE"
  ],
  "answer": 1,
  "hints": ["More processors make the scan faster, but it still reads 5 million rows for 3.", null, "The isolation level does not change how the rows are found."],
  "why": "A scan with a thick arrow for 3 rows: no useful index. With the index the plan changes to an Index Seek and a thin arrow."
}
```

The missing index text is a proposal, with an estimated impact in
percent. Do not create each one: each index makes writes slower.

## 4. Estimated rows and actual rows

In the actual plan, each operator has the two numbers.

```check
{
  "tag": "Exam style",
  "q": "An operator shows: estimated number of rows 50, actual number of rows 2 000 000. The query is slow. What do you do first?",
  "options": [
    "Update the statistics of the table",
    "Turn on OPTIMIZE_FOR_AD_HOC_WORKLOADS",
    "Use WITH (NOLOCK)"
  ],
  "answer": 0,
  "hints": [null, "That is about the memory of the plan cache.", "That is about locks."],
  "why": "The optimizer made a plan for 50 rows and got 2 million. Its estimate comes from statistics, so the statistics are old or missing: UPDATE STATISTICS."
}
```

## 5. Two queries in one batch

When you run two queries together, each plan shows its **cost
relative to the batch**. For example 50 % and 50 %, or 95 % and 5 %.
Use this to compare two versions of a query.

```check
{
  "q": "You run version A and version B of a query in one batch. The plans show: Query 1 cost 95 %, Query 2 cost 5 %. What does this tell you?",
  "options": [
    "Query 1 ran for 95 % of the time",
    "The optimizer estimates that query 1 is much more expensive than query 2",
    "Query 1 returned 95 % of the rows"
  ],
  "answer": 1,
  "hints": ["The cost is an estimate of the optimizer, not a measured time.", null, "The percent is cost, not rows."],
  "why": "The percent is the ESTIMATED cost, also in an actual plan. It is a good first comparison. To be sure, measure the time."
}
```

> [!WARNING]
> **Exam traps**
>
> - **Estimated plan**: the query does **not** run.
>   `SET SHOWPLAN_XML ON`.
> - **Actual plan**: the query **runs**. `SET STATISTICS XML ON`. Only
>   this one has **actual rows**.
> - **Live query statistics**: progress **while** the query runs.
> - "Include Actual Execution Plan" gives nothing until you run the
>   query.
> - Read **right to left**. **Thick arrow = many rows.**
> - **Scan** = all the rows. **Seek** = the rows that it needs. A
>   clustered index **scan** is a full read of the table.
> - Estimated rows very different from actual rows: **statistics**.
> - The cost percent is an **estimate**, not a time.
> - A missing index is a proposal. Each index has a cost for writes.

Next: [Joins, sorts and statistics in a plan](/learn/performance/joins-sort-and-statistics),
three things that you find in a plan.

## Key takeaways

- The **query optimizer** makes the plan, with **statistics**.
- **Estimated**: no run. **Actual**: run, with actual rows. **Live**:
  during the run.
- In a plan, look for the **highest cost**, the **thickest arrow**,
  and a **scan** where few rows are needed.
- Estimated rows far from actual rows: update the statistics.
