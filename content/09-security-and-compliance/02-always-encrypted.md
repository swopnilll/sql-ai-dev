---
title: "Always Encrypted: the engine never sees the value"
lede: Always Encrypted moves the encryption out of the database and into the application. The database stores ciphertext and has no key. This lesson shows one value on its way in and on its way out.
quiz:
  - q: "With Always Encrypted, where is a value encrypted?"
    options:
      - In the database engine, when it writes the page
      - In the client application, by its driver, before the value is sent
      - On the network, by TLS
    answer: 1
    why: The client driver encrypts the value. The database gets ciphertext and stores ciphertext.
  - q: "A database administrator runs SELECT on a column that uses Always Encrypted. They have no access to the keys. What do they see?"
    options:
      - The plain text
      - Ciphertext
      - NULL in each row
    answer: 1
    why: The engine has only ciphertext. A person without the key gets the ciphertext as binary data.
  - q: "Who is Always Encrypted made to separate?"
    options:
      - The people who own the data and the people who manage the data
      - The readers and the writers of a table
      - The development database and the production database
    answer: 0
    why: The owners can see the data. The administrators manage the database but cannot see the data.
  - q: "Which products support Always Encrypted?"
    options:
      - Only Azure SQL Database
      - Only SQL Server on-premises
      - Azure SQL Database, Azure SQL Managed Instance and SQL Server
    answer: 2
    why: It works in all three.
  - q: "What must the application do to read the plain text?"
    options:
      - Nothing. The engine decrypts the column for all users
      - Use a driver with column encryption enabled, and have access to the key
      - Run the query as the database owner
    answer: 1
    why: The driver decrypts the result. For that it must have access to the column master key. A role in the database is not sufficient.
  - q: "Why is this query a problem? SELECT * FROM SalesLT.Customer WHERE EmailAddress = 'orlando0@adventure-works.com' (the column is encrypted)"
    options:
      - The value is written in the query text, so the driver cannot encrypt it
      - Encrypted columns cannot be in a WHERE clause at all
      - SELECT * is not permitted on an encrypted table
    answer: 0
    why: The driver encrypts parameters only. Send the value as a parameter.
---

# Always Encrypted: the Engine Never Sees the Value

In [Who can read the data?](/learn/security-and-compliance/who-can-read-the-data)
there was a hole. The engine reads plain text, so each person with
rights in the database reads it too.

Always Encrypted closes the hole with one change: **the application
encrypts the value before it sends it.**

## The idea

![Two rows. With TDE and TLS, the value is plain text in the application and in the database engine, and an administrator sees plain text. With Always Encrypted, the value is plain text only in the application. The network, the engine, the disk and the administrator have ciphertext.](sec-2-where-it-is-plain.svg)

> **Always Encrypted**: a feature that encrypts a column in the client
> application. The database engine stores and returns ciphertext. It
> never has the plain text and never has the key.

There are two groups of people:

| Group | Can do | Can see the data? |
|---|---|---|
| People who **own** the data (the application, its users) | Read and write the values | Yes. They have the key. |
| People who **manage** the data (administrators, cloud operators) | Backups, indexes, tuning, permissions | No. They have no key. |

It works in Azure SQL Database, Azure SQL Managed Instance and SQL
Server.

## One value, in and out

The application does not encrypt by hand. Its **driver** does it. The
driver is the library that connects the application to the database.

```flow
{
  "title": "An email address goes in, and comes out",
  "actors": [
    { "id": "app", "label": "Application + driver", "icon": "server" },
    { "id": "vault", "label": "Key store", "icon": "cloud" },
    { "id": "db", "label": "Database engine", "icon": "database" },
    { "id": "dba", "label": "Administrator", "icon": "user" }
  ],
  "steps": [
    {
      "title": "The application has a new email address",
      "text": "It gives the value to the driver as a parameter. The value is plain text.",
      "focus": "app",
      "status": { "app": { "text": "orlando0@adventure-works.com", "tone": "info" } }
    },
    {
      "title": "The driver asks: is this column encrypted?",
      "text": "The database answers yes, and says where the key is. The database does not have the key.",
      "from": "app", "to": "db", "label": "Which columns?",
      "status": { "db": { "text": "EmailAddress: encrypted", "tone": "info" } }
    },
    {
      "title": "The driver gets the key",
      "text": "The key is outside the database, in a key store. The application has permission to use it.",
      "from": "vault", "to": "app", "label": "key",
      "status": { "app": { "text": "Has the key", "tone": "ok" } }
    },
    {
      "title": "The driver encrypts, then sends",
      "text": "The value is ciphertext before it leaves the application.",
      "from": "app", "to": "db", "label": "0x01A7C3…",
      "status": { "db": { "text": "Stores 0x01A7C3…", "tone": "ok" } }
    },
    {
      "title": "An administrator runs SELECT",
      "text": "The engine returns what it has. The administrator has no key.",
      "from": "db", "to": "dba", "label": "0x01A7C3…",
      "status": { "dba": { "text": "Sees ciphertext", "tone": "bad" } }
    },
    {
      "title": "The application runs SELECT",
      "text": "The engine returns the same ciphertext. The driver decrypts it. The application gets plain text.",
      "from": "db", "to": "app", "label": "0x01A7C3…",
      "status": { "app": { "text": "orlando0@adventure-works.com", "tone": "ok" } }
    }
  ]
}
```

The engine gave the **same bytes** to the two readers. The difference
is on the client: one has the key, one does not.

## What the application must do

Two things.

**1. Enable column encryption in the connection.** In the connection
string:

```
Column Encryption Setting=Enabled
```

Without it, the driver does not encrypt or decrypt. The application
gets ciphertext, the same as the administrator.

**2. Send values as parameters.**

```sql
-- Does not work. The value is in the query text. The driver cannot encrypt it.
SELECT * FROM SalesLT.Customer
WHERE EmailAddress = 'orlando0@adventure-works.com';

-- Works. The driver encrypts @email, and the engine compares ciphertext.
SELECT * FROM SalesLT.Customer
WHERE EmailAddress = @email;
```

> [!NOTE]
> The driver changes **parameters** only. It does not read and change
> the text of your query.

## What it costs

The engine cannot read the value, so the engine cannot do work with
it. It cannot sort it, cannot do `LIKE` on it, cannot add it.

How much it can do depends on the **encryption type** of the column.
That is
[Deterministic or randomized](/learn/security-and-compliance/deterministic-or-randomized).
First, the keys.

## Key takeaways

- Always Encrypted encrypts **in the client application**. The driver
  does the work.
- The engine stores and returns **ciphertext**. It has no key.
- It separates the people who **own** the data from the people who
  **manage** it.
- It works in **Azure SQL Database**, **Azure SQL Managed Instance**
  and **SQL Server**.
- The connection needs `Column Encryption Setting=Enabled`.
- Values for an encrypted column must be **parameters**.
