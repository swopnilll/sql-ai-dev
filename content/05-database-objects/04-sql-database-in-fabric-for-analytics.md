---
title: "SQL database in Fabric for analytics"
lede: An application writes small rows all day. A report reads millions of rows at once. The two do not like to share one table. SQL database in Microsoft Fabric gives each of them its own copy, and it makes the second copy automatically. This lesson shows mirroring, OneLake and the SQL analytics endpoint, and what they mean for your table design.
quiz:
  - q: "What does automatic mirroring do in a SQL database in Fabric?"
    options:
      - "It copies each change of the tables to OneLake as Delta Parquet files"
      - "It makes a backup each night"
      - "It copies the database to a second region for failover"
    answer: 0
    why: "Inserts, updates and deletes go to OneLake, with no ETL pipeline, no trigger and no configuration."
  - q: "Can you write data through the SQL analytics endpoint?"
    options:
      - "No. It is read-only"
      - "Yes, with INSERT"
    answer: 0
    why: "It is a read-only analytical view of the mirrored data. Writes go to the SQL database."
  - q: "Why does a heavy report on the SQL analytics endpoint not slow down the orders?"
    options:
      - "It reads the Delta Parquet copy in OneLake, not the live tables"
      - "Reports always run at night"
      - "Fabric gives reports a lower priority"
    answer: 0
    why: "Two copies: the live tables for transactions, the copy for analytics."
  - q: "Which engine does SQL database in Fabric use?"
    options:
      - "The same SQL Database Engine as Azure SQL Database"
      - "A Spark engine"
      - "SQL Server 2016"
    answer: 0
    why: "It is built on Azure SQL Database technology. The T-SQL that you know works."
  - q: "What must you set up so that a new table is available in the SQL analytics endpoint?"
    options:
      - "Nothing. It is mirrored automatically"
      - "An ETL pipeline"
      - "A trigger on the table"
    answer: 0
    why: "A table that you create becomes available for analytics with no more work."
  - q: "Which tool exports and imports a Fabric SQL database as a .bacpac or .dacpac?"
    options:
      - "SqlPackage"
      - "The SQL analytics endpoint"
      - "OneLake"
    answer: 0
    why: "SqlPackage gives database portability. Fabric source control gives git integration."
---

# SQL Database in Fabric for Analytics

## 1. Two jobs that do not like each other

```check
{
  "tag": "Predict",
  "q": "It is 12:00 and the ordering app takes 200 orders each minute in dbo.Orders. At the same time, finance starts a report that reads 3 years of dbo.Orders, 200 million rows. The two use the same table in the same database. What is the risk?",
  "options": [
    "None. Reads and writes never affect each other",
    "The report uses CPU, memory and disk that the orders need, so the orders can become slow",
    "The report gets wrong numbers"
  ],
  "answer": 1,
  "hints": ["They share the same machine resources, and sometimes the same locks.", null, "The numbers are correct. The problem is the speed of the other job."],
  "why": "One database has one set of resources. A large read takes them from the small writes."
}
```

> **Operational** work (OLTP): many small reads and writes. "Insert
> one order." Must be fast all the time.
> **Analytical** work: few, very large reads. "Total sales for each
> category for 3 years."

The usual answer is two systems.

> **ETL** (extract, transform, load): a job that copies data from
> the operational database to a second system for analytics. You
> build it, you schedule it, and you repair it.

![An animation with two lanes. Classic: an operational database, an ETL pipeline that runs each night, a data warehouse as a second system, and a report. The report shows yesterday, and you build, run and repair the pipeline. SQL database in Fabric: the SQL database, automatic mirroring that is always on, OneLake with Delta Parquet files, and a report. The report is near real time and there is no pipeline to build.](plat-8-two-systems-or-one.svg)

```check
{
  "tag": "Exam style",
  "q": "A company has an operational database and a data warehouse with a nightly ETL pipeline. Which TWO problems come from this design?",
  "options": [
    "The reports show data that is up to a day old",
    "The team must build and maintain the pipeline",
    "The operational database cannot have indexes",
    "The reports cannot use SQL"
  ],
  "answer": [0, 1],
  "hints": [null, null, "An operational database has indexes as usual.", "A data warehouse is queried with SQL."],
  "why": "A pipeline on a schedule means old data and more things to maintain. These are the two problems that mirroring removes."
}
```

## 2. How Fabric does it

You know from
[What is Microsoft Fabric](/learn/security-and-compliance/what-is-microsoft-fabric)
that a SQL database in Fabric is an item in a workspace, and that
OneLake is the storage of Fabric. The engine is the same SQL
Database Engine as Azure SQL Database. Three new words:

> **Mirroring**: Fabric copies each insert, update and delete from
> your tables to OneLake, automatically and near real time.
> **Delta Parquet**: the file format of the copy. It stores each
> column together, which is good for large reads.
> **SQL analytics endpoint**: a **read-only** T-SQL view of the
> copy. A second door to the same data.

![An animated picture of a Fabric workspace. Step 1: the ordering app writes to the SQL database, the live tables. Step 2: automatic mirroring copies each change to OneLake as Delta Parquet files, with no pipeline and no trigger. Step 3: the SQL analytics endpoint gives a read-only T-SQL view of those files. Step 4: an analyst runs a heavy report on the endpoint, so the report reads the copy and not the live tables.](plat-7-fabric-mirroring.svg)

One database, two doors:

| | SQL database | SQL analytics endpoint |
|---|---|---|
| Reads from | The live tables | The Delta Parquet copy in OneLake |
| Writes | Yes | **No. Read-only** |
| Use it for | The application: orders, payments | Reports and large queries |

```check
{
  "tag": "Exam style",
  "q": "A team creates a new table dbo.Returns in a SQL database in Fabric. What must they do so that analysts can query it through the SQL analytics endpoint?",
  "options": [
    "Build a pipeline that copies the table to OneLake",
    "Nothing. Mirroring makes the table available automatically",
    "Create a trigger that writes each change to a Delta Parquet file"
  ],
  "answer": 1,
  "hints": ["That is the classic design. Fabric removes it.", null, "No trigger is necessary."],
  "why": "No ETL pipeline, no trigger, no extra configuration. Each table that you create is available for analytics."
}
```

```check
{
  "tag": "Exam style",
  "q": "An analyst connects to the SQL analytics endpoint and runs UPDATE dbo.Orders SET Status = 'Closed' WHERE ... What happens?",
  "options": [
    "The update runs and is mirrored back to the SQL database",
    "It fails. The SQL analytics endpoint is read-only",
    "It runs, but only on the copy"
  ],
  "answer": 1,
  "hints": ["Mirroring goes one way: from the database to OneLake.", null, "The copy cannot be changed through the endpoint."],
  "why": "Changes go in through the SQL database. The endpoint only reads."
}
```

## 3. One query across items

Through the SQL analytics endpoint, a query can join your database
with other items of Fabric: a warehouse, a lakehouse, or a second
SQL database. It uses a **three-part name**:
`item.schema.table`.

```sql
-- On the SQL analytics endpoint
SELECT p.Name, SUM(s.Quantity) AS StoreUnits
FROM ShopDb.dbo.Products          AS p   -- the SQL database
JOIN StoreLakehouse.dbo.StoreSales AS s   -- a lakehouse
  ON s.ProductID = p.ProductID
GROUP BY p.Name;
```

```check
{
  "tag": "Exam style",
  "q": "The online orders are in a SQL database in Fabric. The sales of the physical stores are in a Fabric lakehouse in the same workspace. A report needs the two together, with no copy job. How?",
  "options": [
    "A cross-database query with three-part names on the SQL analytics endpoint",
    "A linked server from the SQL database to the lakehouse",
    "Export the two to CSV files and join them in the report"
  ],
  "answer": 0,
  "hints": [null, "Linked servers are a feature of a SQL Server instance. This is not the way in Fabric.", "That is a copy job, and the data is old immediately."],
  "why": "All the items keep their data in OneLake, so the endpoint can read them together with item.schema.table."
}
```

## 4. What else the platform does for you

| Area | What Fabric gives |
|---|---|
| Performance | **Automatic index creation**: it watches the queries and creates indexes with no action from you |
| AI | Semantic (vector) search and RAG in the database |
| Portability | **SqlPackage** for `.bacpac` and `.dacpac` files |
| Source control | **Fabric source control**: git integration |
| API | A **GraphQL** API for the database |

## 5. What it means for your table design

The platform also takes some objects away. From
[the first lesson](/learn/database-objects/decisions-that-are-hard-to-change):

- **No ledger tables** and **no in-memory tables** in a SQL
  database in Fabric.
- A **clustered columnstore index** must be created **with the
  table**. To add it later, you must stop mirroring first.

So the platform decision and the object decision are one decision.

```check
{
  "tag": "Exam style",
  "q": "A design for a SQL database in Fabric has a table dbo.Payments that must be a ledger table, and dashboards that must show sales in near real time with no pipeline. What is the problem?",
  "options": [
    "There is none. Fabric has all the objects of Azure SQL Database",
    "Ledger tables cannot be created in a SQL database in Fabric. One of the two requirements needs a different platform",
    "Mirroring must be turned off for dashboards"
  ],
  "answer": 1,
  "hints": ["Same engine, but not each feature.", null, "The dashboards need mirroring."],
  "why": "A fixed requirement for ledger means that dbo.Payments cannot be in this database. An architect finds this before the first table, not after."
}
```

## 6. In a real application

The shop wants a wall screen: "sales in the last hour, for each
category". The chat bot and the ordering app must stay fast.

With a SQL database in Fabric:

1. The app writes to `dbo.Orders` as usual.
2. Mirroring copies each order to OneLake in near real time.
3. The dashboard reads the SQL analytics endpoint.
4. The chat bot, with its vector search, reads the live tables and
   never competes with the dashboard.

```check
{
  "tag": "Exam style",
  "q": "The wall screen is connected to the SQL database itself, not to the SQL analytics endpoint. Its query scans all of dbo.Orders each 30 seconds. Customers say that the chat bot is slow at busy times. What is the best correction?",
  "options": [
    "Point the dashboard to the SQL analytics endpoint",
    "Turn off mirroring to save resources",
    "Build a nightly ETL pipeline to a warehouse"
  ],
  "answer": 0,
  "hints": [null, "Mirroring is the thing that gives you the second copy.", "Then the screen shows yesterday, and the copy already exists."],
  "why": "Analytical queries belong on the copy. The copy is already there, so the correction is only a different connection."
}
```

> [!WARNING]
> **Exam traps**
>
> - SQL database in Fabric uses the **same engine as Azure SQL
>   Database**.
> - **Mirroring** is **automatic**: no ETL, no triggers, no
>   configuration. To **OneLake**, as **Delta Parquet**.
> - **SQL analytics endpoint** = **read-only**. Writes go to the
>   SQL database.
> - Analytical queries read the **copy**, so they do not slow down
>   transactions.
> - **Three-part names** on the endpoint join the database with a
>   warehouse, a lakehouse, or a second SQL database.
> - **Automatic index creation** is built in.
> - Portability: **SqlPackage** (`.bacpac` / `.dacpac`). Source
>   control: **Fabric git integration**. API: **GraphQL**.
> - No **ledger** and no **in-memory** tables in Fabric.

The next lessons start the first group of the map: the design of a
table, with data types and sizes.

## Key takeaways

- Operational work and analytical work need different copies of
  the data.
- Fabric makes the second copy for you, near real time, in OneLake.
- Two doors: the SQL database to write, the SQL analytics endpoint
  to read large.
- The platform that you select also selects the objects that you
  can use.
