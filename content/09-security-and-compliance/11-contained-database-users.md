---
title: "Contained database users: a user with no login"
lede: Until now, each person had a login in master and a user in the database. There is a second model. A contained database user has its password in the database and has no login. This lesson shows why it exists and what it costs.
quiz:
  - q: "What is a contained database user?"
    options:
      - "A user that is mapped to a login in master"
      - "A user that is authenticated by the database. It has no login"
      - "A user that can read only one table"
    answer: 1
    why: "All of the user is in the database. With a password, the hash is in the database too."
  - q: "Which statement makes a contained database user with a password?"
    options:
      - "CREATE LOGIN Ana WITH PASSWORD = '…';"
      - "CREATE USER Ana FOR LOGIN Ana;"
      - "CREATE USER Ana WITH PASSWORD = '…';"
    answer: 2
    why: "CREATE USER with a password, and no FOR LOGIN. You run it in the user database."
  - q: "Ana is a contained database user of dp-800. Where is the hash of her password?"
    options:
      - "In master"
      - "In dp-800"
      - "In Microsoft Entra ID"
    answer: 1
    why: "She has no login, so master has nothing for her."
  - q: "Ana must change her password. Which statement does it?"
    options:
      - "ALTER LOGIN Ana WITH PASSWORD = '…';"
      - "ALTER USER Ana WITH PASSWORD = '…';"
    answer: 1
    why: "There is no login to change. The password is with the user."
  - q: "dp-800 has a geo-replica on a second server. Which accounts work on the second server with no more work?"
    options:
      - "Users that are mapped to a login"
      - "Contained database users"
      - "None"
    answer: 1
    why: "A contained database user is replicated with the database. A login must be made again on the second server."
  - q: "Ana must use dp-800 and Finance, as a contained database user. How many passwords does she have?"
    options:
      - "One"
      - "Two"
    answer: 1
    why: "One user in each database, and each user has its own password. That is the cost of this model."
  - q: "Is CREATE USER [ben@contoso.com] FROM EXTERNAL PROVIDER a contained database user?"
    options:
      - "Yes. It has no login in master"
      - "No. It is mapped to a login"
    answer: 0
    why: "A Microsoft Entra user in a database is a contained database user. It has no password in SQL."
---

# Contained Database Users: a User with No Login

In [SQL authentication](/learn/security-and-compliance/sql-authentication)
Maria had two objects: the login `MariaLogin` in `master`, and the
user `Maria` in `dp-800`. The password was with the login.

## 1. The problem with two objects

```check
{
  "tag": "Predict",
  "q": "You copy dp-800 from server A to server B. The user Maria is in dp-800. The login MariaLogin is in master of server A. What goes to server B?",
  "options": [
    "The user and the login",
    "Only the user. The login stays on server A",
    "Nothing of Maria"
  ],
  "answer": 1,
  "hints": ["The login is in master of server A. Did you copy master?", null, "The user is an object of dp-800, and dp-800 was copied."],
  "why": "The user is in the database, so it goes with the database. The login is in a different database, master, and stays."
}
```

```check
{
  "q": "On server B, Maria connects with MariaLogin and her password. What happens?",
  "options": ["She connects. Her user is there", "Login failed"],
  "answer": 1,
  "hints": ["The first check is at the server: is there a login with this name and password? Look in master of server B.", null],
  "why": "Server B has no login MariaLogin, so there is nothing to compare the password with. The user in dp-800 has no password of its own."
}
```

The database **depends on** `master` of its server. The idea of this
lesson: put all of the account in the database.

## 2. One object, in the database

![Two models. Model 1, a login and a user: the login with the password hash is in master, the user is in dp-800. Model 2, a contained database user: master has nothing, and the user with its password hash is in dp-800.](sec-27-login-or-contained.svg)

> **Contained database user**: a user that the **database**
> authenticates. It has **no login** in `master`.

```sql
-- In the database dp-800. There is no CREATE LOGIN.
CREATE USER Ana WITH PASSWORD = 'Red-Tree-42';
```

```check
{
  "q": "Which of these makes a contained database user?",
  "options": [
    "CREATE USER Ana FOR LOGIN AnaLogin;",
    "CREATE USER Ana WITH PASSWORD = 'Red-Tree-42';",
    "CREATE LOGIN Ana WITH PASSWORD = 'Red-Tree-42';"
  ],
  "answer": 1,
  "hints": ["FOR LOGIN maps the user to a login. Contained means no login.", null, "That is a login, an object of the server."],
  "why": "CREATE USER, with a password, and no FOR LOGIN."
}
```

```check
{
  "tag": "Exam style",
  "q": "Ana is a contained database user of dp-800. Where is the hash of her password?",
  "options": ["In master", "In dp-800", "In Microsoft Entra ID"],
  "answer": 1,
  "hints": ["master keeps logins. Ana has no login.", null, "This is a name and a password that SQL keeps. Microsoft Entra ID is not used."],
  "why": "All of Ana is in dp-800. So 'the password is in master' is true only for a user that is mapped to a login."
}
```

```check
{
  "q": "Ana must change her password. Which statement does it?",
  "options": [
    "ALTER LOGIN Ana WITH PASSWORD = '…';   in master",
    "ALTER USER Ana WITH PASSWORD = '…';   in dp-800"
  ],
  "answer": 1,
  "hints": ["There is no login with the name Ana. Which object has her password?", null],
  "why": "The password is with the user, so you change the user. For Maria it was ALTER LOGIN, because her password is with the login."
}
```

## 3. Ana connects

```text
Server=your-server.database.windows.net; Database=dp-800;
User Id=Ana; Password=Red-Tree-42; Encrypt=True;
```

```check
{
  "q": "You remove Database=dp-800 from the connection string of Ana. What happens?",
  "options": [
    "She connects. The server finds her database",
    "She is refused. Only dp-800 knows her"
  ],
  "answer": 1,
  "hints": ["With no database name, the connection is for master. Is there something for Ana in master?", null],
  "why": "The server has no login for Ana. Only dp-800 can check her password, so the connection string must name dp-800."
}
```

## 4. The database moves

![dp-800 is copied from server A to server B. Maria has a login and a user: her login stays on server A, and on server B the login fails. Ana is a contained database user: her user and her password go with the database, and she connects.](sec-28-the-database-moves.svg)

> **Geo-replica**: a copy of a database on a server in a different
> region. Azure keeps it the same as the first database.

```check
{
  "tag": "Exam style",
  "q": "dp-800 has a geo-replica on a second server. After a failover, the applications must connect to the second server with no change to the accounts and no work in master. Which account type do you use?",
  "options": [
    "A login in master, and a user that is mapped to it",
    "A contained database user",
    "The server admin"
  ],
  "answer": 1,
  "hints": ["The login is in master of the first server. You must make it again on the second server.", null, "Each server has its own server admin. And an application must not have all the permissions."],
  "why": "A contained database user is in the database, so Azure replicates it with the database. A login must be made on the two servers."
}
```

## 5. What it costs

```check
{
  "tag": "Predict",
  "q": "Ana must also use the database Finance. You make a second contained database user there. How many passwords does Ana have now?",
  "options": ["One. The two users use the same password", "Two. Each user has its own password"],
  "answer": 1,
  "hints": ["Where is the password of a contained database user? In its database. Finance cannot see dp-800.", null],
  "why": "Two databases, two users, two passwords. With a login, Maria had one password for all her databases."
}
```

| | Login + user | Contained database user |
|---|---|---|
| Objects | Two | One |
| The password is in | `master` | The user database |
| Change the password | `ALTER LOGIN` | `ALTER USER` |
| The database moves | Make the login again | Nothing to do |
| One person, three databases | One password | Three passwords |

## 6. Three kinds of user

You saw the third kind before: a Microsoft Entra user. It also has no
login.

![Three kinds of user in dp-800. Mapped to a login: the password is in master. Contained with a password: the password is in dp-800. Microsoft Entra user: the password is not in SQL. The last two are contained database users.](sec-29-three-kinds-of-user.svg)

```check
{
  "tag": "Exam style",
  "q": "Which two statements make a contained database user?",
  "options": [
    "CREATE USER Maria FOR LOGIN MariaLogin;",
    "CREATE USER Ana WITH PASSWORD = '…';",
    "CREATE USER [ben@contoso.com] FROM EXTERNAL PROVIDER;",
    "CREATE LOGIN Dana WITH PASSWORD = '…';"
  ],
  "answer": [1, 2],
  "why": "The two have no login in master. The first is mapped to a login. The last is a login, not a user."
}
```

```check
{
  "q": "A Microsoft Entra user and a contained database user with a password both have no login. What is the difference?",
  "options": [
    "The Microsoft Entra user has its password in master",
    "The contained database user with a password keeps a hash in the database. The Microsoft Entra user keeps no password in SQL",
    "There is no difference"
  ],
  "answer": 1,
  "hints": ["It has no login, so it has nothing in master.", null, "Look at the middle line of each card in the picture."],
  "why": "For a Microsoft Entra user, Microsoft Entra ID checks the password and the database gets a token. That is the next lesson."
}
```

To see the kind of each user, query `sys.database_principals` in the
database. The column `authentication_type_desc` shows `INSTANCE` for a
user that is mapped to a login, `DATABASE` for a contained database
user with a password, and `EXTERNAL` for a Microsoft Entra user.

> [!NOTE]
> On SQL Server on your own machine, you must first set the database
> to **partial containment**. In Azure SQL Database there is no
> setting. It works in each database.

> [!WARNING]
> **Exam traps**
>
> - `CREATE USER … WITH PASSWORD` = contained. `CREATE USER … FOR
>   LOGIN` = mapped to a login.
> - The password of a contained database user is in the **user
>   database**, not in `master`.
> - Change it with **`ALTER USER`**, not `ALTER LOGIN`.
> - The connection string **must name the database**.
> - "The database must be portable", "geo-replication", "failover",
>   "no dependency on `master`": the answer is a **contained database
>   user**.
> - A **Microsoft Entra user** is also a contained database user.
> - One person in more than one database: **one password for each
>   database**.

Next: [Microsoft Entra authentication](/learn/security-and-compliance/microsoft-entra-authentication).

## Key takeaways

- A **contained database user** has **no login**. The database
  authenticates it.
- `CREATE USER Ana WITH PASSWORD = '…';` in the user database.
- It **goes with the database**: a copy, a geo-replica, a failover.
- The cost: **one password for each database**.
- Three kinds of user: **mapped to a login**, **contained with a
  password**, **Microsoft Entra**.
