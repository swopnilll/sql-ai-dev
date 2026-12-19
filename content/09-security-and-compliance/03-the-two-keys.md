---
title: "The two keys: CEK and CMK"
lede: Always Encrypted uses two keys. One encrypts the data. The other encrypts the first key, and it stays outside the database. This lesson shows what each key does and where each one is.
quiz:
  - q: "What does the column encryption key (CEK) encrypt?"
    options:
      - The data in the column
      - The column master key
      - The connection to the database
    answer: 0
    why: The CEK encrypts the values of the column.
  - q: "What does the column master key (CMK) encrypt?"
    options:
      - The data in the column
      - The column encryption keys
      - The backup files
    answer: 1
    why: The CMK protects the CEK. It does not touch the data.
  - q: "Where must the column master key be stored?"
    options:
      - In the same table as the encrypted column
      - In the master database
      - Outside the database, in a key store
    answer: 2
    why: If the key were in the database, an administrator could use it. It stays outside.
  - q: "Which of these is NOT a place for a column master key?"
    options:
      - Azure Key Vault
      - The Windows certificate store
      - A column of type VARBINARY in the database
      - A hardware security module (HSM)
    answer: 2
    why: The three key stores are Azure Key Vault, the Windows certificate store and an HSM. All are outside the database.
  - q: "What does the database store about the column master key?"
    options:
      - The key itself
      - Only metadata, for example the location of the key
      - Nothing
    answer: 1
    why: The database knows the name and the key path. The driver uses the path to find the key.
  - q: "The CEK is stored in the database. Why can an administrator not use it?"
    options:
      - It is stored encrypted, and only the CMK can decrypt it
      - It is in a hidden table
      - Administrators have no permission to read system views
    answer: 0
    why: The database has the encrypted value of the CEK. Without the CMK it is only bytes.
---

# The Two Keys: CEK and CMK

In [Always Encrypted](/learn/security-and-compliance/always-encrypted)
the driver "gets the key". There are in fact two keys.

## An analogy

A gym locker. Your things are in the locker. The locker key is in a
small box on the wall, and the box has a code. Only you know the code.

| Gym | Always Encrypted |
|---|---|
| Your things in the locker | The data in the column |
| The locker key | The **column encryption key** |
| The box on the wall, with the key in it | The encrypted key, stored in the database |
| The code in your head | The **column master key**, outside the database |

The gym staff can see the locker and the box. They cannot open them.

## The two keys

![Inside the database: the encrypted column, the column encryption key in encrypted form, and metadata that points to the column master key. Outside the database, in a key store: the column master key. The master key encrypts the encryption key. The encryption key encrypts the column.](sec-3-two-keys.svg)

> **Column encryption key (CEK)**: the key that encrypts the data in a
> column.
>
> **Column master key (CMK)**: the key that encrypts the column
> encryption keys. It is a key that protects keys.

| | Column encryption key (CEK) | Column master key (CMK) |
|---|---|---|
| Encrypts | The **data** | The **CEK** |
| Stored | **In** the database, in encrypted form | **Outside** the database, in a key store |
| What the database has | The encrypted value | Only metadata: the name and the location |

## Where the master key is

Always outside the database. Three places:

- **Azure Key Vault**. The usual one for Azure SQL Database.
- The **Windows certificate store** on the computer of the application.
- A **hardware security module (HSM)**. A device that is made to keep
  keys.

> [!IMPORTANT]
> The database never has the column master key. It has only the
> **path** to it. So a person with all the rights in the database
> still cannot decrypt a column.

## How the driver uses them

```mermaid
flowchart LR
  A["Database gives:<br/>encrypted CEK<br/>+ path to the CMK"] --> B["Driver goes to<br/>the key store"]
  B --> C["CMK decrypts<br/>the CEK"]
  C --> D["CEK decrypts<br/>the data"]
```

The driver keeps the decrypted CEK in its memory for some time. It
does not go to the key store for each query.

## Why two keys and not one

Think of the day when you must change the key.

- **With one key**: you must decrypt and encrypt again each row of each
  column. On a large table that is hours.
- **With two keys**: you change the CMK. Only the small CEK is
  encrypted again. The data does not change.

One CEK can also protect many columns, and one CMK can protect many
CEKs.

## Key takeaways

- **CEK** = column encryption key. It encrypts the **data**.
- **CMK** = column master key. It encrypts the **CEK**.
- The CEK is in the database, **encrypted**.
- The CMK is **outside** the database: **Azure Key Vault**, the
  **Windows certificate store** or an **HSM**.
- The database has only **metadata** about the CMK: its name and its
  location.
- Two keys make it fast to change the master key.
