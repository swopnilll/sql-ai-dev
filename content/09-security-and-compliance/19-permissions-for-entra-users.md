---
title: "Permissions for Microsoft Entra users, and one exception"
lede: GRANT, DENY and REVOKE are the same for a user that signs in with Microsoft Entra ID, in Azure SQL Database and in Fabric. This lesson shows that, then the one case where a DENY does not stop a GRANT, and the page in Fabric that makes roles with no T-SQL.
quiz:
  - q: "Which statement gives a Microsoft Entra user SELECT on a table?"
    options:
      - "GRANT SELECT ON OBJECT::SalesLT.Address TO [maria@contoso.com];"
      - "GRANT SELECT ON OBJECT::SalesLT.Address TO EXTERNAL PROVIDER;"
      - "A role in Access control (IAM)"
    answer: 0
    why: "The same GRANT as for each user. The name of the Microsoft Entra user is in square brackets."
  - q: "Maria has DENY SELECT on a full table and GRANT SELECT on two of its columns. She selects only those two columns. What happens?"
    options:
      - "It is refused. A DENY is always stronger"
      - "It works. A table-level DENY does not take precedence over a column-level GRANT"
    answer: 1
    why: "This is the exception. It is kept for backward compatibility, and Microsoft says that a future release will remove it."
  - q: "In the same situation, Maria runs SELECT * on the table. What happens?"
    options:
      - "It works"
      - "It is refused"
    answer: 1
    why: "The star includes the columns that have no GRANT. For them, the DENY on the table stops her."
  - q: "Where in a SQL database in Fabric can you make a role and add people to it with no T-SQL?"
    options:
      - "Security > Manage SQL security"
      - "Workspace > Manage access"
      - "The OneLake catalog"
    answer: 0
    why: "Manage SQL security makes database roles. Manage access on the workspace gives workspace roles."
  - q: "The role of Maria has GRANT SELECT on the schema SalesLT. Maria herself has DENY SELECT on SalesLT.Address. Can she run SELECT * FROM SalesLT.Address?"
    options:
      - "Yes"
      - "No. The DENY of the user is stronger than the GRANT of the role"
    answer: 1
    why: "Two principals. One DENY is sufficient."
  - q: "Does CREATE USER … FROM EXTERNAL PROVIDER work in a SQL database in Fabric?"
    options:
      - "Yes"
      - "No. Fabric has no users"
    answer: 0
    why: "It is the same engine. The statement adds the Microsoft Entra identity as a user of the database."
---

# Permissions for Microsoft Entra Users, and One Exception

Until now the permissions were for `SalesUser`, a user with a
password. Maria signs in with Microsoft Entra ID.

```sql
-- From a Microsoft Entra connection
CREATE USER [maria@contoso.com] FROM EXTERNAL PROVIDER;
```

```check
{
  "tag": "Predict",
  "q": "Maria connects with Microsoft Entra authentication. It works. She runs a SELECT on SalesLT.Address. What happens?",
  "options": ["She gets the rows. Microsoft Entra ID trusts her", "The SELECT permission was denied"],
  "answer": 1,
  "hints": ["Microsoft Entra ID says who she is. Does it say what she can do in your database?", null],
  "why": "A new user starts with nothing. How the user signed in changes nothing in that."
}
```

## The same three statements

![A user with a password and a Microsoft Entra user. Gate 2 is different: a password hash, or a token. Gate 3 is the same: GRANT, DENY and REVOKE, with the name of the user after TO.](sec-40-only-the-name.svg)

```sql
GRANT SELECT ON OBJECT::SalesLT.Address (AddressID, City)
    TO [maria@contoso.com];
```

```check
{
  "q": "After this GRANT, Maria runs SELECT * FROM SalesLT.Address; What happens?",
  "options": ["She gets two columns", "It is refused: no permission on the column AddressLine1"],
  "answer": 1,
  "hints": ["You saw this with SalesUser. What does the star ask for?", null],
  "why": "The same as before. The star is all the columns, and she has two."
}
```

## The exception

Now a `DENY` on the full table, for the same user.

```sql
DENY SELECT ON OBJECT::SalesLT.Address TO [maria@contoso.com];
```

```check
{
  "tag": "Predict",
  "q": "Maria has DENY SELECT on the full table, and GRANT SELECT on AddressID and City. She runs SELECT AddressID, City FROM SalesLT.Address; What do you think?",
  "options": ["It is refused. A DENY stops", "It works"],
  "answer": 1,
  "hints": ["That is the rule that you know, and it is logical. But this lesson has 'one exception' in its name.", null],
  "why": "It works. A table-level DENY does not take precedence over a column-level GRANT. It is the one place where a DENY is not stronger."
}
```

![The table SalesLT.Address has a DENY for SELECT on the full table. The columns AddressID and City have a GRANT and can be read. The other columns are denied.](sec-41-the-exception.svg)

Microsoft keeps this for **backward compatibility** and says that a
future release will remove it.

```check
{
  "tag": "Exam style",
  "q": "A user must read two columns of a table and no other column. Which is the safe design?",
  "options": [
    "DENY SELECT on the table, and GRANT SELECT on the two columns",
    "GRANT SELECT on the two columns, and no DENY"
  ],
  "answer": 1,
  "hints": ["It works today because of the exception. Microsoft says that the exception will be removed. Then the DENY stops the two columns.", null],
  "why": "With no permission on the other columns, the user cannot read them. A DENY is not necessary, and your design does not depend on an exception."
}
```

## The same in Fabric

A SQL database in Fabric has the same engine. You, an Admin of the
workspace, read all the tables. Maria reads nothing.

```check
{
  "q": "In the SQL database in Fabric you run CREATE USER [maria@contoso.com] FROM EXTERNAL PROVIDER; and then GRANT SELECT … (AddressID, City) TO [maria@contoso.com]; Does it work?",
  "options": ["No. In Fabric you can use only workspace roles and shares", "Yes. It is the same T-SQL"],
  "answer": 1,
  "hints": ["Roles and shares let a person in. Inside the database, it is the SQL engine that you know.", null],
  "why": "CREATE USER, GRANT, DENY and REVOKE work in a SQL database in Fabric. The exception of the column-level GRANT is there too."
}
```

## Fabric only: Manage SQL security

Fabric adds a page that makes database roles for you.

![Security, then Manage SQL security. Step 1: a new role, SalesLTRole. Step 2: select a schema and the permissions Select, Insert, Update, Delete, Execute. Step 3: Manage access, add Maria to the role. The same as CREATE ROLE, GRANT ON SCHEMA and ALTER ROLE ADD MEMBER.](sec-42-manage-sql-security.svg)

```check
{
  "q": "You add Maria to SalesLTRole, with Select on the schema SalesLT. Which tables can she read now?",
  "options": ["All the tables of the database", "The tables of the schema SalesLT", "Only SalesLT.Address"],
  "answer": 1,
  "hints": ["The permission is on one schema. The tables of dbo are not in it.", null, "A permission on a schema is for all its objects."],
  "why": "The role has SELECT on the schema SalesLT. Tables in dbo stay closed."
}
```

```check
{
  "tag": "Exam style",
  "q": "Maria opens the SQL database in Fabric. Does she see Manage SQL security?",
  "options": ["Yes. All the users see it", "No. It is for a person who manages the database"],
  "answer": 1,
  "hints": ["If she could, she could add herself to db_owner.", null],
  "why": "A person with only read permissions cannot manage the roles."
}
```

## All of it together

Maria now has three things. Her **role**: `GRANT SELECT` on the schema
`SalesLT`. **Herself**: `DENY SELECT` on the table `SalesLT.Address`,
and `GRANT SELECT` on two of its columns.

```check
{
  "tag": "Predict",
  "q": "Maria runs SELECT * FROM SalesLT.Address; What happens?",
  "options": ["It works. Her role has SELECT on all of the schema", "It is refused"],
  "answer": 1,
  "hints": ["A GRANT from the role and a DENY on the user. Two principals. Which is stronger?", null],
  "why": "The DENY of the user is stronger than the GRANT of the role. The same rule as in the last lesson."
}
```

![Four queries of Maria. SELECT star from SalesLT.Customer works because of the role. SELECT star from SalesLT.Address is refused because of her DENY. SELECT AddressID, City from SalesLT.Address works because of the column exception. SELECT star from dbo.ErrorLog is refused because there is no permission.](sec-43-four-queries.svg)

> [!NOTE]
> The **Reader** role in Access control (IAM) lets Maria open the
> database in the Azure portal, where the query editor is. It gives no
> permission on a table.

> [!WARNING]
> **Exam traps**
>
> - GRANT, DENY and REVOKE are the **same** for a Microsoft Entra
>   user. The name is in **square brackets**.
> - **A table-level DENY does not take precedence over a column-level
>   GRANT.** Backward compatibility. To be removed in a future
>   release.
> - `SELECT *` is still refused in that case.
> - Fabric: `CREATE USER … FROM EXTERNAL PROVIDER` and `GRANT` work.
> - Fabric: **Security > Manage SQL security** makes database roles.
>   **Workspace > Manage access** gives workspace roles. They are not
>   the same.
> - A DENY on the user is stronger than a GRANT of its role.

Next: [Dynamic data masking](/learn/security-and-compliance/dynamic-data-masking).

## Key takeaways

- The **authentication** is different. The **permissions** are the
  same.
- One exception: a **column-level GRANT** is not stopped by a
  **table-level DENY**. Do not design with it.
- Fabric has the same T-SQL, and a page, **Manage SQL security**, for
  roles.
