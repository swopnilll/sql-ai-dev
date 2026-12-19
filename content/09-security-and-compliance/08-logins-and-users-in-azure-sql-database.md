---
title: "Logins and users in Azure SQL Database"
lede: The last lesson was about SQL Server on your own machine. Your dp-800 is not there. It is in Azure SQL Database. This lesson shows what a logical server is, who the administrator is when there is no sa, and how the three steps for Maria change.
quiz:
  - q: "What is a logical server in Azure SQL Database?"
    options:
      - "A machine that you rent from Microsoft"
      - "A name for the connection, with master and your databases"
      - "A copy of SQL Server that you install"
    answer: 1
    why: "It is not a machine. Microsoft manages the machines. You get a name, the database master, and your databases."
  - q: "Which login is the first administrator of a logical server?"
    options:
      - "sa"
      - "The server admin, with the name that you gave when you made the server"
      - "dbo"
    answer: 1
    why: "You cannot use sa in Azure SQL Database. The server admin is the login that you named."
  - q: "The server admin opens dp-800. As which user does it work?"
    options:
      - "guest"
      - "dbo"
      - "A user with the same name as the login"
    answer: 1
    why: "The server admin, and the Microsoft Entra admin, come in to each database as dbo."
  - q: "In Azure SQL Database, is a login the same as a user?"
    options:
      - "Yes. Azure has only users"
      - "No. The login is in master and has the password. The user is in one database and gets the permissions"
    answer: 1
    why: "The model of SQL Server stays. Only the server around it is different."
  - q: "You are connected to master and you run USE [dp-800]; What happens?"
    options:
      - "The connection changes to dp-800"
      - "An error. A connection is for one database"
    answer: 1
    why: "To change the database, open a new connection."
  - q: "Maria has a login, and a user in dp-800 only. Her connection string has no database name. What happens?"
    options:
      - "She connects to dp-800"
      - "She is refused. The connection goes to master, and she has no user there"
    answer: 1
    why: "With no database name, the connection is for master. Always put the database name in the connection string."
  - q: "You are the server admin and you forgot the password. What can you do?"
    options:
      - "Nothing. Make a new server"
      - "Reset the password in the Azure portal"
      - "Rename the login"
    answer: 1
    why: "The password can be reset. The name of the server admin cannot change."
---

# Logins and Users in Azure SQL Database

In [Logins and users](/learn/security-and-compliance/logins-and-users-from-the-start)
you installed SQL Server on your own machine. You had `sa`, four
system databases, and all of the server.

Your `dp-800` is not on your machine. It is in **Azure SQL Database**.

## 1. You installed nothing

You made the server in the Azure portal. You typed a name. You did not
install Windows or SQL Server.

```check
{
  "tag": "Predict",
  "q": "On your own machine, you have the machine, Windows and sa. In Azure SQL Database, who has them?",
  "options": [
    "You. Azure gives you a machine with SQL Server on it",
    "Microsoft. You get only a part of the server",
    "Nobody. They do not exist in Azure"
  ],
  "answer": 1,
  "hints": ["That is a different product: SQL Server on a virtual machine. You did not install an engine for dp-800.", null, "The engine must run on some machine. The question is who manages it."],
  "why": "Microsoft manages the machines and the engine. You get the part that you need to keep data: a name, master, and your databases."
}
```

![Microsoft manages the machines, Windows, the SQL Server engine, the system databases model, msdb and tempdb, and sa. You get a logical server: a name, the database master with the logins, and your database dp-800 with its tables and users.](sec-24-logical-server.svg)

> **Logical server**: the server of Azure SQL Database. It is not a
> machine. It is a **name** for the connection, the database
> **`master`**, and your databases.

```check
{
  "q": "Which system database can you connect to on a logical server?",
  "options": ["master, model, msdb and tempdb", "Only master", "None"],
  "answer": 1,
  "hints": ["Three of them are in the part that Microsoft manages.", null, "The logins must be in a database that you can connect to."],
  "why": "You see only master. It keeps the logins of the logical server."
}
```

## 2. There is no sa

On your machine the first administrator was `sa`. In Azure SQL Database
you cannot use `sa`, and there is no server role `sysadmin`.

```check
{
  "tag": "Predict",
  "q": "When you made the server, the portal asked for an 'admin login' and a password. What did that make?",
  "options": [
    "A user in dp-800",
    "A login in master",
    "An account in Microsoft Entra ID"
  ],
  "answer": 1,
  "hints": ["dp-800 did not exist at that time. You made the server first.", null, "A name with a password that the server keeps is SQL authentication. Microsoft Entra ID is not used."],
  "why": "It made a login in master. Its name is the server admin. It is the sa of your logical server, with a name that you selected."
}
```

![The two administrators of a logical server. The server admin: a login in master with a name and a password. The Microsoft Entra admin: a person or a group in Microsoft Entra ID. The two come in to each database as dbo.](sec-25-two-admins.svg)

> **Server admin**: the login that you name when you make the logical
> server. It has all the permissions, and you cannot limit it.
>
> **Microsoft Entra admin**: a person or a group in Microsoft Entra ID
> that you set as an administrator of the server.

```check
{
  "q": "The server admin opens dp-800. Nobody ran CREATE USER for it. As which user does it work?",
  "options": ["guest", "dbo", "It cannot come in"],
  "answer": 1,
  "hints": ["This is the same as sa in the last lesson. As which user did sa come in?", null, "An administrator can come in to each database."],
  "why": "The same as sa on your machine. An administrator of the server comes in to each database as dbo."
}
```

```check
{
  "tag": "Exam style",
  "q": "The name of the server admin is sqladmin. A new rule says that the name must be dp800admin. You also forgot the password. Which of these can you do?",
  "options": [
    "Rename the login and reset the password",
    "Reset the password in the Azure portal. The name cannot change",
    "Rename the login. The password cannot change"
  ],
  "answer": 1,
  "hints": ["Only one of the two is possible. Look at the left card of the picture.", null, "It is the opposite."],
  "why": "The name of the server admin is permanent. The password can be reset in the Azure portal."
}
```

## 3. A login is still not a user

The rule of the last lesson was:

> A login is not a user. **Login**: server, `master`, has the password.
> **User**: one database, gets the permissions.

Is it true in Azure SQL Database?

```check
{
  "tag": "Predict",
  "q": "Look at the first picture again. master has the logins. dp-800 has its users. Is the rule true in Azure SQL Database?",
  "options": [
    "No. Azure SQL Database has only users",
    "Yes. The same two objects, in the same two places",
    "No. In Azure the login is in dp-800"
  ],
  "answer": 1,
  "hints": ["The picture shows logins in master.", null, "A login is an object of the server. It is in master."],
  "why": "The rule is the same. The server around it is different, not the model."
}
```

| The rule | SQL Server on your machine | Azure SQL Database |
|---|---|---|
| The login is for | The instance | The logical server |
| The login is in | `master` | `master` |
| The login has the password | Yes | Yes |
| The user is in | One database | One database |
| The user gets the permissions | Yes | Yes |

![SQL Server and Azure SQL Database. SQL Server: an instance, sa, four system databases, and USE changes the database. Azure SQL Database: a logical server, a server admin that you name, only master, and a connection is for one database.](sec-23-two-products.svg)

There is one exception to the rule, in the two products: a user that
has its own password and no login. It is in
[Contained database users](/learn/security-and-compliance/contained-database-users).

## 4. Maria, in Azure SQL Database

The same three steps: a login, a user, a permission. One thing is
different.

```check
{
  "tag": "Predict",
  "q": "You are connected to master and you made the login. Now you must make the user in dp-800. You run USE [dp-800]; What happens?",
  "options": [
    "The connection changes to dp-800",
    "An error",
    "The user is made in master"
  ],
  "answer": 1,
  "hints": ["That is how SQL Server on your machine works. Look at the last row of the picture above.", null, "USE does not make a user."],
  "why": "In Azure SQL Database a connection is for one database. USE cannot change it."
}
```

![Connection 1, to master: CREATE LOGIN. USE dp-800 gives an error. Connection 2, a new connection to dp-800: CREATE USER FOR LOGIN, then ALTER ROLE db_datareader ADD MEMBER.](sec-26-two-connections.svg)

```check
{
  "q": "Maria has the login MariaLogin, and the user Maria in dp-800. Her application uses this connection string, with no database name: Server=your-server.database.windows.net; User Id=MariaLogin; Password=…; What happens?",
  "options": [
    "She connects to dp-800, the only database where she has a user",
    "She is refused",
    "She connects to master and can see the logins"
  ],
  "answer": 1,
  "hints": ["The server does not look for the database for her. With no name, which database does a connection use?", null, "To come in to master she needs a user in master. Does she have one?"],
  "why": "With no database name, the connection is for master. Maria has no user in master. Put Database=dp-800 in the connection string."
}
```

## 5. Who can make a login?

The server admin and the Microsoft Entra admin can. For a different
person, there are server roles.

| Server role | A member can |
|---|---|
| `##MS_LoginManager##` | Make and delete logins |
| `##MS_DatabaseManager##` | Make and delete databases |

```check
{
  "tag": "Exam style",
  "q": "Ben must make logins for new developers. He must not get all the permissions of the server. What do you do?",
  "options": [
    "Give Ben the password of the server admin",
    "Add the login of Ben to the server role ##MS_LoginManager##",
    "Add the user of Ben to db_datareader in dp-800"
  ],
  "answer": 1,
  "hints": ["Then Ben has all the permissions, and you cannot limit them.", null, "That lets him read the tables of dp-800. A login is an object of the server."],
  "why": "A server role gives one task of the server. Old documents use the role loginmanager in master for the same task. The server role is the recommended one."
}
```

> [!WARNING]
> **Exam traps**
>
> - A logical server is **not a machine**. You see only `master`.
> - No `sa`, no `sysadmin`. The **server admin** and the **Microsoft
>   Entra admin** are the administrators. The two are **`dbo`** in each
>   database.
> - The **name** of the server admin cannot change. The password can.
> - `CREATE LOGIN`: in **`master`**. `CREATE USER`: in the **user
>   database**. Two connections, because **`USE` gives an error**.
> - No database name in the connection string: the connection is for
>   **`master`**.
> - `##MS_LoginManager##` makes logins. `##MS_DatabaseManager##` makes
>   databases.

Next: [Authentication and authorization](/learn/security-and-compliance/authentication-and-authorization),
the exact names for the checks of a connection.

## Key takeaways

- Azure SQL Database gives you a **logical server**: a name,
  **`master`**, and your databases. Microsoft manages the machines.
- The first administrator is the **server admin**, not `sa`.
- A login is **still not a user**: login in `master` with the
  password, user in one database with the permissions.
- A connection is for **one database**. `USE` does not change it.
- Always put the **database name** in the connection string.
