---
title: "Query Performance Insight, and which tool to use"
lede: Query Performance Insight is Query Store with charts, in the Azure portal. This short lesson shows what it has, what it needs, and then puts the four tools of this section side by side, because the exam asks which tool answers a task.
quiz:
  - q: "Where is Query Performance Insight?"
    options:
      - "In SSMS, in the folder Query Store"
      - "In the Azure portal, in the database, below Intelligent Performance"
      - "In sys.dm_db_resource_stats"
    answer: 1
    why: "It is a page of the database in the Azure portal. It needs no tool on your computer."
  - q: "From where does Query Performance Insight get its data?"
    options:
      - "From Query Store"
      - "From the plan cache"
      - "From Azure Monitor only"
    answer: 0
    why: "It reads from Query Store. If Query Store is off or read-only, it has no new data."
  - q: "Which tab shows the top queries by duration?"
    options:
      - "Resource Consuming Queries"
      - "Long Running Queries"
      - "Recommendations"
    answer: 1
    why: "Long running = duration. Resource consuming = CPU, data I/O, log I/O."
  - q: "You must force a plan for one query. Which tool?"
    options:
      - "Query Performance Insight"
      - "Query Store"
      - "sys.resource_stats"
    answer: 1
    why: "Query Performance Insight shows. Query Store can force a plan."
  - q: "You must find which session blocks an UPDATE at this moment. Which tool?"
    options:
      - "Query Performance Insight"
      - "DMVs: sys.dm_exec_requests and sys.dm_tran_locks"
      - "The estimated execution plan"
    answer: 1
    why: "'At this moment' = DMVs. The other tools show history, or one query."
---

# Query Performance Insight, and Which Tool to Use

## 1. Query Store, with charts, in the portal

In the Azure portal: your database, then **Intelligent Performance**,
then **Query Performance Insight**.

| Tab | Shows |
|---|---|
| **Resource Consuming Queries** | The top 5 queries by **CPU**, **data I/O** or **log I/O** |
| **Long Running Queries** | The top queries by **duration**, for the last 24 hours |
| **Custom** | You select the metric, the time period (to one month) and the number of queries |

You can select a query to see its text and its history. The link
**Recommendations** goes to the performance recommendations of
[Automatic tuning and database settings](/learn/performance/tuning-and-scoped-configurations).

```check
{
  "tag": "Predict",
  "q": "The page shows the top queries of the last week. A DMV keeps one hour, and the plan cache is empty after a restart. From where can the data come?",
  "options": [
    "From sys.dm_db_resource_stats",
    "From Query Store",
    "From the transaction log"
  ],
  "answer": 1,
  "hints": ["That keeps about 1 hour, and it has no queries, only percentages.", null, "The log keeps changes of data, not the performance of queries."],
  "why": "Only Query Store has a history of queries. Query Performance Insight is a portal page on top of Query Store."
}
```

```check
{
  "tag": "Exam style",
  "q": "A manager has access to the Azure portal only. No SSMS, and no T-SQL knowledge. The manager must see which queries used the most CPU in the last week. What do you recommend?",
  "options": [
    "sys.dm_exec_requests",
    "Query Performance Insight",
    "SET STATISTICS XML ON"
  ],
  "answer": 1,
  "hints": ["That needs T-SQL, and it shows only what runs now.", null, "That needs a query tool and gives the plan of one query."],
  "why": "Key words 'portal only' and 'top queries': Query Performance Insight."
}
```

```check
{
  "tag": "Exam style",
  "q": "Query Performance Insight shows no data for a database. The database has had a workload for weeks. What do you examine first?",
  "options": [
    "MAXDOP of the database",
    "The state of Query Store: it must be ON and in the mode READ_WRITE",
    "The backup storage redundancy"
  ],
  "answer": 1,
  "hints": ["Parallelism does not change what the page can show.", null, "Backups are not related to this page."],
  "why": "No Query Store data, no charts. Query Store can be off, or read-only because its storage is full."
}
```

## 2. Which tool for which question

![Execution plan: how does this one query run. DMVs: what happens now. Query Store: what happened before, and it can force a plan. Query Performance Insight: the top queries in charts in the Azure portal, from Query Store data, for Azure SQL Database only.](perf-19-which-tool.svg)

```check
{
  "tag": "Exam style",
  "q": "Match the task to the tool. A query takes 30 seconds. You have its text. You must find if it does a scan or a seek on the table Orders.",
  "options": ["Query Performance Insight", "An execution plan", "sys.resource_stats", "Query Wait Statistics"],
  "answer": 1,
  "hints": ["It shows which queries are expensive, not how one runs.", null, "That is resource use of the database.", "That shows what queries wait for."],
  "why": "'How does this query run' = the execution plan."
}
```

```check
{
  "tag": "Exam style",
  "q": "A query was fast for a year. Since Monday it is slow. Nothing changed in the code. You must find if its plan changed on Monday, and go back to the old plan. Which tool does the two tasks?",
  "options": ["DMVs", "Query Store", "Query Performance Insight", "The estimated execution plan"],
  "answer": 1,
  "hints": ["DMVs have no history of plans.", null, "It can show that the query got slower. It cannot force a plan.", "It shows the plan of today only."],
  "why": "History of plans, and force a plan: Query Store (the report Regressed Queries, then Force Plan)."
}
```

```check
{
  "tag": "Exam style",
  "q": "At this moment, users say that all the database is slow. You must find, in the next minute, if the database is at the CPU limit of its service tier. What do you query?",
  "options": [
    "sys.dm_db_resource_stats in the database",
    "sys.query_store_plan",
    "sys.resource_stats in master"
  ],
  "answer": 0,
  "hints": [null, "That has plans, not the use of the CPU limit.", "It has one row for each 5 minutes, and the newest rows come late. For 'now', use the 15-second view."],
  "why": "'Now' and 'percent of the limit': sys.dm_db_resource_stats, one row for each 15 seconds."
}
```

> [!WARNING]
> **Exam traps**
>
> - Query Performance Insight: **Azure portal**, **Azure SQL
>   Database**, data from **Query Store**.
> - **Resource Consuming Queries**: CPU, data I/O, log I/O. **Long
>   Running Queries**: duration.
> - It **shows**. To **force a plan**, use Query Store.
> - "Now" → **DMVs**. "History" → **Query Store**. "How does one query
>   run" → **execution plan**. "Portal, charts, top queries" → **Query
>   Performance Insight**.

## Key takeaways

- **Query Performance Insight** = the top queries of a database, as
  charts in the portal, with no tool to install.
- It needs **Query Store** ON and collecting.
- Read the task for the key word: **now**, **before**, **how**, or
  **portal**.
