---
title: "Set up Always Encrypted"
lede: You have all the parts. This lesson puts them together. The wizard in SQL Server Management Studio, the T-SQL statements behind it, and the permissions that you need.
quiz:
  - q: "Where do you start the Always Encrypted wizard?"
    options:
      - In SQL Server Management Studio, with a right-click on the table
      - In the Azure portal, on the page of the database
      - With the statement EXEC sp_always_encrypted
    answer: 0
    why: Right-click the table (or the database, or a column) in SSMS and select the Always Encrypted wizard.
  - q: "Which statement records the location of the master key in the database?"
    options:
      - CREATE COLUMN ENCRYPTION KEY
      - CREATE COLUMN MASTER KEY
      - CREATE MASTER KEY
    answer: 1
    why: CREATE COLUMN MASTER KEY stores the key store provider and the key path. The key itself stays in the key store.
  - q: "Which statement stores the encrypted value of the key that encrypts the data?"
    options:
      - CREATE COLUMN ENCRYPTION KEY
      - CREATE COLUMN MASTER KEY
      - CREATE CERTIFICATE
    answer: 0
    why: CREATE COLUMN ENCRYPTION KEY stores the CEK, encrypted with a column master key.
  - q: "Which two permissions do you need to create the keys for Always Encrypted?"
    options:
      - ALTER ANY COLUMN MASTER KEY and ALTER ANY COLUMN ENCRYPTION KEY
      - CONTROL SERVER and ALTER ANY LOGIN
      - CREATE TABLE and ALTER ANY SCHEMA
    answer: 0
    why: One ALTER ANY permission for each type of key.
  - q: "Which permissions do you need to query an encrypted column?"
    options:
      - ALTER ANY COLUMN MASTER KEY and ALTER ANY COLUMN ENCRYPTION KEY
      - VIEW ANY COLUMN MASTER KEY DEFINITION and VIEW ANY COLUMN ENCRYPTION KEY DEFINITION
      - Only SELECT on the table
    answer: 1
    why: The driver must read the key metadata to know how to decrypt. You need SELECT on the table too.
  - q: "A user has the two VIEW ANY ... DEFINITION permissions and SELECT on the table, but no access to the key in Azure Key Vault. What do they get?"
    options:
      - The plain text
      - Ciphertext, or an error if their driver tries to decrypt
      - "NULL in each row"
    answer: 1
    why: The permissions in the database let you read the metadata. Only access to the column master key lets you decrypt.
  - q: "In the wizard, the same column must be found with WHERE EmailAddress = @email. What do you select for it?"
    options:
      - Deterministic
      - Randomized
    answer: 0
    why: A point lookup needs equal values to have equal ciphertext.
---

# Set Up Always Encrypted

The parts from the last lessons:

- a **column master key** (CMK) in a key store;
- a **column encryption key** (CEK) in the database, encrypted;
- for each column, an **encryption type**: deterministic or randomized.

Now you make them.

## A table to try it on

Do not encrypt the real `SalesLT.Customer`. Make a copy:

```sql
SELECT *
INTO SalesLT.CustomerCopy
FROM SalesLT.Customer;
```

`SELECT … INTO` makes a new table from the result of a query. Make
sure that you are in the database `dp-800`, not in `master`.

## The wizard

The wizard is in **SQL Server Management Studio (SSMS)**. Right-click
the table, then select the Always Encrypted wizard.

> [!NOTE]
> SSMS is a Windows program. TablePlus has no such wizard. You do not
> have to run it to understand it: the steps below are what it asks
> and what it makes.

![The four steps of the wizard: select the columns, select the encryption type for each, configure the master key, run. Below, the four things that the wizard makes: the master key in the key store, the master key metadata in the database, the encrypted column encryption key in the database, and the encrypted data in the table.](sec-6-the-wizard.svg)

| Step | What you decide |
|---|---|
| **Column selection** | The columns to encrypt, and for each one: deterministic or randomized. The wizard makes a new CEK for you. |
| **Master key configuration** | Let the wizard make a CMK, and say where to store it: the Windows certificate store or Azure Key Vault. |
| **Run settings** | Do it now, or make a PowerShell script to run later. |
| **Summary** | A last check. Then Finish. |

In the demo for this lesson, three columns:

| Column | Type | Why |
|---|---|---|
| `EmailAddress` | Deterministic | You search for a customer by email. |
| `Title` | Deterministic | To see the weak point: it has few values. |
| `CompanyName` | Randomized | Only stored and shown. |

The wizard also asks about **secure enclaves**. That is the advanced
form from
[Deterministic or randomized](/learn/security-and-compliance/deterministic-or-randomized).
Leave it off.

## The result

Query the copy from a connection with no key:

```sql
SELECT CustomerID, Title, CompanyName, EmailAddress
FROM SalesLT.CustomerCopy;
```

| CustomerID | Title | CompanyName | EmailAddress |
|---|---|---|---|
| 1 | `0x01A7C3…` | `0x018C52…` | `0x01D40E…` |
| 2 | `0x01A7C3…` | `0x01F3B9…` | `0x0162AA…` |
| 3 | `0x01F2D8…` | `0x0144E7…` | `0x01B07C…` |

- `Title`: rows 1 and 2 are the same. The two are "Mr.". That is
  **deterministic**.
- `CompanyName`: find two customers of the same company in the
  original table. In the copy, their two values are different. That is
  **randomized**.

## The same in T-SQL

Three statements do what the wizard does in the database. The order is
important: the master key first, because the encryption key refers to
it.

**1. The column master key.** This does not make a key. It records
**where the key is**.

```sql
CREATE COLUMN MASTER KEY CMK_Auto1
WITH (
    KEY_STORE_PROVIDER_NAME = 'AZURE_KEY_VAULT',
    KEY_PATH = 'https://myvault.vault.azure.net/keys/CMK-Auto1/4c05f1a41b12488f9cba2ea964b6a700'
);
```

**2. The column encryption key.** This stores the CEK, already
encrypted with the CMK.

```sql
CREATE COLUMN ENCRYPTION KEY CEK_Auto1
WITH VALUES (
    COLUMN_MASTER_KEY = CMK_Auto1,
    ALGORITHM = 'RSA_OAEP',
    ENCRYPTED_VALUE = 0x01700000016C006F00630061006C…
);
```

**3. The column.** `ENCRYPTED WITH` in the definition of the column.

```sql
CREATE TABLE SalesLT.CustomerSecret (
    CustomerID   INT NOT NULL,
    EmailAddress NVARCHAR(50) COLLATE Latin1_General_BIN2
        ENCRYPTED WITH (
            COLUMN_ENCRYPTION_KEY = CEK_Auto1,
            ENCRYPTION_TYPE = DETERMINISTIC,
            ALGORITHM = 'AEAD_AES_256_CBC_HMAC_SHA_256'
        ) NULL
);
```

| Part | What it is |
|---|---|
| `COLUMN_ENCRYPTION_KEY` | The CEK that encrypts this column. |
| `ENCRYPTION_TYPE` | `DETERMINISTIC` or `RANDOMIZED`. |
| `ALGORITHM` | Always `AEAD_AES_256_CBC_HMAC_SHA_256`. |
| `COLLATE … _BIN2` | A text column with deterministic encryption needs a binary collation. |

> [!IMPORTANT]
> T-SQL writes only the **metadata**. It cannot make the real key in
> the key store, and it cannot encrypt rows that are already in a
> table. The engine has no key, so a tool on the client must do that:
> the wizard or PowerShell.

## The permissions

Four permissions, in two pairs.

| To do this | You need |
|---|---|
| **Set it up**: create or remove the keys | `ALTER ANY COLUMN MASTER KEY` and `ALTER ANY COLUMN ENCRYPTION KEY` |
| **Query** an encrypted column (and also to set it up) | `VIEW ANY COLUMN MASTER KEY DEFINITION` and `VIEW ANY COLUMN ENCRYPTION KEY DEFINITION` |

**ALTER** to make the keys. **VIEW … DEFINITION** to read them. One of
each for each type of key.

The word *definition* is exact. The permission lets you read the
**metadata** of a key: where the CMK is, and the encrypted value of
the CEK. It does not give you the key.

> [!WARNING]
> The `VIEW` permissions do not show you plain text. To decrypt, you
> also need access to the **column master key in the key store**, for
> example a role on the key in Azure Key Vault. That access is outside
> the database, and that is the point: a database administrator cannot
> give it to themselves.

## Key takeaways

- The **Always Encrypted wizard** is in SSMS: right-click the table.
- The wizard asks for the **columns**, the **encryption type** of
  each, and where to store the **master key**. It can run now or make
  a **PowerShell** script.
- `CREATE COLUMN MASTER KEY` records the **location** of the CMK.
- `CREATE COLUMN ENCRYPTION KEY` stores the **encrypted** CEK.
- A column gets `ENCRYPTED WITH (COLUMN_ENCRYPTION_KEY, ENCRYPTION_TYPE, ALGORITHM)`.
- To set up: **`ALTER ANY COLUMN MASTER KEY`** and
  **`ALTER ANY COLUMN ENCRYPTION KEY`**.
- To set up and to query: **`VIEW ANY COLUMN MASTER KEY DEFINITION`**
  and **`VIEW ANY COLUMN ENCRYPTION KEY DEFINITION`**.
- To see plain text you also need access to the CMK in the key store.
