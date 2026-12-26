---
title: "Automatic tuning and database settings"
lede: The last lesson was about the size of the database. This lesson is about the settings inside it. Automatic tuning, MAXDOP, optimize for ad hoc workloads and the compatibility level. For each one the exam asks what it does and which statement sets it.
quiz:
  - q: "Which option of automatic tuning is ON by default in Azure SQL Database?"
    options:
      - "CREATE_INDEX"
      - "DROP_INDEX"
      - "FORCE_LAST_GOOD_PLAN"
    answer: 2
    why: "Only FORCE_LAST_GOOD_PLAN is on by default. The two index options are off."
  - q: "What does MAXDOP = 1 mean?"
    options:
      - "A query can use all the processors"
      - "A query uses one processor. There is no parallelism"
      - "One query can run at a time"
    answer: 1
    why: "1 = no parallelism. 0 = all the processors, to a maximum of 64."
  - q: "Which statement sets MAXDOP for all the queries of the database?"
    options:
      - "ALTER DATABASE SCOPED CONFIGURATION SET MAXDOP = 4;"
      - "ALTER DATABASE [dp-800] SET MAXDOP 4;"
      - "OPTION (MAXDOP 4)"
    answer: 0
    why: "MAXDOP is a database scoped configuration. OPTION (MAXDOP 4) is a hint for one query."
  - q: "Which hint is written correctly?"
    options:
      - "OPTION (MAXDOP = 5)"
      - "OPTION (MAXDOP 5)"
      - "WITH MAXDOP 5"
    answer: 1
    why: "The query hint has no equals sign. The database scoped configuration has one."
  - q: "OPTIMIZE_FOR_AD_HOC_WORKLOADS is ON. A query runs for the first time. What does the plan cache keep?"
    options:
      - "The full plan"
      - "A plan stub"
      - "Nothing"
    answer: 1
    why: "First run: a small stub. Second run: the full plan replaces the stub."
  - q: "Which statement changes the compatibility level?"
    options:
      - "ALTER DATABASE SCOPED CONFIGURATION SET COMPATIBILITY_LEVEL = 170;"
      - "ALTER DATABASE [dp-800] SET COMPATIBILITY_LEVEL = 170;"
      - "ALTER SERVER SET COMPATIBILITY_LEVEL = 170;"
    answer: 1
    why: "The compatibility level is an option of ALTER DATABASE ... SET. It is not a database scoped configuration."
  - q: "What is the default backup retention of a SQL database in Fabric?"
    options:
      - "1 day"
      - "7 days"
      - "35 days"
    answer: 1
    why: "The default is 7 days. You can set it from 1 to 35 days."
---

# Automatic Tuning and Database Settings

In [Database configuration](/learn/performance/database-configuration)
you selected the size of the database. This lesson has four settings
**inside** the database. The rule for all of them: change a production
database only for a specific reason, and test first.

## 1. Performance recommendations

In the Azure portal, **Intelligent Performance** shows recommendations
for your database, each with an impact: high, medium or low. You apply
one with a click.

```check
{
  "tag": "Exam style",
  "q": "You made a database one hour ago. The page of performance recommendations is empty. Why?",
  "options": [
    "The service tier is too low",
    "The database needs activity for a day or more before there are recommendations",
    "Recommendations need Business Critical"
  ],
  "answer": 1,
  "hints": ["The tier is not the cause.", null, "The tier is not the cause."],
  "why": "The recommendations come from the workload. With no history, there is nothing to recommend."
}
```

## 2. Automatic tuning

Automatic tuning **applies** the recommendations for you.

```check
{
  "tag": "Predict",
  "q": "An index makes a SELECT faster. Why is 'create indexes automatically' not on by default?",
  "options": [
    "An index has no cost, so there is no reason",
    "Each index makes INSERT, UPDATE and DELETE slower. Too many indexes are bad for performance",
    "Azure SQL Database cannot create an index automatically"
  ],
  "answer": 1,
  "hints": ["Each write must also change each index.", null, "It can. The option is CREATE_INDEX."],
  "why": "An index helps reads and has a cost for writes. So the two index options are off until you turn them on."
}
```

![Three options. FORCE_LAST_GOOD_PLAN, on by default: a query gets slower because its plan changed, and the engine goes back to the last good plan from Query Store. CREATE_INDEX, off by default: creates an index that helps and removes it if there is no gain. DROP_INDEX, off by default: drops duplicate and unused indexes. A database inherits the settings from the server.](perf-3-automatic-tuning.svg)

```sql
ALTER DATABASE [dp-800]
SET AUTOMATIC_TUNING (FORCE_LAST_GOOD_PLAN = ON, CREATE_INDEX = ON);
```

```check
{
  "tag": "Exam style",
  "q": "A query was fast for months. After a statistics update it has a new plan and is 10 times slower. The fix must be automatic, with no change to the code. What do you use?",
  "options": [
    "MAXDOP = 0",
    "Automatic tuning with FORCE_LAST_GOOD_PLAN",
    "Automatic tuning with CREATE_INDEX",
    "A lower compatibility level"
  ],
  "answer": 1,
  "hints": ["More processors do not repair a bad plan.", null, "The problem is a plan that changed, not an index that is missing.", "That changes the behavior of all queries. It is not the automatic fix."],
  "why": "Key words 'the plan changed and the query got slower': plan regression. FORCE_LAST_GOOD_PLAN goes back to the last good plan from Query Store."
}
```

## 3. MAXDOP

**MAXDOP** = maximum degree of parallelism: the maximum number of
processors that **one query** can use at the same time.

![MAXDOP values: 0 means all the processors, to a maximum of 64, and you must avoid it. 1 means no parallelism. 8 is the default in Azure SQL Database. Three places to set it: the database with ALTER DATABASE SCOPED CONFIGURATION SET MAXDOP = 8, one query with OPTION (MAXDOP 5) and no equals sign, and one index operation with WITH (MAXDOP = 4). The query or index value is used before the database value.](perf-4-maxdop.svg)

```check
{
  "tag": "Exam style",
  "q": "A large report uses all the processors. While it runs, small queries of the application time out. MAXDOP of the database is 0. What do you do first?",
  "options": [
    "Keep 0. It is the fastest value",
    "Set MAXDOP to a fixed number, for example the default 8, and test",
    "Set MAXDOP to 64"
  ],
  "answer": 1,
  "hints": ["0 lets one query take all the processors. That is the cause here.", null, "On this database that is the same problem as 0."],
  "why": "0 = no limit. One query takes all the processors and the others wait. Microsoft says to avoid 0."
}
```

```check
{
  "tag": "Exam style",
  "q": "MAXDOP of the database is 8. One nightly query must use only 2 processors. All other queries must stay the same. What do you write?",
  "options": [
    "ALTER DATABASE SCOPED CONFIGURATION SET MAXDOP = 2;",
    "OPTION (MAXDOP 2) at the end of that query",
    "OPTION (MAXDOP = 2) at the end of that query"
  ],
  "answer": 1,
  "hints": ["That changes all the queries of the database.", null, "The hint has no equals sign."],
  "why": "A query hint changes one query, and it is used before the value of the database. No equals sign in the hint."
}
```

To see the current values of the database:

```sql
SELECT name, value FROM sys.database_scoped_configurations;
```

## 4. Optimize for ad hoc workloads

**Ad hoc query**: a query that runs one time, or few times.

The engine keeps the plan of each query in memory, in the **plan
cache**, so the second run does not make the plan again. For a query
that never runs again, that memory is lost.

| `OPTIMIZE_FOR_AD_HOC_WORKLOADS` | First run | Second run |
|---|---|---|
| `OFF` | The full plan goes in the cache | The plan is used again |
| `ON` | A small **plan stub** goes in the cache | The **full plan** replaces the stub |

```sql
ALTER DATABASE SCOPED CONFIGURATION
SET OPTIMIZE_FOR_AD_HOC_WORKLOADS = ON;
```

```check
{
  "tag": "Exam style",
  "q": "An application sends thousands of different queries, and most of them run one time only. The plan cache uses much memory. What do you turn on?",
  "options": [
    "FORCE_LAST_GOOD_PLAN",
    "OPTIMIZE_FOR_AD_HOC_WORKLOADS",
    "MAXDOP = 1"
  ],
  "answer": 1,
  "hints": ["That is for a plan that changed and got slower.", null, "That stops parallelism. It does not change what the cache keeps."],
  "why": "Key words 'run one time' and 'memory of the plan cache': keep only a stub on the first run."
}
```

## 5. Compatibility level

The compatibility level tells the engine to behave as a specific
release of SQL Server. The values go in tens: 100, 110 ... 160, 170.
A higher level gives newer features.

```sql
ALTER DATABASE [dp-800] SET COMPATIBILITY_LEVEL = 170;

SELECT name, compatibility_level FROM sys.databases;
```

```check
{
  "tag": "Exam style",
  "q": "You must find the MAXDOP of the database and its compatibility level. Which TWO views do you read?",
  "options": [
    "sys.database_scoped_configurations for MAXDOP",
    "sys.databases for the compatibility level",
    "sys.databases for MAXDOP",
    "sys.database_scoped_configurations for the compatibility level"
  ],
  "answer": [0, 1],
  "hints": [null, null, "MAXDOP is a database scoped configuration.", "The compatibility level is not a database scoped configuration."],
  "why": "Scoped configurations (MAXDOP, OPTIMIZE_FOR_AD_HOC_WORKLOADS): sys.database_scoped_configurations. Compatibility level: sys.databases."
}
```

```check
{
  "q": "An old database is at level 120. The newest is 170. Do you change it to 170 today on production?",
  "options": [
    "Yes. A higher level is always better",
    "No. Test first. A new level can change the plans of old queries",
    "No. The level can never change"
  ],
  "answer": 1,
  "hints": ["Newer features, but old queries can get different plans.", null, "It can change with ALTER DATABASE."],
  "why": "A higher level gives features, but it also changes the behavior of the optimizer. Test before a change."
}
```

## 6. SQL database in Fabric

Fabric manages almost all of these settings for you. The one setting
to know is the **backup retention**: **7 days** by default, from **1
to 35 days**.

> [!WARNING]
> **Exam traps**
>
> - Automatic tuning defaults: **`FORCE_LAST_GOOD_PLAN` ON**,
>   `CREATE_INDEX` OFF, `DROP_INDEX` OFF. Inherited from the server.
> - `FORCE_LAST_GOOD_PLAN` uses **Query Store**. The key words are "the
>   plan changed, the query got slower".
> - MAXDOP: **0** = all processors (maximum 64), avoid. **1** = no
>   parallelism. **8** = default.
> - `SET MAXDOP = 8` has an equals sign. **`OPTION (MAXDOP 5)` has
>   none.**
> - The query hint is used before the value of the database.
> - Ad hoc ON: first run a **stub**, second run the **full plan**.
> - Two statements, do not mix them:
>   `ALTER DATABASE SCOPED CONFIGURATION SET ...` for MAXDOP and ad hoc.
>   `ALTER DATABASE name SET ...` for automatic tuning and the
>   compatibility level.
> - Fabric: backup retention 7 days, 1 to 35.

Next: [Locks, blocking and deadlocks](/learn/performance/locks-and-blocking),
what happens when two sessions want the same row.

## Key takeaways

- **Automatic tuning** applies recommendations. Only the plan option
  is on by default.
- **MAXDOP** limits the processors of one query. Do not use 0.
- **Optimize for ad hoc workloads** saves memory when queries run one
  time.
- **Compatibility level**: higher gives features, but test first.
- Read the values in `sys.database_scoped_configurations` and
  `sys.databases`.
