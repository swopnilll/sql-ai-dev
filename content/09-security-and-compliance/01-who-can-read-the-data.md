---
title: "Who can read the data?"
lede: Before any feature, one question. Your data is in three places, and a different person can read it in each place. This lesson shows the three places and the one that the usual encryption does not protect.
quiz:
  - q: "What does encryption need to change plain text into ciphertext?"
    options:
      - A key
      - An index
      - A schema
    answer: 0
    why: The key is the secret. With the key you can get the plain text back. Without the key you cannot.
  - q: "Data at rest is data that is:"
    options:
      - In the files on the disk
      - On the network
      - In the memory of the database engine
    answer: 0
    why: At rest is on the disk, in the data files and the backups.
  - q: "Transparent data encryption (TDE) is on. An administrator runs SELECT on the Customer table. What do they see?"
    options:
      - Ciphertext
      - The plain text
      - An error
    answer: 1
    why: TDE protects the files on the disk. The engine decrypts each page that it reads, so a query gets plain text.
  - q: "Which data does TLS protect?"
    options:
      - Data on the disk
      - Data that goes across the network
      - Data in a backup file
    answer: 1
    why: TLS encrypts the connection between the application and the database.
  - q: "TDE and TLS are on. Where is the data still plain text?"
    options:
      - On the disk
      - On the network
      - Inside the database engine, when it is in use
    answer: 2
    why: The engine has the plain text in memory, and it gives plain text to each person who has permission to query the table.
---

# Who Can Read the Data?

Your database `dp-800` has a table `SalesLT.Customer`. It has names,
email addresses and phone numbers. That is personal data.

This section is about one question: **who can read it?**

## First: what encryption is

Encryption changes a value that you can read into a value that you
cannot read. To change it back, you need a **key**.

```mermaid
flowchart LR
  P["orlando0@adventure-works.com"] -- "encrypt with the key" --> C["0x01A7C3F09B…"]
  C -- "decrypt with the key" --> P2["orlando0@adventure-works.com"]
```

> **Plain text**: the value that you can read.
>
> **Ciphertext**: the encrypted value. It looks like random bytes.
>
> **Key**: the secret that encrypts and decrypts. A person who has the
> key can read the data. A person who does not have it cannot.

So for each type of encryption, ask two things: **where is the data
encrypted**, and **who has the key**.

## The data is in three places

![The same email address in three places. On the disk it is encrypted by TDE. On the network it is encrypted by TLS. In the memory of the database engine it is plain text, and nothing protects it.](sec-1-three-places.svg)

| Where | Name | What protects it | Protects from |
|---|---|---|---|
| In the files on the disk | Data **at rest** | Transparent data encryption (**TDE**) | A person who steals the disk or a backup file |
| On the network | Data **in transit** | **TLS** | A person who listens on the network |
| In the memory of the engine | Data **in use** | Nothing, by default | Nobody |

In Azure SQL Database, TDE and TLS are on by default. You did nothing,
and you have them.

## The hole

TDE is *transparent*. The engine decrypts each page when it reads the
page from the disk. A query does not know that TDE is there.

That is good for your application. It is also true for **each person
who can query the table**:

```sql
SELECT FirstName, LastName, EmailAddress
FROM SalesLT.Customer;
```

A database administrator runs this and gets all the email addresses in
plain text. TDE does not stop it. TLS does not stop it. The
administrator needs these rights to do the work: backups, indexes,
performance. But the work does not need the email addresses.

> [!IMPORTANT]
> TDE and TLS protect the data from people **outside** the database.
> They do not protect it from people **inside**: administrators, the
> cloud operator, or an attacker who gets an administrator account.

## What is necessary

A column that stays encrypted **inside the engine too**. The engine
stores it, sends it and returns it, but cannot read it. Only the
application of the data owner has the key.

That is Always Encrypted. It is the
[next lesson](/learn/security-and-compliance/always-encrypted).

## Key takeaways

- Encryption changes **plain text** into **ciphertext**. The **key**
  changes it back.
- Data **at rest** is on the disk. **TDE** protects it.
- Data **in transit** is on the network. **TLS** protects it.
- Data **in use** is in the memory of the engine. By default it is
  plain text.
- TDE is transparent: a person with permission to query a table gets
  **plain text**.
- To hide a column from the administrators, the engine itself must not
  be able to read it.
