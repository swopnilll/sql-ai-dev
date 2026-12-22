---
title: "Who sees through a mask, and what a mask cannot stop"
lede: A mask is not for all users. Some permissions show the real value, and one permission lets a person make the masks. This lesson shows them, the two ways around a mask in Fabric, and why a mask alone is not security.
quiz:
  - q: "A user has SELECT on a table with a masked column, and no other permission. What does the user see in that column?"
    options:
      - "The masked value"
      - "The real value"
      - "An error"
    answer: 0
    why: "SELECT lets the user read the column. The mask stays."
  - q: "Which permission shows the real value of a masked column?"
    options:
      - "ALTER ANY MASK"
      - "UNMASK"
      - "VIEW DEFINITION"
    answer: 1
    why: "UNMASK, together with SELECT."
  - q: "A security officer must add and remove masks on tables that exist. Which permissions?"
    options:
      - "UNMASK"
      - "ALTER ANY MASK, and ALTER on the table"
      - "SELECT"
    answer: 1
    why: "ALTER ANY MASK is the permission to add, change or remove a mask. The officer also needs ALTER on the table."
  - q: "Which permission on the database includes UNMASK and ALTER ANY MASK?"
    options:
      - "SELECT"
      - "CONTROL"
      - "EXECUTE"
    answer: 1
    why: "CONTROL includes the two."
  - q: "In Fabric, which workspace roles see the real values of a masked column?"
    options:
      - "All four"
      - "Contributor, Member and Admin"
      - "Only Viewer"
    answer: 1
    why: "Contributor and higher have full access to the data. A Viewer sees the mask."
  - q: "The column Country is masked. A user runs a query with WHERE Country = 'United States'. What is the result?"
    options:
      - "No rows. The filter sees XXXX"
      - "The rows of the United States, with XXXX in the column"
    answer: 1
    why: "WHERE uses the real value. So the user now knows the country of those rows."
  - q: "From which version can you grant UNMASK on one schema, one table or one column?"
    options:
      - "SQL Server 2016"
      - "SQL Server 2022"
    answer: 1
    why: "Before SQL Server 2022, UNMASK was only for the full database."
---

# Who Sees Through a Mask, and What a Mask Cannot Stop

In [Dynamic data masking](/learn/security-and-compliance/dynamic-data-masking)
you saw the real values, and `SalesReader` saw the masks.

```check
{
  "tag": "Predict",
  "q": "The two of you ran the same SELECT on the same table. What is different between you and SalesReader?",
  "options": ["The query", "The permissions", "The table"],
  "answer": 1,
  "hints": ["It was the same query.", null, "It was the same table."],
  "why": "A mask is for users with only SELECT. You are the owner: you have more than SELECT."
}
```

## Three permissions

![SELECT sees the mask. UNMASK sees the real value. ALTER ANY MASK, with ALTER on the table, adds and removes masks. CONTROL on the database includes UNMASK and ALTER ANY MASK. In Fabric, Contributor and higher see the real values, and Read all data using Apache Spark reads OneLake with no mask.](sec-47-mask-permissions.svg)

```sql
GRANT UNMASK TO SupportLead;                               -- the full database
GRANT UNMASK ON SalesLT.Customer(EmailAddress) TO Maria;   -- one column
```

A `GRANT UNMASK` on a schema, a table or a column is possible in
**SQL Server 2022** and later.

```check
{
  "q": "Maria has SELECT on the table, and UNMASK on the column EmailAddress only. The columns Phone and EmailAddress have a mask. What does she see?",
  "options": [
    "The real email address and the real phone number",
    "The real email address and a masked phone number",
    "Two masked values"
  ],
  "answer": 1,
  "hints": ["Her UNMASK is on one column.", null, "She has UNMASK on EmailAddress."],
  "why": "UNMASK on a column shows the real value of that column only."
}
```

```check
{
  "tag": "Exam style",
  "q": "A security officer must add masks to columns of tables that exist. The officer must not see the real values. Which permissions do you give?",
  "options": [
    "CONTROL on the database",
    "ALTER ANY MASK, and ALTER on the tables",
    "UNMASK"
  ],
  "answer": 1,
  "hints": ["CONTROL includes UNMASK, so the officer would see the real values.", null, "UNMASK shows the real values. It does not make a mask."],
  "why": "ALTER ANY MASK is for the masks. It does not show the real values."
}
```

```check
{
  "q": "You make a new table, and one of its columns has MASKED WITH in the CREATE TABLE statement. Do you need ALTER ANY MASK?",
  "options": ["Yes, always", "No. The permissions to make a table are sufficient"],
  "answer": 1,
  "hints": ["ALTER ANY MASK is for a table that exists.", null],
  "why": "In CREATE TABLE, the mask is a part of the new table. You need CREATE TABLE and ALTER on the schema, as for each table."
}
```

## Fabric: two ways around a mask

```check
{
  "tag": "Exam style",
  "q": "You share a SQL database in Fabric with Ben and select 'Read all data using Apache Spark'. A column has a mask. Can Ben read the real values?",
  "options": ["No. The mask is for all readers", "Yes. He can read the data in OneLake directly"],
  "answer": 1,
  "hints": ["The mask is made by the SQL engine at the time of a query. Does Spark go through the SQL engine?", null],
  "why": "The data of the item is in OneLake. Spark reads it there, and the SQL engine is not in between, so there is no mask."
}
```

The second way is a role: a **Contributor**, **Member** or **Admin** of
the workspace has full access to the data and sees the real values.

## A mask does not stop a guess

```check
{
  "tag": "Predict",
  "q": "The column Country is masked with default(). SalesReader runs: SELECT Name, Country FROM Customers WHERE Country = 'United States'; What is the result?",
  "options": [
    "No rows. The filter compares with XXXX",
    "The rows of the United States, with XXXX in the column",
    "An error. A masked column cannot be in WHERE"
  ],
  "answer": 1,
  "hints": ["The mask is put on the result, at the end. The filter is before that.", null, "A masked column is a normal column for the engine."],
  "why": "WHERE, JOIN and ORDER BY use the real value. Only the value that is shown is masked."
}
```

![A query with no WHERE shows XXXX for each country. A query with WHERE Country = 'United States' gives only two rows, with XXXX. The reader now knows the country of those rows.](sec-48-the-guess.svg)

The same with `random`: `WHERE CustomerID = 1` finds the real customer
1, also when the column shows 7. That is good for a join. It is bad
for a secret.

```check
{
  "tag": "Exam style",
  "q": "A salary column must be a secret for the user HrReader. Not a part of it, and not by a guess. What do you use?",
  "options": [
    "A mask with default()",
    "No SELECT permission on the column, or encryption of the column",
    "A mask with random(1, 10)"
  ],
  "answer": 1,
  "hints": ["With WHERE Salary > 100000 the user can find the range of each salary.", null, "WHERE still uses the real salary."],
  "why": "A mask is for display. For a real secret, use a column permission, row-level security or Always Encrypted. A mask is used together with them, not in their place."
}
```

> [!WARNING]
> **Exam traps**
>
> - **SELECT**: the mask. **SELECT + UNMASK**: the real value.
> - **ALTER ANY MASK** + **ALTER** on the table: add, change, remove a
>   mask. For a security officer.
> - **CONTROL** includes UNMASK and ALTER ANY MASK.
> - UNMASK on a schema, a table or a column: **SQL Server 2022**.
> - Fabric: **Contributor and higher** see the real values. **Read all
>   data using Apache Spark** goes around the mask.
> - A mask does **not** stop a `WHERE`. It is not encryption.

## Key takeaways

- A mask is for users with **only SELECT**.
- **UNMASK** shows the real value. **ALTER ANY MASK** makes the masks.
  **CONTROL** has the two.
- In Fabric, a high workspace role or a read from **OneLake** shows
  the real data.
- Use a mask **together with** permissions, row-level security and
  encryption.
