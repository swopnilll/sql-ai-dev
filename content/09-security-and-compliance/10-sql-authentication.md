---
title: "SQL authentication: a name and a password"
lede: SQL authentication is a user name and a password that the database server keeps. This lesson shows where the password of a login is, the rules for a password, and the weak point of the method.
quiz:
  - q: "With SQL authentication, where is the password of a login stored?"
    options:
      - In the master database
      - In Microsoft Entra ID
      - In Azure Key Vault
    answer: 0
    why: A login is an object of the server. The server keeps it, with a hash of the password, in the master database.
  - q: "What is the difference between a login and a user?"
    options:
      - A login is for the server. A user is for one database
      - A login is for a person. A user is for an application
      - There is no difference
    answer: 0
    why: The login lets you come in to the server. The user is your identity in one database, and the permissions are given to the user.
  - q: "What is the minimum length of a password for SQL authentication in Azure SQL Database?"
    options:
      - 6 characters
      - 8 characters
      - 12 characters
    answer: 1
    why: From 8 to 128 characters.
  - q: "The login name is maria. Which password is accepted?"
    options:
      - "maria2026!"
      - "bluesky7"
      - "Blue-Sky-7"
    answer: 2
    why: "'maria2026!' contains the login name. 'bluesky7' has only two of the four groups. 'Blue-Sky-7' has upper case, lower case, a digit and a symbol."
  - q: "A password must contain characters from how many of the four groups (upper case, lower case, digits, symbols)?"
    options:
      - At least 2
      - At least 3
      - All 4
    answer: 1
    why: Three of the four groups are sufficient.
  - q: "Why is SQL authentication the weaker method?"
    options:
      - The password is a secret that each person and each application must keep, and there is no second check
      - It does not use TLS
      - It works only on Windows
    answer: 0
    why: A password can be copied, put in a file, or sent in a message. SQL authentication has no multi-factor authentication.
---

# SQL Authentication: a Name and a Password

You give a **user name** and a **password**. The database server
compares them with what it has. That is all of the method.

You saw the login and the user on your own machine in
[Logins and users](/learn/security-and-compliance/logins-and-users-from-the-start),
and on a logical server in
[Logins and users in Azure SQL Database](/learn/security-and-compliance/logins-and-users-in-azure-sql-database).
This lesson is about **where** the password is, and the rules for it.

```check
{
  "tag": "Predict",
  "q": "One server has many databases. Maria can come in to the server, but she can use only the database dp-800. How does the server keep this?",
  "options": [
    "One object: an account that works in all the databases",
    "Two objects: one for the server, and one in dp-800",
    "No object. The password is in the connection string"
  ],
  "answer": 1,
  "hints": ["Then she could use each database. The server must know in which database she is permitted.", null, "The server must have something to compare the password with."],
  "why": "There are two levels, so there are two objects. Their names are login and user."
}
```

## A login and a user

![The logical server has the master database and the database dp-800. A login, with a name and a password hash, is in the master database. A user is in dp-800. The login is mapped to the user.](sec-8-login-and-user.svg)

| | Login | User |
|---|---|---|
| Level | Server | One database |
| Stored in | `master` | That database |
| Has the password | Yes | No |
| Gets the permissions | No | **Yes** |

```sql
-- In the master database
CREATE LOGIN MariaLogin WITH PASSWORD = 'Blue-Sky-7';

-- In the database dp-800
CREATE USER Maria FOR LOGIN MariaLogin;
```

```check
{
  "q": "You run only the first statement, for a new person: CREATE LOGIN BenLogin WITH PASSWORD = '…'. Ben tries to connect to dp-800. What happens?",
  "options": [
    "He connects and can read all the tables",
    "He connects, but he can read no table",
    "He is refused. There is no user for him in dp-800"
  ],
  "answer": 2,
  "hints": ["A login has no permissions. And is there something for Ben in dp-800?", "To connect to a database, the login must be mapped to a user in that database. Is there one?", null],
  "why": "The login opens the front door of the building. With no user in dp-800, there is no name on the list of that office."
}
```

```check
{
  "q": "Maria must read SalesLT.Customer. To which object do you give the SELECT permission?",
  "options": ["The login MariaLogin", "The user Maria", "The master database"],
  "answer": 1,
  "hints": ["The login is for the server. A table is in a database.", null, "master keeps the logins. It does not get permissions."],
  "why": "Permissions on the objects of a database go to the user of that database."
}
```

## Where the password is

```check
{
  "tag": "Predict",
  "q": "Maria connects with MariaLogin. Where does the server look for her password?",
  "options": ["In dp-800, with the user", "In master, with the login, as a hash", "In master, as plain text"],
  "answer": 1,
  "hints": ["Look at the table above: which of the two objects has the password?", null, "The server does not keep the password itself."],
  "why": "The login has the password, and the logins are in master. The server keeps a hash: a value that is calculated from the password and that cannot be changed back."
}
```

There is one exception: a user that has its own password and **no
login**. It has a lesson of its own:
[Contained database users](/learn/security-and-compliance/contained-database-users).

## The rules for a password

![Three rules for a password. 8 to 128 characters. Characters from 3 of the 4 groups. The account name is not in it. Four examples for the login maria.](sec-13-password-rules.svg)

```check
{
  "q": "The login is maria. One of these passwords is refused. Which one?",
  "options": ["Winter2026", "winter#26", "WINTERSNOW"],
  "answer": 2,
  "hints": ["Count the groups: upper case, lower case, digits. That is three.", "Count the groups: lower case, a symbol, digits. That is three. And it has 9 characters.", null],
  "why": "WINTERSNOW has only upper case: one group of the four. The other two have three groups each. A symbol is not mandatory."
}
```

```check
{
  "q": "A password has 7 characters, with upper case, lower case, a digit and a symbol. Is it accepted?",
  "options": ["Yes. It has all four groups", "No. It is too short"],
  "answer": 1,
  "hints": ["The rules are not a choice. All three must be true.", null],
  "why": "The minimum is 8 characters. Each of the three rules must be true."
}
```

## The weak point

```check
{
  "q": "Five servers use SQL authentication. Maria has a login on each of them. She leaves the company. What is necessary to stop her access?",
  "options": [
    "Disable one account, in one place",
    "Remove or disable her login on each of the five servers",
    "Nothing. A login stops by itself"
  ],
  "answer": 1,
  "hints": ["Each server keeps its own logins, in its own master database. There is no central place.", null, "A login has no end date."],
  "why": "Each server has its own logins. Five servers, five places. And there is no second check: a person who has the password is in. Microsoft Entra authentication solves the two problems."
}
```

> [!WARNING]
> **Exam traps**
>
> - A **login** is not a **user**. Login: server, `master`, has the
>   password. User: one database, gets the permissions.
> - A login with no user in a database **cannot connect** to that
>   database.
> - "The password is in `master`" is true for a **login**. The next
>   lesson has the exception.
> - **3 of 4** groups, not all 4. **8** is the minimum, **128** is the
>   maximum.

Next: [Contained database users](/learn/security-and-compliance/contained-database-users).

## Key takeaways

- SQL authentication = a **user name** and a **password**.
- **Login**: server. **User**: one database. The user is mapped to the
  login.
- The password of a login is in **`master`**, as a hash.
- **8 to 128** characters, **3 of 4** groups, **not** the account
  name.
- No central place, and no second check.
