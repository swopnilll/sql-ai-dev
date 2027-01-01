---
title: "Who manages what"
lede: The SQL engine is the same in each place where it runs. The difference is who does the work below it, the hardware, the operating system, the patches and the backups. This lesson starts with a server in your own building and goes up four steps to a database that you only rent. The words on-premises, private cloud, IaaS, PaaS and hybrid cloud get an exact meaning.
quiz:
  - q: "What does on-premises mean?"
    options:
      - "The hardware is in a building of your company, and your company runs it"
      - "The database is in Azure, in a private network"
      - "The database has a premium service tier"
    answer: 0
    why: "Premises = your buildings. Your company buys, places and repairs the machines."
  - q: "What is the difference between a physical server and a private cloud?"
    options:
      - "A private cloud adds a virtualization layer, so the hardware is cut into virtual machines. Your company still owns all of it"
      - "A private cloud is hardware that Microsoft owns"
      - "A private cloud has no operating system"
    answer: 0
    why: "Private = yours. Cloud = you get a new virtual machine in minutes. The owner of the hardware does not change."
  - q: "SQL Server on an Azure virtual machine. Who patches the operating system?"
    options:
      - "You"
      - "Microsoft, always"
    answer: 0
    why: "That is IaaS. Microsoft manages the hardware and the virtualization. The operating system and SQL Server are yours."
  - q: "Azure SQL Database. Who installs the updates of the database engine?"
    options:
      - "Microsoft"
      - "You, in a maintenance window that you plan each month"
    answer: 0
    why: "That is PaaS. Microsoft manages all layers below the database."
  - q: "On each of the four steps, which layer do you always manage?"
    options:
      - "The tables, indexes, constraints and data"
      - "The operating system"
      - "The backups"
    answer: 0
    why: "No platform designs your tables for you. That is why database object design is the skill that stays."
  - q: "A company keeps its payroll database in its own building and runs a new web shop on Azure SQL Database. What is this?"
    options:
      - "A hybrid cloud"
      - "A private cloud"
      - "IaaS"
    answer: 0
    why: "Hybrid = a mix of on-premises and public cloud."
---

# Who Manages What

## 1. Start with no cloud at all

The shop of the ordering app is new. The owner wants a SQL Server
database, and puts a server in the back room.

```check
{
  "tag": "Predict",
  "q": "The server is bought and stands in the back room, with power. Which of these is still between the owner and the first CREATE TABLE?",
  "options": [
    "Nothing. A server comes with a database",
    "Install an operating system, lay out the disks, and install and configure SQL Server",
    "Only a connection string"
  ],
  "answer": 1,
  "hints": ["A new server is only hardware.", null, "A connection string points to a SQL Server that runs. There is none."],
  "why": "A database engine needs an operating system, storage and an installation. Each one is work, and each one must be kept up to date."
}
```

![An animated picture with two lanes. A database on your own physical server needs six steps: buy a server, install the operating system, lay out storage, install SQL Server, run it each day, and add a second server for high availability. That is weeks before the first CREATE TABLE. A database as a service needs three: create the database, it is ready in minutes, change the size later.](plat-2-what-it-takes.svg)

> **On-premises**: the hardware is in a building of your company,
> and your company runs it. "Premises" means your buildings.
> **Physical server** (bare metal): one real machine. SQL Server is
> installed directly on its operating system.
> **High availability**: a second copy that takes over when the
> first machine fails.

Two costs are easy to miss:

- **Step 5 never ends.** Patches, backups, monitoring and broken
  disks are work for each week of the life of the server.
- **The size is fixed.** You buy for the busiest day of the year.
  On all other days, most of the machine does nothing.

```check
{
  "tag": "Exam style",
  "q": "The shop has one physical server. On Black Friday the load is 10 times the usual load, for 2 days of the year. The owner wants no slow orders on that day. With only on-premises hardware, what must the owner do?",
  "options": [
    "Buy hardware for 10 times the load, and let it do almost nothing for 363 days",
    "Change the size of the server for 2 days, then change it back",
    "Nothing. A physical server scales automatically"
  ],
  "answer": 0,
  "hints": [null, "You cannot add CPUs to a box for 2 days and give them back.", "Hardware has a fixed size."],
  "why": "On-premises, capacity is a purchase. In a cloud service, capacity is a setting."
}
```

## 2. Private cloud: your hardware, cut into pieces

A company with 40 applications does not want 40 physical servers
that do almost nothing. So it adds one layer of software.

> **Virtualization**: software (Hyper-V, VMware) that cuts one
> physical machine into more than one **virtual machine (VM)**.
> Each VM has its own operating system and thinks that it is a
> full machine.
> **Private cloud**: a pool of your own servers with a
> virtualization layer. Your teams get a new VM in minutes.
> **Appliance**: hardware and software that you buy as one box,
> made for one task.

![An animation. Three physical servers are at the bottom, with a virtualization layer on top, and four virtual machines on top of that. Each virtual machine has its own operating system and SQL Server. Physical server 2 fails, and virtual machine C is started again on physical server 3. On the right, an appliance: hardware and software bought as one box for one task.](plat-3-private-cloud.svg)

```check
{
  "tag": "Exam style",
  "q": "A company changes from physical servers to a private cloud. Which task does the company NOT lose?",
  "options": [
    "Waiting weeks for a new database server",
    "Buying, paying for and repairing the hardware",
    "One SQL Server for each physical machine"
  ],
  "answer": 1,
  "hints": ["A new VM takes minutes. This problem is gone.", null, "One machine now holds many VMs. This limit is gone."],
  "why": "'Private' says who owns it: you. The virtualization makes the hardware easy to use. It does not make it free, and it adds one more layer for you to manage."
}
```

## 3. The ladder: four steps

Now the same idea, but the hardware is in a building of Microsoft.

> **Public cloud**: the hardware belongs to a provider (Azure, AWS).
> You rent a part of it.
> **IaaS** (infrastructure as a service): you rent a **virtual
> machine**. All that is on the VM is yours to manage.
> **PaaS** (platform as a service): you rent a **database**. The
> machine, the operating system and the engine are not your work.
> **Hybrid cloud**: some systems on-premises and some in the
> public cloud, connected.

```check
{
  "tag": "Predict",
  "q": "You rent a virtual machine in Azure and install SQL Server on it. A security update for Windows Server is released. Who installs it?",
  "options": [
    "Microsoft. The VM is in Azure",
    "You. You rented a machine, and the operating system on it is yours",
    "No one. A VM in Azure needs no updates"
  ],
  "answer": 1,
  "hints": ["Microsoft looks after the hardware and the virtualization below the VM. What is on the VM?", null, "An operating system always needs updates."],
  "why": "IaaS stops at the virtual machine. From the operating system up, the work is yours."
}
```

![An animated table. Four steps from left to right: a physical server and a private cloud, on-premises; SQL Server on an Azure virtual machine and Azure SQL, in Azure. Six layers: tables and data; SQL Server; backups and high availability; operating system; virtual machines; hardware and building. On the physical server and the private cloud, you manage all of them. On the Azure virtual machine, Microsoft manages the hardware and the virtual machines. On Azure SQL, Microsoft manages all layers except the tables and data. Hybrid cloud is a mix of the two sides.](plat-1-the-ladder.svg)

In AWS you know this picture as the **shared responsibility
model**. The nearest matches (approximate):

| Step | Azure | AWS |
|---|---|---|
| 3. IaaS | SQL Server on Azure Virtual Machines | SQL Server on EC2 |
| 4. PaaS | Azure SQL Managed Instance | RDS for SQL Server |
| 4. PaaS | Azure SQL Database | Aurora Serverless in style. No exact match |

Step 4 has two products. The
[next lesson](/learn/database-objects/four-platforms) shows the
difference.

```check
{
  "tag": "Exam style",
  "q": "A team uses Azure SQL Database. Which TWO tasks stay with the team?",
  "options": [
    "Design the tables, indexes and constraints",
    "Write and tune the queries",
    "Install the operating system patches",
    "Install the updates of the database engine"
  ],
  "answer": [0, 1],
  "hints": [null, null, "PaaS: the operating system is not yours.", "PaaS: the engine is updated for you."],
  "why": "PaaS: Azure manages all that is below the database. You keep the part that is specific to your application: the schema, the data and the queries."
}
```

```check
{
  "tag": "Exam style",
  "q": "A hospital must keep its patient database in its own building. Its new appointment app runs on Azure SQL Database and reads some data from the hospital. Which term describes this?",
  "options": [
    "Private cloud",
    "Hybrid cloud",
    "PaaS"
  ],
  "answer": 1,
  "hints": ["A private cloud is only the on-premises part.", null, "PaaS is one of the two parts, not the mix."],
  "why": "On-premises + public cloud, connected = hybrid cloud."
}
```

## 4. Less work has a price: less control

Each step to the right gives work to Microsoft. It also gives
**decisions** to Microsoft.

| You want | Step 3, a VM | Step 4, PaaS |
|---|---|---|
| An exact, older version of SQL Server | Yes | No. The engine is always the newest |
| A setting of the operating system, or software next to SQL Server | Yes | No. There is no operating system for you |
| No patches, no backup jobs, no failover set-up | No. They are your work | Yes |

```check
{
  "tag": "Exam style",
  "q": "A vendor supports its accounting software only on SQL Server 2016, and its installer puts a Windows service on the same machine. The company wants to move it to Azure. Which step of the ladder fits?",
  "options": [
    "Step 4, PaaS: Azure SQL Database",
    "Step 3, IaaS: SQL Server on an Azure virtual machine",
    "No step. It must stay on-premises"
  ],
  "answer": 1,
  "hints": ["PaaS gives you no choice of version and no operating system.", null, "A VM in Azure is a full machine. The software does not know the difference."],
  "why": "'A specific version' and 'access to the operating system' are the two key phrases for IaaS."
}
```

## 5. In a real application

The ordering app is new. No old software, no special version. So
it runs on step 4, and the team never touches a server.

That changes where the skill is. On a physical server, a database
person spends much of the week on the machine. On PaaS, the machine
is gone, and **the design of the database objects is the work that
stays**: tables, data types, indexes, constraints. That is the
subject of this section.

```check
{
  "tag": "Exam style",
  "q": "The ordering app runs on Azure SQL Database. The chat bot is slow because a query scans all of dbo.Products. Who corrects this?",
  "options": [
    "Microsoft. Performance is part of a managed service",
    "The team. The tables, the indexes and the queries are theirs on each step of the ladder",
    "No one. A PaaS database cannot be tuned"
  ],
  "answer": 1,
  "hints": ["Microsoft keeps the platform fast and available. It does not know what your query must return.", null, "You can create indexes and change queries on PaaS."],
  "why": "The top layer never moves to Microsoft. Azure can help with advice and automatic tuning, but the design is yours."
}
```

> [!WARNING]
> **Exam traps**
>
> - **On-premises** = your building. **Private cloud** is also
>   your hardware, with virtualization.
> - **IaaS** = SQL Server on an **Azure VM**. You manage the
>   **operating system and SQL Server**.
> - **PaaS** = Azure SQL Database and Azure SQL Managed Instance.
>   Azure manages hardware, network, **operating system patches**
>   and **engine updates**.
> - On PaaS **you** still manage **tables, indexes, constraints and
>   data**.
> - "A **specific version**", "**operating system** access",
>   "**full control**" → **IaaS**.
> - "No infrastructure to manage", "focus on the database design" →
>   **PaaS**.
> - **Hybrid cloud** = on-premises **and** public cloud together.

Next: [Four platforms](/learn/database-objects/four-platforms).

## Key takeaways

- The engine is the same on each step. The owner of the work below
  it changes.
- Four steps: physical server, private cloud, IaaS, PaaS.
- Each step gives work to Microsoft, and control with it.
- The design of the tables is yours on each step.
