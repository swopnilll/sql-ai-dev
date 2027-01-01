---
title: "Decisions that are hard to change"
lede: You can write application code again in an afternoon. You cannot do that with a table that has 200 million rows. This lesson is the map of the section. It shows which database objects there are, which requirement selects each one, what it costs to add one later, and where each one is available.
quiz:
  - q: "Why is the type of a table a more permanent decision than application code?"
    options:
      - "A change must write the stored rows again, with locks and a long run time"
      - "T-SQL cannot be changed after it is deployed"
      - "Azure does not permit ALTER TABLE"
    answer: 0
    why: "Code has no stored data. A table does, and a change of its foundation moves each row."
  - q: "A requirement says: 'Show the price that a product had on any past date.' Which object?"
    options:
      - "A temporal table"
      - "A ledger table"
      - "A columnstore index"
    answer: 0
    why: "Temporal = the engine keeps each old version of a row with the period in which it was valid."
  - q: "A requirement says: 'Prove to an auditor that no person changed a payment row, not even an administrator.' Which object?"
    options:
      - "A ledger table"
      - "A temporal table"
      - "A CHECK constraint"
    answer: 0
    why: "Ledger = proof with hashes. Temporal gives history, but an administrator can change that history."
  - q: "You make a table temporal two years after it went live. What do you have for those two years?"
    options:
      - "No history. The history starts on the day that you turn it on"
      - "The full history, rebuilt from the transaction log"
      - "The history of the last 30 days"
    answer: 0
    why: "The engine can only record changes from the moment that system versioning is on."
  - q: "Which platform does NOT have in-memory tables and ledger tables?"
    options:
      - "SQL database in Microsoft Fabric"
      - "Azure SQL Managed Instance"
      - "SQL Server 2022"
    answer: 0
    why: "In Fabric you cannot create in-memory or ledger tables."
  - q: "In Azure SQL Database, which service tiers have in-memory tables?"
    options:
      - "Premium and Business Critical"
      - "All tiers"
      - "General Purpose and Hyperscale"
    answer: 0
    why: "In-memory OLTP is in Premium (DTU) and Business Critical (vCore). In Managed Instance: Business Critical only."
  - q: "Which object gives one series of numbers to two or more tables?"
    options:
      - "A SEQUENCE"
      - "An IDENTITY column"
      - "A DEFAULT constraint"
    answer: 0
    why: "IDENTITY belongs to one column of one table. A SEQUENCE is its own object, outside the tables."
---

# Decisions That Are Hard to Change

## 1. Code changes fast. Stored data does not

```check
{
  "tag": "Predict",
  "q": "The ordering app has a table dbo.Orders with 200 million rows. Two changes are planned. A: write the C# class that calculates the delivery cost again. B: change dbo.Orders to a different type of table. Which change can disturb the customers for hours?",
  "options": [
    "A. Code is the risky part of an application",
    "B. Each of the 200 million rows must be written again",
    "The two changes cost the same"
  ],
  "answer": 1,
  "hints": ["The class has no stored data. You deploy it, and if it is wrong you deploy the old version.", null, "One of them has to move 200 million rows."],
  "why": "A change of code replaces a file. A change of the foundation of a table moves the data. The engine writes each row again, holds locks, and fills the transaction log."
}
```

![An animated picture with two lanes. Change application code: edit the class, deploy, done in about 10 minutes, and the data is not touched. Change the foundation of a table with 200 million rows: create the new table, copy 200 million rows, swap the names, done after hours, with locks, a large transaction log and a slow application.](obj-1-cost-of-change.svg)

Three words that this section uses all the time:

> **Database object**: a thing that you make with `CREATE` and that
> the database keeps. A table, an index, a constraint, a sequence.
> **Table type**: how the engine stores and protects the rows of a
> table. A standard table, a temporal table, a ledger table, and so on.
> **Migration**: a change of a table that must move or write again
> the rows that are already there.

The special table types are **not** a performance option that you
turn on later. They change what the engine does with each row, each
time. So you select them **before the first row**, from the
requirements.

```check
{
  "tag": "Exam style",
  "q": "A team says: 'We use standard tables now. If the auditors ask for the history of each price, we add it later.' What is the largest risk of this plan?",
  "options": [
    "The history of the time before the change does not exist, and nothing can bring it back",
    "A standard table is slower than a temporal table",
    "ALTER TABLE is not available in Azure SQL Database"
  ],
  "answer": 0,
  "hints": [null, "A temporal table does more work on each update, not less.", "ALTER TABLE is available. The problem is a different one."],
  "why": "The engine records history only from the moment that you turn it on. Data that was overwritten before that moment is gone. This type of cost is worse than time: it cannot be repaired."
}
```

## 2. The map: a requirement selects an object

Before the picture, think about one requirement.

```check
{
  "tag": "Predict",
  "q": "dbo.Products is a standard table. Support asks: 'What was the price of product 42 on 1 November?' The price changed three times after that date. What must the team have built to answer this?",
  "options": [
    "Nothing. A standard table keeps old values",
    "A second table for the old rows, and a trigger on each UPDATE and DELETE that copies the old row into it",
    "A larger data type for the price column"
  ],
  "answer": 1,
  "hints": ["An UPDATE overwrites the value. The old value is gone.", null, "The type holds one value. It does not hold the old values."],
  "why": "With a standard table, you write and maintain the history table and the triggers yourself. A temporal table does this work in the engine, with no trigger and no application code."
}
```

That is the pattern of this full section. For each requirement,
there is an object that makes the **engine** do the work. If you
select the standard table, the work moves to triggers and to the
application.

![An animated map in five groups. Table design: take orders, a rowstore table; a sales report over 200 million order lines, a columnstore index. Specialized tables: the price on a past date, a temporal table; prove that no person changed a payment, a ledger table; thousands of cart writes each second, an in-memory table; customers who bought this also bought, graph tables; read Parquet files in the lake, an external table. Constraints: no order without a customer, no quantity of 0. Advanced features: different attributes for each category, a JSON column; one order number for two tables, a sequence. Partitioning: 5 years of orders and remove the oldest month quickly, a partitioned table.](obj-2-the-map.svg)

The five groups are the five parts of this section. Two of them
already have their own sections:
[Indexes](/learn/indexes/why-an-index) and
[Partitioning](/learn/partitioning/what-is-a-partition).

```check
{
  "tag": "Exam style",
  "q": "The finance team runs a report each morning: the total sales for each product category for the last 3 years. dbo.OrderLines has 200 million rows. The report reads 4 of the 30 columns. Which object fits?",
  "options": [
    "An in-memory table",
    "A columnstore index",
    "A temporal table"
  ],
  "answer": 1,
  "hints": ["In-memory helps many small, fast writes. This is one large read.", null, "There is no question about past versions of a row."],
  "why": "Many rows, few columns, an aggregate: that is analytics. A columnstore index stores each column together, so the engine reads only 4 columns and compresses them well."
}
```

```check
{
  "tag": "Exam style",
  "q": "A payment provider requires that the shop can prove, with cryptography, that the rows in dbo.Payments were not changed after they were written. Which object?",
  "options": [
    "A temporal table",
    "A ledger table",
    "A CHECK constraint"
  ],
  "answer": 1,
  "hints": ["Temporal shows what a row was. It is not proof: a person with sufficient permission can change the history.", null, "A CHECK constraint validates a new value. It does not prove what happened later."],
  "why": "'Prove', 'tamper', 'cryptography', 'compliance' → ledger. 'What was the value on a date', 'audit trail of changes' → temporal."
}
```

```check
{
  "tag": "Exam style",
  "q": "Select the TWO requirements that a constraint solves, and not a special table type.",
  "options": [
    "An order line must always point to an order that exists",
    "The quantity of an order line must be more than 0",
    "The shop must see the stock level of a product on any past date",
    "The recommendation query must follow 'bought together' relationships 3 levels deep"
  ],
  "answer": [0, 1],
  "hints": [null, null, "A past date means history: temporal.", "Relationships that you follow for many levels: graph."],
  "why": "A FOREIGN KEY protects the relationship. A CHECK protects the value. The engine then refuses bad data from each application, not only from yours."
}
```

## 3. Can you add it later?

An architect asks two questions about each decision: *what does it
cost now?* and *what does it cost to change later?*

![A list of eight objects and what it costs to add each one to a table that has rows. A check or foreign key: yes. A temporal table, a columnstore index, partitioning and a larger data type: yes, but you lose time or history. Identity to sequence, an in-memory table and a ledger table: no ALTER, you make a new table and copy.](obj-3-add-it-later.svg)

```check
{
  "tag": "Exam style",
  "q": "dbo.Orders uses an IDENTITY column for OrderID. A new requirement: orders from the web table and from the in-store table must share one series of numbers, and the application must know the number before it inserts the row. What is true?",
  "options": [
    "ALTER the column to remove IDENTITY and attach a SEQUENCE. This is one fast statement",
    "IDENTITY cannot do this. A SEQUENCE can. But the column cannot drop IDENTITY with ALTER, so this is a migration",
    "Use two IDENTITY columns with the same seed"
  ],
  "answer": 1,
  "hints": ["There is no ALTER that removes the IDENTITY property from a column.", null, "Then the two tables make the same numbers. That is a collision, not a shared series."],
  "why": "IDENTITY belongs to one column of one table. A SEQUENCE is its own object: many tables can use it, and NEXT VALUE FOR gives the number before the INSERT. You want to know this on day 1."
}
```

```check
{
  "tag": "Exam style",
  "q": "Which TWO objects need a new table and a copy of all rows, because no ALTER TABLE can change a table that has rows into them?",
  "options": [
    "An in-memory table",
    "A ledger table",
    "A temporal table",
    "A table with a new CHECK constraint"
  ],
  "answer": [0, 1],
  "hints": [null, null, "ALTER TABLE can turn on system versioning. The cost is the lost past, not a copy.", "ALTER TABLE ADD CONSTRAINT does this."],
  "why": "In-memory and ledger are decided at CREATE TABLE. Ledger also cannot be turned off again."
}
```

## 4. Where each object is available

The same T-SQL engine runs in four places. Three of them are from
earlier lessons:
[SQL Server, Azure SQL Database](/learn/foundations/where-the-database-lives)
and
[SQL database in Fabric](/learn/security-and-compliance/what-is-microsoft-fabric).
The fourth is **Azure SQL Managed Instance**: a full SQL Server
instance that Azure manages for you.

| Azure | Nearest in AWS (approximate) |
|---|---|
| SQL Server on a virtual machine | SQL Server on EC2 |
| Azure SQL Managed Instance | RDS for SQL Server (an instance, almost all SQL Server features) |
| Azure SQL Database | No direct match. Think Aurora Serverless: one database as a service |
| SQL database in Microsoft Fabric | No direct match. A SaaS database that copies itself to a data lake |

![A table with four platforms. Temporal table: yes on all four. Columnstore index: yes on all four, but in Azure SQL Database not in Basic and S0 to S2, and in Fabric a clustered columnstore index is created with the table. In-memory table: yes in SQL Server, only Premium and Business Critical in Azure SQL Database, only Business Critical in Managed Instance, no in Fabric. Ledger table: yes from SQL Server 2022, yes in Azure SQL Database and Managed Instance, no in Fabric. Your own filegroups: yes in SQL Server and Managed Instance, PRIMARY only in Azure SQL Database and Fabric.](obj-4-where-it-runs.svg)

So the platform and the service tier are part of the object
decision. An object that is not there cannot be your design.

```check
{
  "tag": "Exam style",
  "q": "A company plans Azure SQL Database in the General Purpose tier. One table takes 20,000 small writes each second, and the design uses a memory-optimized table for it. What must change?",
  "options": [
    "Nothing. Memory-optimized tables are in all tiers",
    "The tier: memory-optimized tables need Premium or Business Critical",
    "The platform: only SQL Server on a virtual machine has them"
  ],
  "answer": 1,
  "hints": ["Look at the row 'In-memory table' in the picture.", null, "Azure SQL Database and Managed Instance have them, in the correct tier."],
  "why": "In-memory OLTP: Premium and Business Critical in Azure SQL Database. Business Critical in Managed Instance. The feature decides the tier, and the tier decides the cost."
}
```

```check
{
  "tag": "Exam style",
  "q": "A team selects SQL database in Microsoft Fabric for a new application. Which requirement does NOT fit this platform?",
  "options": [
    "An audit trail of each price change (temporal table)",
    "Proof with cryptography that payment rows were not changed (ledger table)",
    "A morning report over millions of rows (columnstore index)"
  ],
  "answer": 1,
  "hints": ["Temporal tables are available in Fabric.", null, "Columnstore indexes are available in Fabric."],
  "why": "In SQL database in Fabric you cannot create ledger tables or in-memory tables. If the requirement is fixed, the platform must change."
}
```

## 5. In a real application

The ordering app with the shopping chat bot grows. You are the
architect. Before `CREATE TABLE`, ask five questions for each table:

1. **How is it read?** One order at a time (rowstore), or millions
   of rows in one report (columnstore)?
2. **Must the past stay?** Old versions (temporal)? Proof that
   nothing was changed (ledger)?
3. **How fast do writes arrive?** Thousands each second with
   locks as the limit (in-memory)?
4. **What must never be wrong?** Put it in a constraint, not only
   in the application.
5. **How large in 5 years, and what leaves?** Old data that you
   remove by month (partitioning).

For the app:

| Table | Requirement | Decision |
|---|---|---|
| `dbo.Orders` | Many small reads and writes. Keep 5 years, remove old months | Rowstore, constraints, partitioned by `OrderDate` |
| `dbo.Products` | The chat bot gives a price. Support must see the price on the date of an order | Temporal |
| `dbo.Payments` | The provider wants proof that rows were not changed | Ledger |
| `dbo.Products.Attributes` | Shoes have a size. Laptops have memory | JSON column |

```check
{
  "tag": "Exam style",
  "q": "A customer says: 'Your chat bot told me 59 dollars last Tuesday. Now the order shows 79.' Support must find the price that dbo.Products had last Tuesday. The table has been a standard table from the start. What can support do?",
  "options": [
    "Query dbo.Products FOR SYSTEM_TIME AS OF last Tuesday",
    "Nothing in this table. The old price was overwritten. They need a backup from that day or a log of the application",
    "Read the old price from the clustered index"
  ],
  "answer": 1,
  "hints": ["FOR SYSTEM_TIME works only on a temporal table.", null, "An index holds the current rows. It has no old versions."],
  "why": "This is the cost of the wrong foundation in production. With a temporal table, the answer is one query. With a standard table, it is a restore of a backup."
}
```

```check
{
  "tag": "Exam style",
  "q": "The team wants the chat bot to answer 'customers who bought these gym shoes also bought …', and to follow the relationship from product to customer to product for some levels. Which design keeps this logic in the engine?",
  "options": [
    "Node and edge tables, and a query with MATCH",
    "A JSON column with a list of product IDs",
    "A ledger table of purchases"
  ],
  "answer": 0,
  "hints": [null, "Then the application must read and follow each list. The engine cannot follow the relationships for you.", "Ledger proves that rows did not change. It does not follow relationships."],
  "why": "Relationships that you follow for many levels are a graph. See the lesson on graph queries in Advanced T-SQL for MATCH."
}
```

> [!WARNING]
> **Exam traps**
>
> - "**History**", "the value **on a date**", "audit trail" →
>   **temporal**. "**Prove**", "**tamper**", "cryptography" →
>   **ledger**. They are not the same.
> - "Report", "aggregate", "millions of rows, few columns" →
>   **columnstore**. "Many small writes each second", "latency" →
>   **in-memory**.
> - "Data stays in the lake / in files" → **external table**.
> - "One number series for **more than one table**", or "the number
>   **before** the insert" → **SEQUENCE**, not IDENTITY.
> - In-memory: **Premium / Business Critical** in Azure SQL
>   Database, **Business Critical** in Managed Instance, **not** in
>   Fabric.
> - Ledger: **not** in Fabric. Ledger **cannot be turned off**.
> - Temporal added later: the history **starts on that day**.
> - A standard table where a special type was necessary = you build
>   **triggers and history tables** yourself.

Next: [Who manages what](/learn/database-objects/who-manages-what).
The four platforms are the subject of the next three lessons. Then
the section takes the groups of the map one at a time.

## Key takeaways

- A table type is a foundation. Select it before the first row.
- The requirement selects the object. The object makes the engine
  do the work, so triggers and application code do not have to.
- For each decision, ask what it costs to change later: nothing,
  time, lost history, or a migration.
- The platform and the service tier decide which objects you can
  use at all.
