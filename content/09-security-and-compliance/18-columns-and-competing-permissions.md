---
title: "Column permissions, and a GRANT against a DENY"
lede: A permission can be for some columns only. And a user can have a GRANT from one place and a DENY from a different place. This lesson shows which one is stronger, and the one case where a GRANT removes a DENY.
quiz:
  - q: "SalesUser has SELECT on three columns of a table and on nothing more. It runs SELECT * on the table. What happens?"
    options:
      - "It gets the three columns"
      - "The SELECT is refused"
    answer: 1
    why: "The star means all the columns. One column with no permission stops all of the SELECT."
  - q: "A user has a GRANT for SELECT on a table. A role of which the user is a member has a DENY. Can the user read the table?"
    options:
      - "Yes"
      - "No. The DENY is stronger"
    answer: 1
    why: "The engine puts the permissions of the user and of its roles together. One DENY is sufficient to stop."
  - q: "You run DENY SELECT on a column TO SalesUser. Then you run GRANT SELECT on the same column TO SalesUser. What is the state?"
    options:
      - "Denied. A DENY is always stronger"
      - "Granted. For the same principal and the same securable, the last statement stays"
    answer: 1
    why: "One principal on one securable has one state. The GRANT replaces the DENY."
  - q: "A role has a DENY. The user has a GRANT. You run REVOKE on the role. Can the user read the table?"
    options:
      - "Yes. The DENY is gone, and the GRANT of the user is still there"
      - "No. REVOKE never gives access"
    answer: 0
    why: "REVOKE gave nothing. It removed the DENY of the role. The GRANT was there all the time."
  - q: "You run DROP ROLE NoAccessRole. The role has one member. What happens?"
    options:
      - "The role and the member are deleted"
      - "An error. Remove the member first"
    answer: 1
    why: "ALTER ROLE NoAccessRole DROP MEMBER SalesUser; then DROP ROLE NoAccessRole;"
  - q: "Which statement adds SalesUser to the role NoAccessRole?"
    options:
      - "GRANT NoAccessRole TO SalesUser;"
      - "ALTER ROLE NoAccessRole ADD MEMBER SalesUser;"
      - "ALTER USER SalesUser ADD ROLE NoAccessRole;"
    answer: 1
    why: "You alter the role, not the user."
---

# Column Permissions, and a GRANT against a DENY

In [GRANT, DENY, REVOKE](/learn/security-and-compliance/grant-deny-revoke)
a permission was on a full table. Some columns are too sensitive for
that.

## Some columns only

```sql
GRANT SELECT ON OBJECT::SalesLT.Customer
    (CustomerID, CompanyName, SalesPerson) TO SalesUser;
```

```check
{
  "tag": "Predict",
  "q": "SalesUser has SELECT on these three columns and on nothing more. It runs SELECT * FROM SalesLT.Customer; What happens?",
  "options": [
    "It gets the three columns. The other columns are hidden",
    "The SELECT is refused",
    "It gets all the columns"
  ],
  "answer": 1,
  "hints": ["The engine does not hide columns for you. What does the star ask for?", null, "It has no permission on the other columns."],
  "why": "The star means each column of the table. SalesUser has no permission on most of them, so all of the statement is refused."
}
```

![SalesUser has a GRANT for SELECT on CustomerID, CompanyName and SalesPerson, and no permission on EmailAddress, Phone and PasswordHash. SELECT star is refused. A SELECT of the three columns works.](sec-37-some-columns.svg)

```check
{
  "q": "You run REVOKE SELECT ON OBJECT::SalesLT.Customer (CompanyName) TO SalesUser; Which query works now?",
  "options": [
    "SELECT CustomerID, CompanyName, SalesPerson FROM SalesLT.Customer;",
    "SELECT CustomerID, SalesPerson FROM SalesLT.Customer;"
  ],
  "answer": 1,
  "hints": ["CompanyName is in the list, and its permission is gone.", null],
  "why": "Two columns are left. A query can name only those two."
}
```

## The same principal: the last statement stays

```check
{
  "tag": "Predict",
  "q": "You run DENY SELECT … (CompanyName) TO SalesUser; Then you run GRANT SELECT … (CompanyName) TO SalesUser; Same user, same column. What is the state?",
  "options": ["Denied. A DENY is stronger", "Granted"],
  "answer": 1,
  "hints": ["Can one user be granted and denied on the same column at the same time? The engine keeps one state.", null],
  "why": "The GRANT replaces the DENY. You said DENY, then you said GRANT to the same principal for the same thing. The last one is what you want."
}
```

![First, DENY SELECT on the column CompanyName to SalesUser: denied. Then, GRANT SELECT on the same column to the same user: the GRANT replaces the DENY. One principal on one securable has one state.](sec-38-same-principal.svg)

## Two principals: the DENY is stronger

Now SalesUser gets `SELECT` on the full table. And a role gets a
`DENY`.

```sql
GRANT SELECT ON OBJECT::SalesLT.Customer TO SalesUser;

CREATE ROLE NoAccessRole;
DENY SELECT ON OBJECT::SalesLT.Customer TO NoAccessRole;
ALTER ROLE NoAccessRole ADD MEMBER SalesUser;
```

```check
{
  "tag": "Predict",
  "q": "SalesUser has a GRANT. Its role has a DENY. SalesUser runs SELECT * FROM SalesLT.Customer; What happens?",
  "options": ["It gets the rows. The GRANT is on the user itself", "The SELECT is refused"],
  "answer": 1,
  "hints": ["The GRANT and the DENY are for two different principals, so the one does not replace the other. The two exist. Which is stronger?", null],
  "why": "The engine puts together the permissions of the user and of all its roles. If one of them is a DENY, the result is a DENY."
}
```

![The user SalesUser has a GRANT and its role NoAccessRole has a DENY: SalesUser cannot read. After REVOKE on the role, the role has nothing and the GRANT of the user is still there: SalesUser can read.](sec-39-user-and-role.svg)

```check
{
  "tag": "Exam style",
  "q": "You run REVOKE SELECT ON OBJECT::SalesLT.Customer TO NoAccessRole; SalesUser is still a member. Can SalesUser read the table?",
  "options": [
    "No. REVOKE never gives access",
    "Yes. The DENY of the role is gone, and the GRANT of the user is still there"
  ],
  "answer": 1,
  "hints": ["Correct, REVOKE gave nothing. But what did it remove? And what does SalesUser have of its own?", null],
  "why": "REVOKE removed the DENY of the role. The GRANT of the user was there all the time, below the DENY."
}
```

```check
{
  "tag": "Exam style",
  "q": "In which case does a GRANT win against a DENY?",
  "options": [
    "The GRANT is for the user, the DENY is for a role of the user",
    "The GRANT comes after the DENY, for the same principal and the same securable",
    "Never"
  ],
  "answer": 1,
  "hints": ["Two principals: the two statements exist together, and the DENY is stronger.", null, "Look at the second picture."],
  "why": "Same principal and same securable: the last statement stays. Different principals: the DENY is stronger."
}
```

## Delete the role

```check
{
  "q": "You run DROP ROLE NoAccessRole; SalesUser is still a member. What happens?",
  "options": ["The role is deleted", "An error. The role has a member"],
  "answer": 1,
  "hints": ["A role with members cannot be deleted.", null],
  "why": "Remove the members first."
}
```

```sql
ALTER ROLE NoAccessRole DROP MEMBER SalesUser;
DROP ROLE NoAccessRole;
```

One more trap from the editor: if a statement gives an error after
`EXECUTE AS USER`, the `REVERT` below it does not run. You are still
that user. Run `REVERT` by itself.

> [!WARNING]
> **Exam traps**
>
> - `SELECT *` needs a permission on **each column**.
> - **Same principal, same securable**: the last statement stays. A
>   GRANT replaces a DENY.
> - **Different principals** (a user and its role): the **DENY** is
>   stronger.
> - REVOKE of a DENY on a role can **open** access, if the user has a
>   GRANT of its own.
> - `ALTER ROLE … ADD MEMBER` and `DROP MEMBER`. A role with members
>   **cannot be dropped**.

Next: [Permissions for Microsoft Entra users, and one exception](/learn/security-and-compliance/permissions-for-entra-users).

## Key takeaways

- A permission can be on **columns**: put them in parentheses.
- The engine puts together the permissions of a **user and its
  roles**. One **DENY** stops.
- For **one principal** on one securable there is **one state**: the
  last statement.
- Remove the members, then **`DROP ROLE`**.
