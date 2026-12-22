---
title: "Row-level security in practice: one table, three users"
lede: "Make row-level security on SalesLT.Product from the start to the end: two users, the function, the policy, the error from an indexed view, the test as each user, the two system views, and the order to remove it."
quiz:
  - q: "SalesReader and Black have SELECT on SalesLT.Product. There is no security policy. The table has 296 rows. How many rows does Black see?"
    options:
      - "296"
      - "89, the black products"
      - "0"
    answer: 0
    why: "SELECT on a table is for all its rows. Only a security policy removes rows."
  - q: "What does a predicate function give for a row that the user must NOT see?"
    options:
      - "The value 0"
      - "No row"
      - "An error"
    answer: 1
    why: "The function is a SELECT 1 with a WHERE. When the WHERE is false, the SELECT gives no row, and the row of the table is hidden."
  - q: "The function has the parameter @Color. The policy gives it the column Color. Must the two names be the same?"
    options:
      - "Yes"
      - "No. The policy gives the value of the column to the parameter by position"
    answer: 1
    why: "The names are usually the same, but that is not necessary."
  - q: "CREATE SECURITY POLICY on SalesLT.Product gives an error. An indexed view reads the table. What do you do?"
    options:
      - "Add WITH (STATE = OFF)"
      - "Drop the indexed view, then make the policy"
      - "Grant SELECT on the view"
    answer: 1
    why: "A table with a security policy cannot be under an indexed view. A read through the index of the view would go around the policy."
  - q: "How do you run a query as the user Black, without a new connection?"
    options:
      - "EXECUTE AS USER = 'Black'; then REVERT;"
      - "USE Black;"
      - "SET USER Black;"
    answer: 0
    why: "EXECUTE AS USER changes the user of the session. REVERT goes back to you."
  - q: "Which two system views show the policies and the predicates of a database?"
    options:
      - "sys.security_policies and sys.security_predicates"
      - "sys.masked_columns and sys.columns"
      - "sys.database_principals and sys.database_permissions"
    answer: 0
    why: "sys.security_policies has one row for each policy. sys.security_predicates has one row for each predicate in a policy."
  - q: "DROP FUNCTION Security.fn_ProductColor gives an error. Why?"
    options:
      - "A function with SCHEMABINDING cannot be dropped"
      - "A security policy still uses the function. Drop the policy first"
      - "Only sa can drop a function"
    answer: 1
    why: "The policy holds the function. Remove the policy, then the function."
  - q: "From which version of SQL Server is row-level security available?"
    options:
      - "SQL Server 2016"
      - "SQL Server 2022"
    answer: 0
    why: "SQL Server 2016 and later. It is also in Azure SQL Database."
---

# Row-Level Security in Practice: One Table, Three Users

In [Row-level security](/learn/security-and-compliance/row-level-security)
you saw the two objects: a **predicate function** and a **security
policy**. In this lesson you make them on your database `dp-800`, on
the table `SalesLT.Product`, and you test them.

Row-level security is available from **SQL Server 2016**, and in Azure
SQL Database.

## Before the policy

You are `dbo`. The table has **296** rows. You have the user
`SalesReader`. Make one more user, `Black`, and give the two users
`SELECT` on the table:

```sql
CREATE USER Black WITH PASSWORD = '<a strong password>';

GRANT SELECT ON SalesLT.Product TO SalesReader, Black;
```

```check
{
  "tag": "Predict",
  "q": "Black runs SELECT * FROM SalesLT.Product. There is no security policy. 89 of the 296 products are black. How many rows does Black get?",
  "options": ["89", "296", "0"],
  "answer": 1,
  "hints": ["The name of a user does not change a result. Nothing reads the name at this time.", null, "Black has SELECT on the table."],
  "why": "SELECT on a table is for all its rows. dbo, SalesReader and Black all get 296 rows."
}
```

## The goal

![Three users run the same query, SELECT star FROM SalesLT.Product. dbo gets 296 rows of all colours. SalesReader gets 39 rows, all Red. Black gets 89 rows, all Black. The table still has 296 rows.](sec-49-one-query-three-results.svg)

Two steps make this: **the function**, then **the policy**.

## Step 1: the function

```sql
CREATE SCHEMA Security;
GO

CREATE FUNCTION Security.fn_ProductColor(@Color AS nvarchar(15))
RETURNS TABLE
WITH SCHEMABINDING
AS
    RETURN
        SELECT 1 AS Result
        WHERE USER_NAME() = 'dbo'
           OR (USER_NAME() = 'SalesReader' AND @Color = 'Red')
           OR USER_NAME() = @Color;
GO
```

| Part | What it is for |
|---|---|
| `Security.` | A schema only for these objects. A good practice. It is not necessary. |
| `@Color` | The value of the row that the rule looks at. |
| `RETURNS TABLE` | The function must be an **inline table-valued function**. |
| `WITH SCHEMABINDING` | Nobody can drop or change an object that the function uses. |
| `SELECT 1 … WHERE` | The rule. **1**: the user sees the row. **No row**: the user does not. |

`USER_NAME()` gives the name of the user who runs the query.

```check
{
  "tag": "Predict",
  "q": "The user Black runs a query. The engine comes to a product with Color = 'Red' and runs the function with @Color = 'Red'. What does the function give?",
  "options": ["1", "0", "No row"],
  "answer": 2,
  "hints": ["Read the three lines of the WHERE with USER_NAME() = 'Black'. Is one of them true?", "The function has only SELECT 1. No part of it gives 0.", null],
  "why": "Black is not dbo, is not SalesReader, and 'Black' is not 'Red'. The WHERE is false, so SELECT 1 gives no row. The product is hidden from Black."
}
```

![A grid of three rows of the table and three users. Row Black: dbo 1, SalesReader no row, Black 1. Row Red: dbo 1, SalesReader 1, Black no row. Row White: dbo 1, SalesReader no row, Black no row.](sec-50-the-function-decides.svg)

```check
{
  "tag": "Exam style",
  "q": "You remove the line USER_NAME() = 'dbo' from the function. The policy is on. How many rows does dbo see?",
  "options": ["296. The owner of the database sees all rows", "0", "128, the red and the black rows"],
  "answer": 1,
  "hints": ["A security policy is for all users, also for dbo. Who does the function name now?", null, "dbo is not SalesReader and is not Black."],
  "why": "No line of the function is true for dbo, so each row is hidden. dbo sees all rows in this lesson only because the function names dbo."
}
```

## Step 2: the security policy

The function alone does nothing. A **security policy** puts it on a
table:

```sql
CREATE SECURITY POLICY Security.ProductColorPolicy
ADD FILTER PREDICATE Security.fn_ProductColor(Color)
ON SalesLT.Product
WITH (STATE = ON);
```

Read it from the end: on the table `SalesLT.Product`, for each row,
give the value of the column **`Color`** to the function. `STATE = ON`
starts the policy.

```check
{
  "q": "The parameter of the function is @Color, and the column of the table is Color. A different table has the column ProductColour. Can a policy give ProductColour to the same function?",
  "options": [
    "No. The name of the column and the name of the parameter must be the same",
    "Yes. The policy gives the value of the column to the parameter. The names can be different"
  ],
  "answer": 1,
  "hints": ["It is the same as a call of a function: fn(ProductColour). The function does not know the name of the column.", null],
  "why": "Only the value and its data type go to the function. The names are usually the same, because that is easier to read."
}
```

## The error: an indexed view

On the sample database, `CREATE SECURITY POLICY` gives an error. The
view `SalesLT.vProductAndDescription` reads `SalesLT.Product`, and the
view has an index.

```check
{
  "tag": "Predict",
  "q": "An indexed view keeps a copy of its rows in its index. Why does the engine not let a security policy and an indexed view be on the same table?",
  "options": [
    "A read through the index of the view would not go through the policy",
    "A policy makes the index too large",
    "A view cannot read a table in a different schema"
  ],
  "answer": 0,
  "hints": [null, "The policy does not change the size of an object.", "A view can read all schemas."],
  "why": "The policy is on the table. The index of the view has its own copy of the rows, so a user could read the hidden rows there."
}
```

Drop the view, then run `CREATE SECURITY POLICY` again:

```sql
DROP VIEW SalesLT.vProductAndDescription;
```

A view **without** an index is no problem. The policy filters its rows
also.

## Is there a step 3?

Does each user need `SELECT` on the function? That depends on the
policy:

| Policy made with | Users need `SELECT` on the function? |
|---|---|
| `SCHEMABINDING = ON` (the default) | **No** |
| `SCHEMABINDING = OFF` | **Yes**, and on the objects that the function uses |

```sql
-- only for a policy WITH (STATE = ON, SCHEMABINDING = OFF)
GRANT SELECT ON Security.fn_ProductColor TO SalesReader, Black;
```

```check
{
  "tag": "Exam style",
  "q": "A security policy is made with SCHEMABINDING = OFF. The users have SELECT on the table. Each query of the users on the table gives a permission error. What is missing?",
  "options": [
    "SELECT on the predicate function",
    "UNMASK on the table",
    "ALTER ANY SECURITY POLICY"
  ],
  "answer": 0,
  "hints": [null, "UNMASK is for dynamic data masking.", "That permission is for the person who makes the policy, not for a reader."],
  "why": "Without schema binding, the engine does a permission check on the function for each user. With the default, SCHEMABINDING = ON, there is no such check."
}
```

## Test it as each user

`EXECUTE AS USER` changes the user of your session. `REVERT` goes back
to you.

```sql
SELECT USER_NAME() AS Me, COUNT(*) AS NumberOfRows FROM SalesLT.Product;

EXECUTE AS USER = 'SalesReader';
SELECT USER_NAME() AS Me, COUNT(*) AS NumberOfRows FROM SalesLT.Product;
REVERT;

EXECUTE AS USER = 'Black';
SELECT USER_NAME() AS Me, COUNT(*) AS NumberOfRows FROM SalesLT.Product;
REVERT;
```

| Me | NumberOfRows |
|---|---|
| `dbo` | 296 |
| `SalesReader` | 39 |
| `Black` | 89 |

```check
{
  "tag": "Exam style",
  "q": "A new user, Maria, gets SELECT on SalesLT.Product. The policy is on, and nobody changes the function. What does SELECT * FROM SalesLT.Product give for Maria?",
  "options": [
    "296 rows",
    "A permission error",
    "0 rows and no error"
  ],
  "answer": 2,
  "hints": ["The function does not name Maria, and no product has the colour 'Maria'.", "She has SELECT on the table. A filter predicate does not give an error.", null],
  "why": "A filter predicate removes rows silently. A user that the function does not let through gets an empty result, not an error."
}
```

## Look at what is there

```sql
SELECT name, is_enabled, is_schema_bound
FROM sys.security_policies;

SELECT predicate_definition, predicate_type_desc, operation_desc
FROM sys.security_predicates;
```

- **`sys.security_policies`**: one row for each policy. Is it on?
- **`sys.security_predicates`**: one row for each predicate. Which
  function, `FILTER` or `BLOCK`, and for which operation.

## Stop it, or remove it

![To make: drop an indexed view if there is one, then CREATE FUNCTION, then CREATE SECURITY POLICY. To remove: DROP SECURITY POLICY, then DROP FUNCTION. Or only stop the policy with STATE = OFF.](sec-51-make-and-remove.svg)

```sql
ALTER SECURITY POLICY Security.ProductColorPolicy
WITH (STATE = OFF);          -- stop it, keep it

DROP SECURITY POLICY Security.ProductColorPolicy;   -- 1
DROP FUNCTION Security.fn_ProductColor;             -- 2
```

```check
{
  "q": "You run DROP FUNCTION Security.fn_ProductColor. The policy is there, with STATE = OFF. What is the result?",
  "options": [
    "The function is dropped, because the policy is off",
    "An error. The policy still uses the function",
    "The function and the policy are dropped together"
  ],
  "answer": 1,
  "hints": ["A policy that is off is still an object, and it still names the function.", null, "DROP FUNCTION drops one object."],
  "why": "STATE = OFF stops the filter. It does not remove the link between the policy and the function. Drop the policy first."
}
```

> [!WARNING]
> **Exam traps**
>
> - Row-level security: **SQL Server 2016** and later.
> - The function gives **1 or no row**. Not 1 or 0.
> - The function must be an **inline table-valued function**
>   (`RETURNS TABLE`), with **`SCHEMABINDING`**.
> - The name of the **parameter** and the name of the **column** can be
>   different.
> - **`dbo` is filtered also.** It sees all rows only if the function
>   lets it.
> - A user that the function does not let through: **0 rows, no
>   error**.
> - An **indexed view** on the table stops `CREATE SECURITY POLICY`.
> - `SELECT` on the function is necessary only with
>   **`SCHEMABINDING = OFF`** on the policy.
> - Remove: **policy first, then function**. `STATE = OFF` only stops
>   the policy.

## Key takeaways

- `SELECT` on a table gives all rows. The **policy** removes rows.
- **Function**: the rule, with `USER_NAME()` and a value of the row.
  **Policy**: puts the function on a table, with a column.
- Test with **`EXECUTE AS USER`** and **`REVERT`**.
- Look in **`sys.security_policies`** and
  **`sys.security_predicates`**.
- To remove: the policy, then the function.
