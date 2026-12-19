---
title: "Logins and users: from a new server to the first query"
lede: A server has two levels of security. A login is for the server. A user is for one database. This lesson uses SQL Server on your own machine. It starts with a server that has no database of yours, and ends when a new developer reads her first row. Azure SQL Database is the next lesson.
quiz:
  - q: "You run CREATE LOGIN MariaLogin and you do not run CREATE USER. Can Maria open dp-800?"
    options:
      - "Yes"
      - "No"
    answer: 1
    why: A login is for the server. To come in to a database, the login needs a user in that database.
  - q: "Maria must change her password for SQL authentication. Which object do you change?"
    options:
      - The database user
      - The server login
      - A database role
    answer: 1
    why: The login has the password. A user that is mapped to a login has none.
  - q: "Maria must read data in Finance and change data in dp-800. What is necessary?"
    options:
      - Two logins and two users
      - One login and two users
      - One login and one user
    answer: 1
    why: One login, one password. One user in each database, each with its own permissions.
  - q: "sa opens a database that was made a minute ago. As which database user does it work?"
    options:
      - guest
      - sa
      - dbo
    answer: 2
    why: A member of the server role sysadmin comes in to each database as dbo.
  - q: "Where do you run CREATE USER for a user that is mapped to a login?"
    options:
      - Always in master
      - In the database that the user must open
    answer: 1
    why: A user is an object of one database. The login is the object that is in master.
  - q: "What connects a login to its user?"
    options:
      - The same name
      - The same password
      - The same security identifier (SID)
    answer: 2
    why: The names can be different. MariaLogin and MariaFinance are connected by the SID.
  - q: "A user is a member of db_datawriter only. Which statement is refused?"
    options:
      - INSERT
      - UPDATE
      - SELECT
    answer: 2
    why: db_datawriter gives INSERT, UPDATE and DELETE. To read, the user needs db_datareader.
---

# Logins and Users: from a New Server to the First Query

The first lessons of this section were about the **data**: who can read
a value. Now the question is about the **door**: who can come in.

A server has **two levels** of security.

| Level | Object | Question |
|---|---|---|
| The server | **Login** | Who are you? Can you connect? |
| One database | **User** | Can you open this database? What can you do in it? |

This lesson is about **SQL Server on your own machine**, where you can
see all the parts. The next lesson moves the same model to Azure SQL
Database, where your `dp-800` is.

We start before the first database. Each block with a question stops
the lesson. Answer it, and the lesson continues.

## 1. A new server

You install SQL Server. The instance has the name `MyServer`. You made
no database.

```check
{
  "tag": "Predict",
  "q": "There is no database of yours. But the server must know who can connect. Where can it keep that list?",
  "options": [
    "Nowhere. The list starts with your first database",
    "In a database that comes with the server",
    "In a text file on the disk"
  ],
  "answer": 1,
  "hints": ["Then nobody could connect to make the first database.", null, "The server keeps its data in databases, also the data about itself."],
  "why": "A new server already has system databases. One of them keeps the logins."
}
```

![A new SQL Server instance with four system databases: master, model, msdb and tempdb. master holds the login sa, with a password hash and the server role sysadmin.](sec-19-a-new-server.svg)

> **`master`**: the system database with the configuration of the
> server and its **logins**.
>
> **`sa`**: the login of the system administrator. It is a member of
> the server role **`sysadmin`**, so it can do all things on the
> server.

At the installation on Windows you select an authentication mode.

| Mode | You connect with |
|---|---|
| Windows Authentication | Your Windows account |
| Mixed Mode | Your Windows account, **or** a SQL Server name and password |

```check
{
  "tag": "Exam style",
  "q": "You select Windows Authentication only. What is the state of the login sa?",
  "options": ["It does not exist", "It exists, but it is disabled", "It exists and works with an empty password"],
  "answer": 1,
  "hints": ["sa is made in the two modes.", null, "sa is a name with a password. Does that method work in this mode?"],
  "why": "sa is a login with a name and a password. In Windows-only mode that method is off, so sa is disabled."
}
```

## 2. Your first database

You connect as `sa` and run:

```sql
CREATE DATABASE [dp-800];
```

The server copies the template `model`. The new database already has
some users. Nobody made them.

| Built-in user | What it is |
|---|---|
| **`dbo`** | The **d**ata**b**ase **o**wner |
| `guest` | For a login that has no user here. Only when it is enabled. |

```check
{
  "tag": "Predict",
  "q": "sa opens dp-800. Nobody ran CREATE USER for sa. As which user does sa work in dp-800?",
  "options": ["guest", "sa", "dbo"],
  "answer": 2,
  "hints": ["guest is for a login with no rights here. sa is the administrator.", "sa is a login. A login is not in a database. Which user in the table fits an administrator?", null],
  "why": "sa, and each member of sysadmin, comes in to each database as dbo."
}
```

![sa is a login at the level of the server. Each database has its own user dbo. When sa comes in to a database, it is the user dbo of that database.](sec-20-sa-and-dbo.svg)

```check
{
  "tag": "Exam style",
  "q": "Which two of these are at the level of the server?",
  "options": ["sa", "dbo", "sysadmin", "db_datareader"],
  "answer": [0, 2],
  "why": "sa is a login and sysadmin is a server role. dbo is a user and db_datareader is a database role: each database has its own."
}
```

## 3. A new developer: Maria

The server now has three databases: `dp-800`, `Finance`, `Employees`.
Maria must **read** `dp-800`. Nothing more.

You cannot give her `sa`. She would have the full server.

![Three steps. Step 1, in master: CREATE LOGIN. Step 2, in dp-800: CREATE USER FOR LOGIN. Step 3, in dp-800: add the user to the role db_datareader. After them, Maria can run SELECT in dp-800 and nothing more.](sec-21-three-steps-for-maria.svg)

```sql
-- Step 1, in master
CREATE LOGIN MariaLogin WITH PASSWORD = 'Blue-Sky-7';

-- Step 2, in dp-800
CREATE USER Maria FOR LOGIN MariaLogin;

-- Step 3, in dp-800
ALTER ROLE db_datareader ADD MEMBER Maria;
```

> **`db_datareader`**: a built-in database role. A member can read all
> the user tables and views of that database.

```check
{
  "q": "You did only step 1. Maria connects with Database=dp-800. What happens?",
  "options": ["She is refused", "She connects, and can read no table", "She connects, and can read all the tables"],
  "answer": 0,
  "hints": [null, "To be connected to dp-800, there must be a user for her in dp-800. Is there one?", "A login gives no permission in a database."],
  "why": "The server knows who she is. But dp-800 has no user for her login, so she cannot come in."
}
```

```check
{
  "q": "You did step 1 and step 2, not step 3. Maria runs SELECT * FROM SalesLT.Customer. What happens?",
  "options": ["She is refused at the connection", "She is connected. The SELECT is refused", "She gets the rows"],
  "answer": 1,
  "hints": ["The login and the user exist. She can come in.", null, "Who gave her a permission on that table?"],
  "why": "A user can come in. It has no permission on your tables until you give one."
}
```

```check
{
  "q": "All three steps are done. Maria runs DELETE FROM SalesLT.Customer. What happens?",
  "options": ["The rows are deleted", "It is refused", "Her login is disabled"],
  "answer": 1,
  "hints": ["Look at the name of the role: data READER.", null, "A refused statement does not change the login."],
  "why": "db_datareader gives SELECT only."
}
```

## 4. Maria connects from an application

```text
Server=MyServer; Database=dp-800;
User Id=MariaLogin; Password=Blue-Sky-7; Encrypt=True;
```

Play it. Then answer.

```flow
{
  "title": "One connection, three checks",
  "actors": [
    { "id": "app", "label": "Application", "icon": "phone" },
    { "id": "srv", "label": "Server (master)", "icon": "server" },
    { "id": "db", "label": "dp-800", "icon": "database" }
  ],
  "steps": [
    {
      "title": "The application sends a name, a password and a database",
      "text": "The name is the name of the login: MariaLogin.",
      "from": "app", "to": "srv", "label": "MariaLogin + password",
      "status": { "srv": { "text": "Looks for the login", "tone": "info" } }
    },
    {
      "title": "Check 1: is the password correct?",
      "text": "The server compares it with the hash that is kept with the login. This is authentication.",
      "focus": "srv",
      "status": { "srv": { "text": "Authentication: OK", "tone": "ok" } }
    },
    {
      "title": "Check 2: is there a user for this login in dp-800?",
      "text": "The server looks in dp-800 for a user with the SID of the login. It finds Maria.",
      "from": "srv", "to": "db", "label": "SID of MariaLogin",
      "status": { "db": { "text": "User: Maria", "tone": "ok" } }
    },
    {
      "title": "Check 3: SELECT",
      "text": "Maria is a member of db_datareader. The SELECT is permitted. This is authorization.",
      "from": "app", "to": "db", "label": "SELECT",
      "status": { "db": { "text": "SELECT: permitted", "tone": "ok" } }
    },
    {
      "title": "Check 3 again: DELETE",
      "text": "No permission gives DELETE to Maria. Check 3 is done for each statement.",
      "from": "app", "to": "db", "label": "DELETE",
      "status": { "db": { "text": "DELETE: denied", "tone": "bad" } }
    }
  ]
}
```

```check
{
  "q": "Which name is in the connection string?",
  "options": ["Maria, the name of the user", "MariaLogin, the name of the login", "The one or the other"],
  "answer": 1,
  "hints": ["The first check is at the server. Which of the two objects does the server know?", null, "They are two different objects with two different names. Only one of them has a password."],
  "why": "You connect with the login. The server finds the user for you."
}
```

```check
{
  "q": "In how many of the three checks is the password used?",
  "options": ["In one: the first", "In two", "In all three"],
  "answer": 0,
  "hints": [null, "The user in dp-800 has no password. What was sent from the server to dp-800?", "A permission check is about what you can do, not about who you are."],
  "why": "Only the first check is authentication. The next lesson gives exact names to these steps."
}
```

## 5. One login, more than one database

```check
{
  "tag": "Predict",
  "q": "Maria must also work in Finance, and there she must change data. What do you make?",
  "options": [
    "A second login, with a second password, and a user in Finance",
    "Only a user in Finance, for the login that she has",
    "Nothing. The user Maria of dp-800 also works in Finance"
  ],
  "answer": 1,
  "hints": ["She already can prove who she is to the server. Why do that again?", null, "A user is an object of one database. Finance cannot see the users of dp-800."],
  "why": "One login, one password. A new user in each database, each with its own permissions."
}
```

```sql
-- In Finance
CREATE USER MariaFinance FOR LOGIN MariaLogin;
ALTER ROLE db_datawriter ADD MEMBER MariaFinance;
```

![One login, MariaLogin, in master. In dp-800 the user Maria has the same SID and can read. In Finance the user MariaFinance has the same SID and can write. In Employees there is no user with that SID.](sec-22-one-login-two-users.svg)

> **SID** (security identifier): a number that the server gives to a
> login. A user that is mapped to the login keeps the same SID.

```check
{
  "tag": "Exam style",
  "q": "In dp-800 you rename the user: ALTER USER Maria WITH NAME = MariaDev; Can the login MariaLogin still come in to dp-800?",
  "options": ["No. The names are now different", "Yes. The SID did not change"],
  "answer": 1,
  "hints": ["Were the names the same before? MariaLogin and Maria. And MariaLogin and MariaFinance.", null],
  "why": "The login finds its user by the SID. The name of the user is free."
}
```

```check
{
  "tag": "Exam style",
  "q": "MariaFinance is a member of db_datawriter only. She runs SELECT * FROM Invoices in Finance. What happens?",
  "options": ["She gets the rows. To write is more than to read", "It is refused"],
  "answer": 1,
  "hints": ["The two roles are not one above the other. Each gives its own statements.", null],
  "why": "db_datawriter gives INSERT, UPDATE and DELETE. It does not give SELECT. To read and write, a user is a member of the two roles."
}
```

```check
{
  "q": "Maria must change her password. Which statement does it?",
  "options": [
    "ALTER USER Maria WITH PASSWORD = '…';  in dp-800",
    "ALTER LOGIN MariaLogin WITH PASSWORD = '…';",
    "One ALTER USER in each database where she has a user"
  ],
  "answer": 1,
  "hints": ["The user Maria has no password. Which object has it?", null, "There is one password, in one place."],
  "why": "The password is with the login. One change, and it is good for all her databases."
}
```

## 6. For the exam

| | Login | User |
|---|---|---|
| Level | Server | One database |
| Made with | `CREATE LOGIN` | `CREATE USER` |
| Made in | `master` | The database that it opens |
| Password | Yes, as a hash | No, when it is mapped to a login |
| It is for | Authentication | Access to the database, and authorization |
| You see it in | `sys.sql_logins` | `sys.database_principals` |

```check
{
  "q": "You must see the list of the users of Finance. Which view do you query, and where?",
  "options": [
    "sys.sql_logins, in master",
    "sys.database_principals, in Finance",
    "sys.database_principals, in master"
  ],
  "answer": 1,
  "hints": ["That view shows logins, not users.", null, "Each database has its own users. In master you would see the users of master."],
  "why": "Users are in the database. sys.database_principals shows the users and the roles of the database that you are connected to."
}
```

> [!WARNING]
> **Exam traps**
>
> - `sa` is a **login**. `dbo` is a **user**.
> - The connection string has the name of the **login**, not of the
>   user.
> - Login and user are mapped by the **SID**, not by the name.
> - `db_datawriter` does **not** give `SELECT`.
> - To change a password: `ALTER LOGIN`, not `ALTER USER`.
> - This lesson was SQL Server on your own machine. Azure SQL
>   Database has **no `sa`**. That is the next lesson.

> [!ANALOGY]
> The login is your card for the front door of the building. The user
> is the room that you can go in to. The permissions are what you can
> do in that room.

Next: [Logins and users in Azure SQL Database](/learn/security-and-compliance/logins-and-users-in-azure-sql-database),
the same model on the server where your `dp-800` is.

## Key takeaways

- Two levels: a **login** for the server, a **user** for one database.
- A new server has `master`, with the logins, and the login **`sa`**.
- `sa` comes in to each database as **`dbo`**.
- Three steps for a new person: **`CREATE LOGIN`**, **`CREATE USER`**,
  then a **permission**.
- One login can have a user in **more than one database**, with
  different permissions.
- The mapping is by the **SID**.
