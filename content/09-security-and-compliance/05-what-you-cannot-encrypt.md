---
title: "What you cannot encrypt"
lede: Not each column can use Always Encrypted. The list is long, but one idea explains almost all of it. If the engine must make, read or compare the value, the engine needs plain text, and it does not have it.
quiz:
  - q: "Why can a column with the IDENTITY property not be encrypted with Always Encrypted?"
    options:
      - The engine makes the value, and the engine cannot encrypt
      - IDENTITY columns are too small
      - IDENTITY columns are always a primary key
    answer: 0
    why: Only the client can encrypt. A value that the engine makes cannot be encrypted.
  - q: "Which data type can be encrypted with Always Encrypted?"
    options:
      - XML
      - NVARCHAR(50)
      - GEOGRAPHY
      - VECTOR
    answer: 1
    why: The usual types work. XML, GEOGRAPHY and VECTOR are in the list of types that are not supported.
  - q: "A column has a CHECK constraint: Quantity > 0. Can you encrypt the column?"
    options:
      - "Yes, with deterministic encryption"
      - "Yes, with randomized encryption"
      - "No"
    answer: 2
    why: To check the rule, the engine must read the value. It cannot.
  - q: "A column is in a foreign key constraint. Which encryption type is not possible?"
    options:
      - Randomized
      - Deterministic
    answer: 0
    why: A foreign key compares the values of two tables. With randomized encryption, equal values do not look equal.
  - q: "Which column can be encrypted with randomized encryption?"
    options:
      - The key column of a nonclustered index
      - A column in a UNIQUE constraint
      - A Notes column with no index and no constraint
    answer: 2
    why: An index key and a unique constraint make the engine compare values. A column that is only stored has no such problem.
  - q: "TEXT cannot be encrypted. Can VARCHAR?"
    options:
      - "No. They are the same"
      - "Yes. TEXT is an old type. VARCHAR is supported"
    answer: 1
    why: The old types TEXT, NTEXT and IMAGE are not supported. VARCHAR and NVARCHAR are.
  - q: "Can the partitioning column of a table be encrypted with Always Encrypted?"
    options:
      - "Yes"
      - "No"
    answer: 1
    why: The partition function must read the value to give the partition number.
---

# What You Cannot Encrypt

You know the rule from
[Always Encrypted](/learn/security-and-compliance/always-encrypted):
**the engine never has the plain text.**

So each feature where the engine needs the plain text does not work
with an encrypted column.

## One idea, three cases

![Three cases. The engine makes the value: IDENTITY, DEFAULT, computed column, rowversion. The engine reads the value: CHECK constraint, partitioning column, full-text index. The engine compares values, a problem only for randomized encryption: index key, UNIQUE, FOREIGN KEY, statistics.](sec-5-engine-needs-the-value.svg)

Ask about a column: does the engine **make** the value, **read** the
value, or **compare** values? If yes, there is a problem.

## Data types

These types cannot be encrypted:

| Type | Note |
|---|---|
| `xml` | |
| `timestamp` / `rowversion` | The engine makes the value. |
| `image`, `text`, `ntext` | The old large types. `varchar` and `nvarchar` are fine. |
| `sql_variant` | |
| `hierarchyid` | |
| `geography`, `geometry` | |
| `vector` | The type for embeddings. It comes in the AI sections. |
| Alias types and user-defined types | |

Most of them are advanced types where the engine must look inside the
value to use it.

## Column properties

These columns cannot be encrypted, with the two encryption types:

| Column | Why |
|---|---|
| `IDENTITY` | The engine makes the next number. |
| `ROWGUIDCOL` | The engine manages the value. |
| With a `DEFAULT` constraint | The engine would put in the value. Only the client can encrypt. |
| Computed column | The engine calculates it from other columns. |
| With a `CHECK` constraint | The engine must read the value to check the rule. |
| Partitioning column | The [partition function](/learn/partitioning/partition-function) must read the value. |
| In a full-text index | The engine must read the words. |
| `FILESTREAM` column | |
| Sparse column set | |

## More limits for randomized

With randomized encryption, equal values do not look equal. So a
column with **randomized** encryption cannot be:

- a **key column of an index**;
- in a **unique** constraint (and so not a primary key);
- in a **foreign key** constraint;
- referenced by **statistics**.

All four make the engine compare values. Deterministic encryption can
do these, because equal values have equal ciphertext.

> [!TIP]
> You do not have to learn the list as a list. Learn the question:
> *must the engine make, read or compare this value?* Then you can
> work out the answer for a column that you see for the first time.

## Key takeaways

- If the engine needs the plain text, the column cannot be encrypted.
- **Types** that are not supported: `xml`, `rowversion`, `image`,
  `text`, `ntext`, `sql_variant`, `hierarchyid`, `geography`,
  `geometry`, `vector`, alias and user-defined types.
- **Columns** that are not supported: `IDENTITY`, `ROWGUIDCOL`,
  `FILESTREAM`, computed, sparse column sets, partitioning columns,
  columns in full-text indexes, columns with `DEFAULT` or `CHECK`
  constraints.
- **Randomized** only: no index key, no unique constraint, no foreign
  key, no statistics.
