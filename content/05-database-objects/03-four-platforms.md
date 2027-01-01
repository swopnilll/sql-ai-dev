---
title: "Four platforms"
lede: Microsoft has four places for the SQL engine in the cloud. SQL Server on an Azure virtual machine, Azure SQL Managed Instance, Azure SQL Database, and SQL database in Microsoft Fabric. Three questions, in a fixed order, select the correct one. The exam gives a requirement and asks for the platform.
quiz:
  - q: "Which platform is IaaS?"
    options:
      - "SQL Server on Azure Virtual Machines"
      - "Azure SQL Managed Instance"
      - "Azure SQL Database"
    answer: 0
    why: "You control the SQL Server instance, its configuration and the operating system."
  - q: "An application uses SQL Server Agent jobs and queries with three-part names between databases. Which PaaS platform fits?"
    options:
      - "Azure SQL Managed Instance"
      - "Azure SQL Database"
    answer: 0
    why: "These are instance-level features. Managed Instance has an instance. SQL Database does not."
  - q: "What does the Managed Instance link use to send changes from SQL Server to Azure?"
    options:
      - "A distributed availability group"
      - "A nightly backup and restore"
      - "An ETL pipeline"
    answer: 0
    why: "The data goes near real time, through a distributed availability group."
  - q: "What does the SQL IaaS Agent extension add to SQL Server on an Azure VM?"
    options:
      - "Automated backups, automated patching, Azure Key Vault integration and tempdb configuration in the portal"
      - "It changes the VM to a PaaS database"
      - "SQL Server Agent jobs"
    answer: 0
    why: "It is an extension on the VM that brings some managed features to IaaS. The platform stays IaaS."
  - q: "An application connects to a serverless Azure SQL Database that can pause. What must the application have?"
    options:
      - "Connection retry logic"
      - "A second database"
      - "A linked server"
    answer: 0
    why: "The first connection after a pause starts the resume. It can fail or be slow."
  - q: "In Managed Instance, which service tier has In-Memory OLTP?"
    options:
      - "Business Critical"
      - "General Purpose"
    answer: 0
    why: "Memory-optimized tables and natively compiled stored procedures: Business Critical only."
  - q: "Which statement about Azure SQL Managed Instance is true?"
    options:
      - "It always runs the newest database engine version, with automatic patching"
      - "You select the SQL Server version when you create it, and it stays at that version"
      - "You install operating system patches yourself"
    answer: 0
    why: "It is PaaS: near 100% compatible with the latest SQL Server Enterprise Edition, and kept up to date for you."
---

# Four Platforms

## 1. The map first

In the [last lesson](/learn/database-objects/who-manages-what),
step 3 was IaaS and step 4 was PaaS. Step 4 has more than one
product. This is how they relate.

```check
{
  "tag": "Predict",
  "q": "You have an old application. It uses 6 databases on one SQL Server, and its queries join tables from one database to tables in a different database. You want PaaS. What is the most important thing that the platform must have?",
  "options": [
    "The largest possible storage",
    "One instance that holds all 6 databases, so that a query can go from one to a different one",
    "A pause when no one uses it"
  ],
  "answer": 1,
  "hints": ["Size was not the problem in the question.", null, "That saves money. It does not make the queries work."],
  "why": "The application was written for a SQL Server instance. The platform must give it an instance. This one idea separates the two PaaS products."
}
```

![An animated decision map. Question 1: do you need the operating system, or a specific version of SQL Server? Yes: SQL Server on an Azure virtual machine. No: question 2. Do you need instance features, SQL Server Agent, cross-database queries, linked servers, Service Broker? Yes: Azure SQL Managed Instance. No: question 3. Must the data be ready for analytics in Fabric with no pipeline? Yes: SQL database in Fabric. No: Azure SQL Database.](plat-4-which-platform.svg)

Ask the questions **from the top**. Each "Yes" costs you more
management work, so you stop at the first one that is true, and you
go down only when it is not.

## 2. SQL Server on Azure Virtual Machines

This is IaaS. You control the SQL Server **instance**, the engine
configuration, and the Windows or Linux operating system below it.

Use it when the application needs a **specific SQL Server
version**, **access to the operating system**, or a configuration
that no PaaS product has.

For high availability, **you** build it: an Always On availability
group or a failover cluster instance. You decide where each replica
is and how failover works.

IaaS does not have to mean "all by hand".

> **SQL IaaS Agent extension**: a small piece of software that
> Azure puts on the VM. It lets the Azure portal manage some tasks
> of the SQL Server on that VM.

| The extension gives you | What it does |
|---|---|
| Automated backups | Azure takes the backups on a schedule |
| Automated patching | Updates are installed in a maintenance window that you set |
| Azure Key Vault integration | Keys for encryption are kept in Key Vault |
| tempdb configuration | Set the tempdb files in the portal |
| SQL best practices assessment | Compares your configuration with the recommended settings |
| I/O performance analysis | Helps to find a storage bottleneck |

```check
{
  "tag": "Exam style",
  "q": "A company runs SQL Server on an Azure VM because the application needs SQL Server 2017. The team wants backups on a schedule and patches in a fixed maintenance window, with the least work, and must stay on the VM. What do they use?",
  "options": [
    "Move to Azure SQL Database",
    "The SQL IaaS Agent extension",
    "A second VM with a copy of the scripts"
  ],
  "answer": 1,
  "hints": ["The version requirement says that they must stay on the VM.", null, "That is more work, not less."],
  "why": "The extension brings automated backups and automated patching to a VM. The platform is still IaaS: the version and the operating system stay yours."
}
```

## 3. Managed Instance or SQL Database: instance or database

The two PaaS products differ in **what you rent**.

> **Instance**: one running SQL Server. It holds many databases,
> and it has services that work across them.
> **Instance-level feature**: a feature that belongs to the
> instance, not to one database.

![Two pictures. Left: Azure SQL Managed Instance in a virtual network. One instance holds the databases ShopDb and StockDb. A query can use a three-part name, StockDb.dbo.Inventory. The instance has SQL Server Agent, linked servers, Service Broker and Database Mail. Right: Azure SQL Database. The logical server is a name, not an instance. There is no three-part name between the databases, no SQL Server Agent, no linked servers, no Service Broker and no Database Mail.](plat-5-instance-or-database.svg)

| | Azure SQL Managed Instance | Azure SQL Database |
|---|---|---|
| You rent | An instance | A database |
| Compatibility | Near 100% with the latest SQL Server Enterprise Edition | The same engine, but no instance features |
| Engine version | Always the newest, patched automatically | Always the newest, patched automatically |
| Network | Inside **your virtual network** | A public endpoint with a firewall, or a private endpoint |
| Best for | **Move** an application that exists | A **new** cloud application |

```check
{
  "tag": "Exam style",
  "q": "An application runs this query: SELECT ... FROM Sales.dbo.Orders AS o JOIN Inventory.dbo.Stock AS s ON ... Sales and Inventory are two databases. The company wants PaaS and does not want to change the code. Which platform?",
  "options": [
    "Azure SQL Database, with the two databases on one logical server",
    "Azure SQL Managed Instance",
    "SQL Server on an Azure VM"
  ],
  "answer": 1,
  "hints": ["A logical server is not an instance. A three-part name between two of its databases does not work.", null, "It works, but it is IaaS. The question asks for PaaS."],
  "why": "Cross-database queries with three-part names are an instance-level feature. Managed Instance has it, with no change of the code."
}
```

```check
{
  "tag": "Exam style",
  "q": "Select the TWO features that are in Azure SQL Managed Instance but NOT in Azure SQL Database.",
  "options": [
    "SQL Server Agent",
    "Linked servers",
    "Automatic patching of the engine",
    "Automatic backups"
  ],
  "answer": [0, 1],
  "hints": [null, null, "The two are PaaS. The two have it.", "The two are PaaS. The two have it."],
  "why": "Instance-level: SQL Server Agent, Service Broker, linked servers, cross-database queries, Database Mail. Patching and backups are PaaS, on the two platforms."
}
```

One more fact for object design: in Managed Instance,
**In-Memory OLTP** (memory-optimized tables and natively compiled
stored procedures) is in the **Business Critical** tier only.

## 4. The Managed Instance link

How do you move a busy SQL Server to Managed Instance with almost
no downtime? You keep the two in sync first.

> **Managed Instance link**: a connection that sends each change
> from a SQL Server to a Managed Instance, near real time. It uses
> a **distributed availability group**.

![An animated picture. A SQL Server in your data centre holds the ordering database and takes the reads and writes. The Managed Instance link, a distributed availability group, sends each change to a read-only copy of the database in Azure SQL Managed Instance. Three uses: read offloading, disaster recovery, and migration with minimal downtime.](plat-6-mi-link.svg)

```check
{
  "tag": "Exam style",
  "q": "A company has SQL Server in its own data centre. The orders must stay there for now. The monthly reports make that server slow, and the company wants to run them in Azure on data that is almost current. What do they use?",
  "options": [
    "A backup each night, restored in Azure SQL Database",
    "The Managed Instance link, and run the reports on the copy in Managed Instance",
    "A linked server from Azure SQL Database to the data centre"
  ],
  "answer": 1,
  "hints": ["Then the data is a day old, and it is a full restore each night.", null, "Azure SQL Database has no linked servers. And the report would still read the busy server."],
  "why": "SQL Server on-premises + near real time + reads in Azure = Managed Instance link. This is also a hybrid cloud."
}
```

## 5. Azure SQL Database

The default for a new application. One database as a service, with
built-in high availability and a **99.99%** uptime SLA. You saw its
choices in
[Database configuration](/learn/performance/database-configuration).
Four of them change how you design:

| Feature | What it is | What it means for your design |
|---|---|---|
| **Hyperscale** tier | Storage grows as the data grows, with no size that you set. You pay for what you use. Add read replicas fast | A very large table is possible. Send read-only queries to a replica |
| **Serverless** compute | Compute scales with the load and **pauses** when idle. You pay only storage while it is paused | The application needs **connection retry logic**. A long transaction stops the pause |
| [Automatic tuning](/learn/performance/tuning-and-scoped-configurations) | The service studies the workload, and recommends or creates indexes. It also corrects a plan that got slower | It helps a good design. It does not repair a bad table design |
| Built-in high availability | 99.99% SLA, with no replica set-up by you | Your time goes to performance and data integrity |

```check
{
  "tag": "Exam style",
  "q": "A test database is serverless and pauses at night. Each morning the first request of the application fails with a connection error. What is the recommended correction?",
  "options": [
    "Add connection retry logic to the application",
    "Change the tier to Business Critical",
    "Keep one transaction open all night"
  ],
  "answer": 0,
  "hints": [null, "That stops the pause and removes the saving. The problem has a cheaper answer.", "That prevents the pause, and it holds locks. It is the thing to avoid."],
  "why": "A connection request resumes the database automatically, but the resume takes time. Retry logic handles the delay. Long-running transactions prevent the pause, so avoid them."
}
```

The fourth platform, SQL database in Microsoft Fabric, has its own
idea: a copy for analytics that makes itself. That is the
[next lesson](/learn/database-objects/sql-database-in-fabric-for-analytics).

## 6. In a real application

The shop of the ordering app has grown. It now has four systems.

| System | The key requirement | Platform |
|---|---|---|
| The ordering app and the chat bot | New. Nothing special | Azure SQL Database |
| The old warehouse system | 5 databases, SQL Server Agent jobs, cross-database queries | Azure SQL Managed Instance |
| The cash register software | The vendor supports only SQL Server 2016, and installs a Windows service | SQL Server on an Azure VM |
| Sales dashboards | The sales must show in reports in near real time, with no pipeline | SQL database in Fabric |

```check
{
  "tag": "Exam style",
  "q": "The team wants to put the old warehouse system on Azure SQL Database 'because it is the simplest platform'. The system has 14 SQL Server Agent jobs and uses Database Mail. What is the result?",
  "options": [
    "It works. Azure SQL Database has all SQL Server features",
    "The jobs and the mail must be built again in a different way, because Azure SQL Database has no SQL Server Agent and no Database Mail",
    "It works after a change of the service tier"
  ],
  "answer": 1,
  "hints": ["It has the same engine for one database, not the instance around it.", null, "No tier of Azure SQL Database adds an instance."],
  "why": "The simplest platform to run can be the most expensive one to move to. For an application that exists, count the instance-level features first."
}
```

> [!WARNING]
> **Exam traps**
>
> - "**Specific version**", "**operating system** access" →
>   **SQL Server on Azure VM** (IaaS).
> - "**SQL Server Agent**", "**cross-database** queries",
>   "**linked servers**", "**Service Broker**", "**Database Mail**",
>   "near 100% compatible", "lift and shift" → **Managed Instance**.
> - Managed Instance is in **your virtual network**, and always on
>   the **newest** engine.
> - **Managed Instance link** = **distributed availability group**,
>   near real time. For hybrid, read offloading, disaster recovery,
>   migration with minimal downtime.
> - **SQL IaaS Agent extension** = automated backups and patching,
>   Key Vault, tempdb, for a **VM**. It is not SQL Server Agent.
> - **Serverless** → **retry logic**; no long-running transactions.
> - **Hyperscale** → no fixed maximum size, fast read replicas.
> - In-Memory OLTP in Managed Instance → **Business Critical**.

Next: [SQL database in Fabric for analytics](/learn/database-objects/sql-database-in-fabric-for-analytics).

## Key takeaways

- Three questions, from the top: operating system or version,
  instance features, analytics in Fabric.
- A VM gives all control and all the work. The SQL IaaS Agent
  extension takes some of the work.
- Managed Instance = an instance. SQL Database = a database.
- For an application that exists, the instance-level features
  decide. For a new one, start with Azure SQL Database.
