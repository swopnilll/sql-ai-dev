---
title: "GRANT, DENY, REVOKE: permissions on objects"
lede: A new user can come in to the database and can read nothing. This lesson is the last gate. Three statements give, block and remove a permission on a table, a view or a procedure.
quiz:
  - q: "A new user has no permission on SalesLT.Customer. Which statement lets the user read the table?"
    options:
      - "GRANT SELECT ON OBJECT::SalesLT.Customer TO SalesUser;"
      - "REVOKE SELECT ON OBJECT::SalesLT.Customer TO SalesUser;"
      - "ALTER USER SalesUser WITH SELECT;"
    answer: 0
    why: "GRANT gives a permission. REVOKE only removes a GRANT or a DENY."
  - q: "A user has a DENY for SELECT on a table, and no GRANT. You run REVOKE SELECT. Can the user read the table now?"
    options:
      - "Yes"
      - "No. The user now has nothing: no DENY and no GRANT"
    answer: 1
    why: "REVOKE removes the DENY. It does not give a permission."
  - q: "In GRANT SELECT ON OBJECT::SalesLT.Customer TO SalesUser, what is the securable?"
    options:
      - "SELECT"
      - "SalesLT.Customer"
      - "SalesUser"
    answer: 1
    why: "The securable is the thing that the permission is on. SELECT is the permission. SalesUser is the principal."
  - q: "Which permission lets a user run a stored procedure?"
    options:
      - "SELECT"
      - "ALTER"
      - "EXECUTE"
    answer: 2
    why: "EXECUTE is the permission to run a stored procedure."
  - q: "A user has only ALTER on a table. Can the user read its rows?"
    options:
      - "Yes"
      - "No. To read, the user needs SELECT"
    answer: 1
    why: "ALTER is for the structure of the object. Each permission is one task."
  - q: "Which function shows the permissions that you have on an object?"
    options:
      - "fn_my_permissions"
      - "sys.sql_logins"
      - "USER_NAME"
    answer: 0
    why: "SELECT * FROM fn_my_permissions('SalesLT.Customer', 'OBJECT');"
---

# GRANT, DENY, REVOKE: Permissions on Objects

In [Give a person access](/learn/security-and-compliance/give-a-person-access)
there were three gates. A new user is through gate 2: it can connect.
Gate 3 is this lesson.

```sql
-- In dp-800. A contained database user.
CREATE USER SalesUser WITH PASSWORD = 'Red-Tree-42';
```

```check
{
  "tag": "Predict",
  "q": "SalesUser runs SELECT * FROM SalesLT.Customer; one minute after the CREATE USER. What happens?",
  "options": ["It gets the rows", "The SELECT permission was denied"],
  "answer": 1,
  "hints": ["Who gave SalesUser a permission on this table?", null],
  "why": "A new user has no permission on your tables. That is the start for each user."
}
```

## One statement, four parts

![The four parts of GRANT SELECT ON OBJECT::SalesLT.Customer TO SalesUser. The action: GRANT, DENY or REVOKE. The permission: to do what. The securable: on which thing, an object or a schema. The principal: for whom, a user or a role.](sec-34-four-parts.svg)

> **Securable**: the thing that a permission is on. A table, a view, a
> procedure, a function, or a full schema.
>
> **Principal**: who gets the permission. A user or a role.

```check
{
  "q": "DENY EXECUTE ON OBJECT::dbo.uspPayInvoice TO Maria; Which part is the principal?",
  "options": ["DENY", "EXECUTE", "dbo.uspPayInvoice", "Maria"],
  "answer": 3,
  "hints": ["That is the action.", "That is the permission.", "That is the securable: the thing that the permission is on.", null],
  "why": "The principal is who. It comes after TO."
}
```

```check
{
  "tag": "Exam style",
  "q": "SalesUser must read all the tables of the schema SalesLT, also tables that are made later. Which securable do you use?",
  "options": ["ON OBJECT::SalesLT.Customer", "ON SCHEMA::SalesLT", "ON OBJECT::SalesLT"],
  "answer": 1,
  "hints": ["That is one table.", null, "SalesLT is a schema, not an object."],
  "why": "A permission on a schema is for all the objects of the schema. Note the two colons after SCHEMA and OBJECT."
}
```

## Three actions, three states

![A permission has three states: granted, nothing and denied. GRANT moves from nothing to granted. DENY moves from nothing to denied. REVOKE moves from granted or denied back to nothing.](sec-35-three-states.svg)

```check
{
  "q": "SalesUser has a GRANT for SELECT. You run REVOKE SELECT ON OBJECT::SalesLT.Customer TO SalesUser; In which state is the permission now?",
  "options": ["Granted", "Nothing", "Denied"],
  "answer": 1,
  "hints": ["REVOKE removes the GRANT.", null, "Only DENY makes the state Denied."],
  "why": "REVOKE goes back to the middle. SalesUser cannot read the table, the same as before the GRANT."
}
```

```check
{
  "tag": "Exam style",
  "q": "Maria has a DENY for SELECT on a table, and no GRANT. You run REVOKE SELECT … TO Maria. Can she read the table?",
  "options": ["Yes. The DENY is gone", "No. She now has nothing"],
  "answer": 1,
  "hints": ["The DENY is gone. But look at the picture: where does REVOKE stop?", null],
  "why": "REVOKE removes a DENY. It does not give a GRANT. No DENY is not the same as a permission."
}
```

```check
{
  "q": "Maria is a member of a role that has a GRANT for SELECT. Maria herself has a DENY for SELECT. Can she read the table?",
  "options": ["Yes. The GRANT is first", "No. A DENY is stronger than a GRANT"],
  "answer": 1,
  "hints": ["Look at the right box of the picture.", null],
  "why": "DENY is the statement that actively stops access. It is stronger than a GRANT from a different place."
}
```

## The permissions

![The permissions on an object. SELECT: read the rows. INSERT, UPDATE, DELETE: change the rows. EXECUTE: run a stored procedure. ALTER: change the structure, and not read the rows. VIEW CHANGE TRACKING: see which rows changed.](sec-36-the-permissions.svg)

A `SELECT` can be for some columns only:

```sql
GRANT SELECT ON OBJECT::SalesLT.Customer (FirstName, LastName) TO SalesUser;
```

```check
{
  "q": "Ben has only ALTER on SalesLT.Customer. Which of these can he do?",
  "options": ["Add a column to the table", "Read the rows", "Delete the rows"],
  "answer": 0,
  "hints": [null, "To read, he needs SELECT.", "To delete rows, he needs DELETE."],
  "why": "ALTER is for the structure. Each permission is one task."
}
```

## From nothing to granted, and back

Play it. Then answer.

```flow
{
  "title": "One permission, four moments",
  "actors": [
    { "id": "admin", "label": "You (dbo)", "icon": "user" },
    { "id": "tbl", "label": "SalesLT.Customer", "icon": "database" },
    { "id": "su", "label": "SalesUser", "icon": "user" }
  ],
  "steps": [
    {
      "title": "SalesUser runs a SELECT",
      "text": "There is no permission. The state is: nothing.",
      "from": "su", "to": "tbl", "label": "SELECT",
      "status": { "tbl": { "text": "SELECT: denied", "tone": "bad" } }
    },
    {
      "title": "You run GRANT",
      "text": "GRANT SELECT ON OBJECT::SalesLT.Customer TO SalesUser;",
      "from": "admin", "to": "tbl", "label": "GRANT SELECT",
      "status": { "tbl": { "text": "State: granted", "tone": "ok" } }
    },
    {
      "title": "SalesUser runs the SELECT again",
      "text": "Now it gets all the rows.",
      "from": "su", "to": "tbl", "label": "SELECT",
      "status": { "tbl": { "text": "SELECT: permitted", "tone": "ok" } }
    },
    {
      "title": "You run REVOKE",
      "text": "REVOKE SELECT ON OBJECT::SalesLT.Customer TO SalesUser;",
      "from": "admin", "to": "tbl", "label": "REVOKE SELECT",
      "status": { "tbl": { "text": "State: nothing", "tone": "info" } }
    },
    {
      "title": "SalesUser runs the SELECT one more time",
      "text": "It is refused, the same as at the start.",
      "from": "su", "to": "tbl", "label": "SELECT",
      "status": { "tbl": { "text": "SELECT: denied", "tone": "bad" } }
    }
  ]
}
```

To test as a different user, and to see your permissions:

```sql
EXECUTE AS USER = 'SalesUser';
SELECT * FROM fn_my_permissions('SalesLT.Customer', 'OBJECT');
REVERT;   -- back to yourself
```

```check
{
  "tag": "Exam style",
  "q": "You ran EXECUTE AS USER = 'SalesUser'; and no REVERT. Then you run GRANT SELECT ON OBJECT::SalesLT.Customer TO SalesUser; What happens?",
  "options": [
    "The permission is given",
    "An error. You cannot grant, deny or revoke permissions to yourself"
  ],
  "answer": 1,
  "hints": ["Who are you at this moment? You did not run REVERT.", null],
  "why": "You are SalesUser at this moment, and a principal cannot give a permission to itself. Run REVERT, then the GRANT."
}
```

```check
{
  "q": "After GRANT SELECT on the full table, fn_my_permissions shows one row for the table and one row for each column. Why?",
  "options": [
    "It is an error in the function",
    "A SELECT on the table is also a SELECT on each of its columns"
  ],
  "answer": 1,
  "hints": ["Look at the column-level GRANT above. A permission can be on a column.", null],
  "why": "SELECT can be for a table or for a column. A permission on the table includes all its columns, and the function shows the two levels."
}
```

> [!WARNING]
> **Exam traps**
>
> - **REVOKE** removes a GRANT **or** a DENY. It never gives access.
> - **DENY** is stronger than **GRANT**.
> - `ON OBJECT::` and `ON SCHEMA::` have **two colons**.
> - **ALTER** does not let you read the rows. **INSERT** does not let
>   you read them.
> - **EXECUTE** is for a stored procedure.
> - Columns go in **parentheses** after the object name.
> - You cannot grant a permission **to yourself**.

Next: [Column permissions, and a GRANT against a DENY](/learn/security-and-compliance/columns-and-competing-permissions).

## Key takeaways

- A new user starts with **nothing**.
- A statement has four parts: **action**, **permission**,
  **securable**, **principal**.
- **GRANT** gives. **DENY** blocks. **REVOKE** goes back to nothing.
- Give a permission to a **role**, then add members to the role.
- `fn_my_permissions` shows what you have.
