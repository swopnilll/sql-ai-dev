---
title: "Query Store"
lede: A DMV shows what runs now, and it forgets at a restart. Query Store is the memory of the database. It keeps each query, each plan that the query had, and how each plan performed. The exam asks when to use it, which report answers a task, and how to force a plan.
quiz:
  - q: "Where does Query Store keep its data?"
    options:
      - "In memory. It is empty after a restart"
      - "In the database. It stays after a restart"
      - "In master"
    answer: 1
    why: "Query Store data is stored in the user database, so it has history. DMVs and the plan cache are in memory."
  - q: "For which of these is Query Store ON by default for a new database?"
    options:
      - "SQL Server 2019"
      - "Azure SQL Database"
      - "SQL Server 2016"
    answer: 1
    why: "On by default: Azure SQL Database, Azure SQL Managed Instance, and SQL Server 2022 or later. Off: SQL Server 2016, 2017, 2019."
  - q: "A query got slower last week after its plan changed. Which report shows it?"
    options:
      - "Regressed Queries"
      - "Overall Resource Consumption"
      - "Query Wait Statistics"
    answer: 0
    why: "Regressed = a query that got worse. The report compares the plans of the query."
  - q: "Which statement turns Query Store on?"
    options:
      - "ALTER DATABASE SCOPED CONFIGURATION SET QUERY_STORE = ON;"
      - "ALTER DATABASE [dp-800] SET QUERY_STORE = ON (OPERATION_MODE = READ_WRITE);"
      - "SET QUERY_STORE ON;"
    answer: 1
    why: "It is an ALTER DATABASE ... SET option, with its settings in parentheses."
  - q: "Which procedure makes a query always use one plan?"
    options:
      - "sp_query_store_force_plan"
      - "sp_updatestats"
      - "sp_query_store_flush_db"
    answer: 0
    why: "sp_query_store_force_plan with @query_id and @plan_id. sp_query_store_unforce_plan removes it."
  - q: "On which column do sys.query_store_plan and sys.query_store_runtime_stats join?"
    options:
      - "query_id"
      - "plan_id"
      - "query_text_id"
    answer: 1
    why: "The runtime statistics are for each plan. text > query on query_text_id, query > plan on query_id, plan > statistics on plan_id."
  - q: "Query Store shows actual_state_desc = READ_ONLY, but you set READ_WRITE. What is the usual cause?"
    options:
      - "The storage of Query Store is full"
      - "The database is in an elastic pool"
      - "MAXDOP is 1"
    answer: 0
    why: "When the data reaches MAX_STORAGE_SIZE_MB, Query Store changes to read-only and stops collecting. Increase the size or clean old data."
---

# Query Store

## 1. Why Query Store

```check
{
  "tag": "Predict",
  "q": "A query was fast on Monday and is slow on Friday. You look at sys.dm_exec_requests and at the plan of today. What can they NOT tell you?",
  "options": [
    "Which plan the query has today",
    "Which plan the query had on Monday, and how fast it was",
    "If the query runs now"
  ],
  "answer": 1,
  "hints": ["The plan of today is there.", null, "sys.dm_exec_requests shows what runs now."],
  "why": "DMVs and the plan cache show the present, and they are empty after a restart. To compare with Monday you need a history. That is Query Store."
}
```

> **Query Store**: a history of queries, their plans and their
> performance, stored **in the database**.

It has three parts:

| Store | Keeps |
|---|---|
| **Plan store** | The execution plans |
| **Runtime stats store** | How each plan ran: executions, duration, CPU, reads |
| **Wait stats store** | What each plan waited for |

One query can have **many plans** in the history. That is the point:
you can see when the plan changed and compare the plans.

## 2. Turn it on

| Product | Query Store for a new database |
|---|---|
| Azure SQL Database, Azure SQL Managed Instance | **ON** |
| SQL Server 2022 and later | **ON** |
| SQL Server 2016, 2017, 2019 | OFF |

```sql
ALTER DATABASE [dp-800]
SET QUERY_STORE = ON (OPERATION_MODE = READ_WRITE);

ALTER DATABASE [dp-800]
SET QUERY_STORE (MAX_PLANS_PER_QUERY = 300, WAIT_STATS_CAPTURE_MODE = ON);

SELECT actual_state_desc, desired_state_desc, max_storage_size_mb
FROM sys.database_query_store_options;
```

| Option | Meaning |
|---|---|
| `OPERATION_MODE` | `READ_WRITE`: collects data. `READ_ONLY`: you can read, it collects nothing |
| `MAX_PLANS_PER_QUERY` | How many plans it keeps for one query |
| `WAIT_STATS_CAPTURE_MODE` | `ON`: also keeps wait statistics |
| `MAX_STORAGE_SIZE_MB` | The size limit of the Query Store data |

```check
{
  "tag": "Exam style",
  "q": "Query Store has no data for the last 3 days. sys.database_query_store_options shows desired_state_desc = READ_WRITE and actual_state_desc = READ_ONLY. What is the cause, and the fix?",
  "options": [
    "Someone turned it off. Run SET QUERY_STORE = ON",
    "The storage is full, so it changed to read-only. Increase MAX_STORAGE_SIZE_MB or remove old data",
    "The compatibility level is too low"
  ],
  "answer": 1,
  "hints": ["Then the desired state would not be READ_WRITE.", null, "Query Store does not depend on the compatibility level."],
  "why": "Desired and actual are different: Query Store changed its mode itself. The usual reason is that it reached the size limit."
}
```

## 3. The reports

In SSMS, the database has a folder **Query Store** with these reports.

![Six reports. A query got slower after its plan changed: Regressed Queries. Which queries use the most CPU, time or reads: Top Resource Consuming Queries. How much the database uses for each hour or day: Overall Resource Consumption. The same query is sometimes fast and sometimes slow: Queries With High Variation. What the queries wait for: Query Wait Statistics. Which plans someone forced: Queries With Forced Plans. Tracked Queries follows one query.](perf-17-query-store-reports.svg)

```check
{
  "tag": "Exam style",
  "q": "The database is at 100 % CPU each afternoon. You must find the 10 queries that used the most CPU in the last 5 hours. Which report?",
  "options": [
    "Regressed Queries",
    "Top Resource Consuming Queries",
    "Queries With Forced Plans"
  ],
  "answer": 1,
  "hints": ["That is for a query that got worse. The task is 'the most CPU'.", null, "That shows plans that someone forced."],
  "why": "Key words 'top' and 'the most': Top Resource Consuming Queries. You select the metric (CPU, duration, reads) and the time."
}
```

```check
{
  "tag": "Exam style",
  "q": "Users say that the application waits much, but the CPU of the database is low. You must find if the queries wait for locks or for I/O. Which TWO things do you need?",
  "options": [
    "WAIT_STATS_CAPTURE_MODE = ON",
    "The report Query Wait Statistics",
    "The report Overall Resource Consumption",
    "MAX_PLANS_PER_QUERY = 0"
  ],
  "answer": [0, 1],
  "hints": [null, null, "It shows duration, CPU and reads for each day. It does not show what a query waited for.", "That is the number of plans in the history."],
  "why": "Query Store must capture the wait statistics, and the report shows them for each wait category: lock, buffer I/O, CPU, memory."
}
```

In the Azure portal, **Query Performance Insight** shows the top
queries of a database. It gets its data from Query Store, so Query
Store must be on.

## 4. Force a plan

A query has two plans in the history: plan 12 was fast, plan 31 is
slow. You can tell the engine to always use plan 12.

```sql
EXEC sp_query_store_force_plan   @query_id = 48, @plan_id = 12;

EXEC sp_query_store_unforce_plan @query_id = 48, @plan_id = 12;
```

In a report, it is the button **Force Plan**.

```check
{
  "tag": "Exam style",
  "q": "After an index change, one important query got a new plan and is 20 times slower. Query Store has the old, fast plan. You must fix it in the next minutes, with no change to the code or to the indexes. What do you do?",
  "options": [
    "Lower the compatibility level of the database",
    "Force the old plan for that query with sp_query_store_force_plan (or the Force Plan button)",
    "Turn Query Store off"
  ],
  "answer": 1,
  "hints": ["That changes all the queries of the database.", null, "Then you lose the history and the fast plan."],
  "why": "Force the plan that was good, for this one query. Later you find the cause and remove the force."
}
```

```check
{
  "q": "In the lesson on automatic tuning, FORCE_LAST_GOOD_PLAN did the same thing automatically. From where does it get the 'last good plan'?",
  "options": [
    "From the plan cache",
    "From Query Store",
    "From sys.dm_exec_requests"
  ],
  "answer": 1,
  "hints": ["The plan cache has only the plan of now.", null, "That view has no history."],
  "why": "Automatic plan correction is Query Store plus a rule: if a plan regressed, force the last good one. So it needs Query Store ON."
}
```

## 5. The catalog views

![sys.query_store_query_text has the text and the key query_text_id. It joins to sys.query_store_query, with one row for each query and the key query_id. That joins to sys.query_store_plan, with one row for each plan, the key plan_id and the column is_forced_plan. The plan joins on plan_id to sys.query_store_runtime_stats and to sys.query_store_wait_stats.](perf-18-query-store-views.svg)

```sql
SELECT TOP (10) t.query_sql_text, q.query_id, p.plan_id, p.is_forced_plan,
       rs.count_executions, rs.avg_duration
FROM sys.query_store_query_text AS t
JOIN sys.query_store_query         AS q  ON q.query_text_id = t.query_text_id
JOIN sys.query_store_plan          AS p  ON p.query_id = q.query_id
JOIN sys.query_store_runtime_stats AS rs ON rs.plan_id = p.plan_id
ORDER BY rs.avg_duration DESC;
```

```check
{
  "tag": "Exam style",
  "q": "You must list the queries that have a forced plan, with the text of each query. Which views do you need?",
  "options": [
    "sys.query_store_plan (is_forced_plan), sys.query_store_query, sys.query_store_query_text",
    "sys.dm_exec_requests and sys.dm_exec_sql_text",
    "sys.query_store_wait_stats only"
  ],
  "answer": 0,
  "hints": [null, "Those show the requests that run now. A forced plan is in Query Store.", "It has plan_id and waits. It has no text and no is_forced_plan."],
  "why": "is_forced_plan is in the plan view. From the plan, go to the query on query_id, then to the text on query_text_id."
}
```

> [!WARNING]
> **Exam traps**
>
> - Query Store data is **in the database** and stays after a restart.
>   DMVs do not.
> - ON by default: **Azure SQL Database**, Managed Instance, SQL Server
>   **2022+**. OFF: 2016, 2017, 2019.
> - `ALTER DATABASE name SET QUERY_STORE = ON (OPERATION_MODE = READ_WRITE)`.
>   Not a scoped configuration.
> - Actual state `READ_ONLY` when you want `READ_WRITE`: the **storage
>   is full**.
> - **Regressed** = got worse after a plan change. **Top Resource
>   Consuming** = the most CPU, time, reads. **High Variation** =
>   sometimes fast, sometimes slow.
> - Wait statistics need `WAIT_STATS_CAPTURE_MODE = ON`.
> - Force: `sp_query_store_force_plan @query_id, @plan_id`.
> - `FORCE_LAST_GOOD_PLAN` and Query Performance Insight **need Query
>   Store**.
> - Joins: text → query on `query_text_id`, query → plan on
>   `query_id`, plan → statistics on **`plan_id`**.

Next: [Query Performance Insight, and which tool to use](/learn/performance/query-performance-insight).

## Key takeaways

- **Query Store** = the history of queries, plans and performance, in
  the database.
- Three stores: **plans**, **runtime statistics**, **wait
  statistics**.
- The task tells you the report: regressed, top resource, high
  variation, wait statistics, forced plans.
- A plan got worse: **force** the good plan, by hand or with automatic
  tuning.
