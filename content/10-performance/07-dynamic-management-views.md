---
title: "Dynamic management views"
lede: An execution plan shows one query. A dynamic management view (DMV) shows the database. How much CPU it uses, who is connected, what runs now. The exam gives a task and asks which view you query, and in which database.
quiz:
  - q: "A database was slow 10 minutes ago. You want its CPU use in steps of 15 seconds. Which view?"
    options:
      - "sys.resource_stats"
      - "sys.dm_db_resource_stats"
      - "sys.dm_exec_sessions"
    answer: 1
    why: "sys.dm_db_resource_stats: in the database, one row for each 15 seconds, about 1 hour."
  - q: "You want the CPU use of a database for the last week. Which view, and where?"
    options:
      - "sys.dm_db_resource_stats, in the database"
      - "sys.resource_stats, in master"
      - "sys.dm_exec_requests, in master"
    answer: 1
    why: "sys.resource_stats: in master, one row for each 5 minutes, about 14 days."
  - q: "avg_cpu_percent is 95. 95 percent of what?"
    options:
      - "Of the processors of the physical machine"
      - "Of the limit of the service tier of the database"
      - "Of the CPU use of the server"
    answer: 1
    why: "The values are percentages of the limit of your service tier."
  - q: "Which view has one row for each connection, also one that runs nothing now?"
    options:
      - "sys.dm_exec_sessions"
      - "sys.dm_exec_requests"
      - "sys.dm_tran_locks"
    answer: 0
    why: "Sessions = who is connected. Requests = what runs now."
  - q: "How do you get the text of the query of each request?"
    options:
      - "JOIN sys.dm_exec_sql_text ON sql_handle"
      - "CROSS APPLY sys.dm_exec_sql_text(sql_handle)"
      - "The column query_text of sys.dm_exec_requests"
    answer: 1
    why: "sys.dm_exec_sql_text is a function with a parameter. CROSS APPLY calls it for each row."
  - q: "In sys.dm_exec_sessions, transaction_isolation_level = 2. Which level is it?"
    options:
      - "READ UNCOMMITTED"
      - "READ COMMITTED"
      - "SNAPSHOT"
    answer: 1
    why: "1 read uncommitted, 2 read committed, 3 repeatable read, 4 serializable, 5 snapshot."
---

# Dynamic Management Views

A **dynamic management view (DMV)** is a system view that shows the
state of the engine now. The name tells the area:

| Prefix | Area | Example |
|---|---|---|
| `sys.dm_db_` | The database | `sys.dm_db_resource_stats` |
| `sys.dm_exec_` | Execution: sessions, requests, plans | `sys.dm_exec_requests` |
| `sys.dm_tran_` | Transactions and locks | `sys.dm_tran_locks` |

## 1. How much of the limit does the database use?

```check
{
  "tag": "Predict",
  "q": "Your database has the tier General Purpose, 2 vCores. A view says avg_cpu_percent = 90. You change the tier to 4 vCores, and the workload stays the same. What does the view say now?",
  "options": [
    "90. The workload is the same",
    "About 45. The value is a percent of the limit of the tier, and the limit is now two times larger",
    "180"
  ],
  "answer": 1,
  "hints": ["90 percent of what? Not of the workload.", null, "A percent of a limit cannot be more than 100."],
  "why": "The values are a percent of the limit of your service tier. So a value near 100 for a long time means: tune the queries, or select a higher tier."
}
```

![sys.dm_db_resource_stats: run it in your database, one row for each 15 seconds, keeps about 1 hour, for a problem that happens now. sys.resource_stats: run it in master, one row for each 5 minutes, keeps about 14 days, all the databases of the server with name and tier, for history. For an elastic pool: sys.dm_elastic_pool_resource_stats and sys.elastic_pool_resource_stats.](perf-15-resource-stats.svg)

```sql
-- in dp-800: the last hour
SELECT MAX(avg_cpu_percent) AS max_cpu, AVG(avg_data_io_percent) AS avg_io
FROM sys.dm_db_resource_stats;

-- in master: the last 14 days
SELECT database_name, sku, MAX(avg_cpu_percent) AS max_cpu
FROM sys.resource_stats
GROUP BY database_name, sku;
```

| Column | Percent of the limit for |
|---|---|
| `avg_cpu_percent` | CPU |
| `avg_data_io_percent` | Reads and writes of the data files |
| `avg_log_write_percent` | Writes to the transaction log |
| `avg_memory_usage_percent` | Memory |
| `max_worker_percent`, `max_session_percent` | Requests and sessions at the same time |

```check
{
  "tag": "Exam style",
  "q": "Users said that the database was slow last Tuesday afternoon. Today is Monday. You must find if the CPU was at its limit at that time. What do you query?",
  "options": [
    "sys.dm_db_resource_stats in the database",
    "sys.resource_stats in master",
    "sys.dm_exec_requests in the database"
  ],
  "answer": 1,
  "hints": ["It keeps about 1 hour.", null, "It shows only the requests that run now."],
  "why": "Six days back: only sys.resource_stats has it (about 14 days). You must be connected to master."
}
```

```check
{
  "tag": "Exam style",
  "q": "A bulk load is slow. avg_cpu_percent is 20, avg_data_io_percent is 15, avg_log_write_percent is 100. What is the limit that the load reached?",
  "options": [
    "The CPU",
    "The rate of writes to the transaction log",
    "The memory"
  ],
  "answer": 1,
  "hints": ["20 percent is far from the limit.", null, "There is no memory value in the scenario."],
  "why": "Each INSERT is written to the transaction log, and each tier has a limit for the log rate. 100 percent there: the load cannot go faster in this tier."
}
```

If the database is in an **elastic pool**, the percent in
`sys.resource_stats` is a percent of the limit of the **pool**.

## 2. Who is connected, and what runs now?

![sys.dm_exec_sessions has one row for each session: who is connected. It joins on session_id to sys.dm_exec_requests, which has one row for each request that runs now. With CROSS APPLY, the sql_handle goes to the function sys.dm_exec_sql_text, which returns the text of the query.](perf-16-sessions-requests.svg)

```check
{
  "q": "40 users have the application open. 3 of them run a query at this moment. How many rows do the two views have for these users?",
  "options": [
    "sessions: 40, requests: 40",
    "sessions: 40, requests: 3",
    "sessions: 3, requests: 40"
  ],
  "answer": 1,
  "hints": ["A request exists only while a statement runs.", null, "It is the opposite."],
  "why": "A session is a connection. A request is a statement that runs now. A session with status 'sleeping' has no request."
}
```

```sql
SELECT r.session_id, s.login_name, s.program_name,
       r.status, r.command, r.cpu_time, r.blocking_session_id, t.text
FROM sys.dm_exec_requests AS r
JOIN sys.dm_exec_sessions AS s ON s.session_id = r.session_id
CROSS APPLY sys.dm_exec_sql_text(r.sql_handle) AS t
ORDER BY r.cpu_time DESC;
```

```check
{
  "tag": "Exam style",
  "q": "You must list the requests that run now with the text of each query. You have sys.dm_exec_requests. What do you add?",
  "options": [
    "INNER JOIN sys.dm_exec_sql_text AS t ON t.sql_handle = r.sql_handle",
    "CROSS APPLY sys.dm_exec_sql_text(r.sql_handle) AS t",
    "WHERE text IS NOT NULL"
  ],
  "answer": 1,
  "hints": ["sys.dm_exec_sql_text is a function. It has no rows until you give it a handle.", null, "sys.dm_exec_requests has no column for the text."],
  "why": "A function that needs a value from each row of the left table: CROSS APPLY."
}
```

```check
{
  "tag": "Exam style",
  "q": "A session has blocked others for one hour, but it has NO row in sys.dm_exec_requests. Where do you find its login, its program and the proof that it has an open transaction?",
  "options": [
    "sys.dm_exec_sessions: login_name, program_name, open_transaction_count",
    "sys.resource_stats",
    "sys.dm_db_resource_stats"
  ],
  "answer": 0,
  "hints": [null, "That is the resource use of the database, not sessions.", "That is the resource use of the database, not sessions."],
  "why": "It ran BEGIN TRANSACTION and an UPDATE, then stopped: it is 'sleeping' with open_transaction_count = 1. No request, but the session and its locks stay."
}
```

The column `transaction_isolation_level` is a number:

| 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Not set | Read uncommitted | Read committed | Repeatable read | Serializable | Snapshot |

> [!WARNING]
> **Exam traps**
>
> - `sys.dm_db_resource_stats`: **database**, **15 seconds**, **1
>   hour**.
> - `sys.resource_stats`: **master**, **5 minutes**, **14 days**, has
>   `database_name` and `sku`.
> - The values are a percent of the **limit of the service tier** (or
>   of the **pool**).
> - Near 100 for a long time: tune, or select a higher tier.
> - **Sessions** = who is connected. **Requests** = what runs now. A
>   sleeping session has no request.
> - Query text: **`CROSS APPLY sys.dm_exec_sql_text(sql_handle)`**. It
>   is a function, so not `JOIN`.
> - The session that blocks: `blocking_session_id` in
>   `sys.dm_exec_requests`. The locks: `sys.dm_tran_locks`.
> - `transaction_isolation_level`: **2 = read committed**, 5 =
>   snapshot.

Next: [Query Store](/learn/performance/query-store),
the history that a DMV does not have.

## Key takeaways

- Resource use now: **`sys.dm_db_resource_stats`**. Resource history:
  **`sys.resource_stats`** in `master`.
- Connections: **`sys.dm_exec_sessions`**. Statements that run now:
  **`sys.dm_exec_requests`**.
- Join the two on `session_id`, and get the text with
  **`CROSS APPLY sys.dm_exec_sql_text`**.
- Sort by `cpu_time` to find the request that uses the most CPU.
