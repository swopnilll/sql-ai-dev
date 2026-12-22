---
title: "What is Microsoft Fabric? Only what you need now"
lede: You saw a SQL database in two places. On your own machine, and in Azure SQL Database. There is a third place, Microsoft Fabric. This short lesson shows what Fabric is, and the one fact about its security that the exam asks first.
quiz:
  - q: "In Microsoft Fabric, where is a SQL database?"
    options:
      - "In a logical server"
      - "In a workspace"
      - "In an instance"
    answer: 1
    why: "Fabric has no server that you manage. A SQL database is one item in a workspace."
  - q: "Which authentication method does a SQL database in Fabric use?"
    options:
      - "SQL authentication only"
      - "SQL authentication or Microsoft Entra authentication"
      - "Microsoft Entra authentication only"
    answer: 2
    why: "Fabric uses only Microsoft Entra authentication. There is no name and password for SQL."
  - q: "What is OneLake?"
    options:
      - "The one storage for the data of all the items in Fabric"
      - "A type of SQL login"
      - "A firewall"
    answer: 0
    why: "Each item keeps its data in OneLake."
  - q: "What is an item in Fabric?"
    options:
      - "A row in a table"
      - "One thing in a workspace, for example a SQL database, a lakehouse or a report"
      - "A permission"
    answer: 1
    why: "A workspace holds items. A SQL database is one type of item."
---

# What is Microsoft Fabric? Only What You Need Now

This is a short lesson. A later section is about Fabric in detail.
Here you get only what the next lesson needs.

## 1. A third place for a SQL database

You know two places.

- [SQL Server on your own machine](/learn/security-and-compliance/logins-and-users-from-the-start):
  you had the machine, `sa`, and all of the server.
- [Azure SQL Database](/learn/security-and-compliance/logins-and-users-in-azure-sql-database):
  Microsoft has the machine. You had a logical server and `master`.

```check
{
  "tag": "Predict",
  "q": "From your machine to Azure SQL Database, you lost the machine and kept a logical server. Fabric goes one more step. What do you lose?",
  "options": [
    "The database",
    "The server. You get only the database",
    "The tables"
  ],
  "answer": 1,
  "hints": ["Then there is nothing to query.", null, "A database with no tables is of no use."],
  "why": "In Fabric there is no server that you make or manage. No logical server, no master, no server admin. You make a database, and that is all."
}
```

![Three places for a SQL database. On your machine: you manage the machine and the server, and sign in with Windows or SQL authentication. Azure SQL Database: you manage a logical server, and sign in with SQL or Microsoft Entra authentication. Fabric: no server, the database is in a workspace, and you sign in with Microsoft Entra authentication only.](sec-30-three-homes.svg)

> **Microsoft Fabric**: one service from Microsoft for all the data
> work of an organisation: databases, analytics and reports. You use
> it in a browser. You install nothing and you manage no server.
>
> **SQL database in Fabric**: a database in Fabric with the same SQL
> engine as Azure SQL Database. The T-SQL that you know works.

## 2. If there is no server, where is the database?

![You sign in with Microsoft Entra ID. A workspace with the name DP-800 holds items: a SQL database, a lakehouse, a warehouse and a report. All the items keep their data in OneLake.](sec-31-fabric-workspace.svg)

> **Workspace**: a container for a team. It holds items.
>
> **Item**: one thing in a workspace. A SQL database is an item. A
> lakehouse, a warehouse and a report are also items.
>
> **OneLake**: the one storage of Fabric. Each item keeps its data
> there.

```check
{
  "q": "In Azure SQL Database, dp-800 is in a logical server. In Fabric, in what is a SQL database?",
  "options": ["A logical server", "A workspace", "OneLake catalog"],
  "answer": 1,
  "hints": ["Fabric has no logical server.", null, "The OneLake catalog is a list where you can find items. The database is an item of a workspace."],
  "why": "A SQL database is an item in a workspace. The data of the item is kept in OneLake."
}
```

## 3. One door only

In [Authentication and authorization](/learn/security-and-compliance/authentication-and-authorization)
a logical server had two doors: SQL authentication and Microsoft Entra
authentication.

```check
{
  "tag": "Predict",
  "q": "SQL authentication needs a login. A login is kept in master, and master is a part of a server. Fabric has no server that you manage. Which methods can Fabric have?",
  "options": [
    "The two methods",
    "Only SQL authentication",
    "Only Microsoft Entra authentication"
  ],
  "answer": 2,
  "hints": ["Where would the login and its password be?", "That is the method that needs a login in master.", null],
  "why": "Fabric uses only Microsoft Entra authentication, for the SQL database and for all the other items. It is the same as a logical server with Entra-only selected, but here you cannot change it."
}
```

```check
{
  "tag": "Exam style",
  "q": "An application connects to Azure SQL Database with User Id=AppLogin; Password=…; The database is moved to a SQL database in Fabric. What must change?",
  "options": [
    "Nothing. The connection string works",
    "The application must use a Microsoft Entra identity",
    "You must run CREATE LOGIN AppLogin in Fabric"
  ],
  "answer": 1,
  "hints": ["A name and a password that SQL keeps is SQL authentication. Does Fabric have it?", null, "There is no master and no SQL authentication in Fabric."],
  "why": "No SQL authentication in Fabric. The application needs a Microsoft Entra identity, for example a managed identity or a service principal."
}
```

> [!WARNING]
> **Exam traps**
>
> - Fabric: **Microsoft Entra authentication only**. An answer with
>   `CREATE LOGIN … WITH PASSWORD` or "SQL authentication" is wrong
>   for Fabric.
> - A SQL database in Fabric is an **item** in a **workspace**. There
>   is no logical server to manage.
> - **OneLake** is the storage. It is not a database and not a role.

Next: [Access to a SQL database in Fabric](/learn/security-and-compliance/access-to-a-sql-database-in-fabric).

## Key takeaways

- Fabric is the third place for a SQL database, with **no server** to
  manage.
- A SQL database is an **item** in a **workspace**. The data is in
  **OneLake**.
- **Only Microsoft Entra authentication.** No SQL authentication.
