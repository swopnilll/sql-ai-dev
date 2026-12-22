---
title: "Row-Level Security: the same table, different rows"
lede: "Row-Level Security filters or blocks rows after object permission has been granted. Build an active mental model for predicate functions, security policies, filter versus block predicates, and DP-800 exam traps."
mins: 11
quiz:
  - q: "A user has SELECT on Sales.Orders. With an enabled RLS filter predicate, what can still happen?"
    options:
      - "The user can see only the rows allowed by the predicate"
      - "The user automatically sees every row because SELECT overrides RLS"
      - "The user can see no columns"
    answer: 0
    why: "Object permission answers whether the user can query the table. RLS then decides which rows are visible to that user."
  - q: "Which two objects are central to an RLS filter design?"
    options:
      - "An inline table-valued predicate function and a security policy"
      - "A dynamic data mask and an index"
      - "A stored procedure and a database backup"
    answer: 0
    why: "The predicate function decides whether a row qualifies. The security policy binds that predicate to the target table."
  - q: "What does a FILTER predicate do to a disallowed row in a SELECT?"
    options:
      - "Returns the row with masked values"
      - "Silently removes the row from the result"
      - "Raises an error for every query"
    answer: 1
    why: "Filter predicates make disallowed rows unavailable to read operations. If every row is filtered, the query returns an empty result."
  - q: "Which statement about dbo and db_owner is correct when RLS is enabled?"
    options:
      - "They automatically bypass every policy"
      - "They are filtered too unless the predicate explicitly allows them"
      - "They cannot create or alter a security policy"
    answer: 1
    why: "Security policies apply to all users, including dbo and db_owner. Write an explicit manager or administrator allowance only when it is required."
  - q: "Which predicate type is designed to stop a write that would violate the rule?"
    options:
      - "BLOCK predicate"
      - "FILTER predicate"
      - "Dynamic data mask"
    answer: 0
    why: "A block predicate explicitly prevents a disallowed INSERT, UPDATE, or DELETE operation. A filter predicate controls row visibility and accessibility."
---

# Row-Level Security: the Same Table, Different Rows

Row-Level Security (RLS) controls **which rows** a caller can access. It is
not a substitute for object permissions, column permissions, Dynamic Data
Masking, or encryption. They solve different problems and can be used
together.

This lesson uses a sales table. A sales representative should see only their
own orders; a manager should see every order. Answer the checkpoints first—the
explanation unlocks after the right choice.

## Start with the two security gates

| Gate | Question it answers | Example |
|---|---|---|
| **Object permission** | May this user query `Sales.Orders` at all? | `GRANT SELECT ON Sales.Orders` |
| **Row-Level Security** | Of the permitted table's rows, which ones may this user access? | SalesRep1 sees only rows where `SalesRep = 'SalesRep1'` |

RLS is useful for multi-tenant applications, departments, regions, and
sales-rep ownership—any case in which people use the same table but must see a
different subset.

## Checkpoint 1: choose the right control

```check
{
  "tag": "Exam stem",
  "q": "A company stores every tenant's orders in one table. Each customer must see only its own tenant's rows, while the application uses the same table and query pattern for everyone. Which control is designed for this requirement?",
  "options": [
    "Row-Level Security",
    "Dynamic Data Masking",
    "A column alias"
  ],
  "answer": 0,
  "hints": [null, "Masking changes the display of a value; it does not choose which rows exist in the result.", "An alias changes a result heading, not access."],
  "why": "RLS applies a predicate to each row. The query can target one table, while the predicate limits each caller to the rows they are allowed to access."
}
```

Granting `SELECT` is still necessary for a caller to query the table. RLS
then reduces the rows returned or accessible. A user without `SELECT` does
not gain access merely because an RLS policy exists.

## Checkpoint 2: build the filter

```check
{
  "tag": "Build the policy",
  "q": "Which sequence creates a basic RLS filter on Sales.Orders?",
  "options": [
    "Create an inline table-valued predicate function, then bind it to the table with a security policy",
    "Create a dynamic data mask, then add an index",
    "Grant SELECT to every user, then rename the table"
  ],
  "answer": 0,
  "hints": [null, "A mask changes displayed values, not row eligibility.", "A table name does not express a caller-specific rule."],
  "why": "The inline table-valued function defines the rule. The security policy is the object that enforces that function against a target table."
}
```

The predicate function returns one row when the caller can access the target
row and no row when they cannot. This example allows a rep to see their own
orders and allows the Manager user to see every row.

```sql
CREATE SCHEMA Security;
GO

CREATE FUNCTION Security.fn_orders_for_user(@SalesRep nvarchar(128))
RETURNS TABLE
WITH SCHEMABINDING
AS
    RETURN
        SELECT 1 AS fn_orders_for_user_result
        WHERE @SalesRep = USER_NAME()
           OR USER_NAME() = N'Manager';
GO

CREATE SECURITY POLICY Security.OrdersByRepPolicy
ADD FILTER PREDICATE Security.fn_orders_for_user(SalesRep)
ON Sales.Orders
WITH (STATE = ON);
GO
```

Read that policy from inside out:

1. For each `Sales.Orders` row, SQL Server passes `SalesRep` to the
   predicate function.
2. The function returns a row for that sales representative, or for
   `Manager`.
3. The security policy filters the table according to that result.

```mermaid
flowchart LR
  Query[SalesRep1 queries Sales.Orders] --> Permission[SELECT permission]
  Permission --> Policy[Security policy]
  Policy --> Predicate[Predicate checks\nSalesRep = USER_NAME()]
  Predicate --> Own[Own rows returned]
  Predicate --> Other[Other rows silently filtered]
```

## Checkpoint 3: filter or block?

```check
{
  "tag": "DML trap",
  "q": "A salesperson should be unable to insert an order for another salesperson. Which addition is designed to stop that write rather than merely hide rows later?",
  "options": [
    "A BLOCK predicate, for example AFTER INSERT",
    "A FILTER predicate only",
    "A Dynamic Data Mask"
  ],
  "answer": 0,
  "hints": [null, "A filter predicate can leave a changed row hidden afterward; it does not explicitly block a violating insert.", "Masking changes presentation, not write authorization."],
  "why": "Block predicates explicitly reject writes that violate the predicate. Use them when the rule must stop a caller from creating or changing a disallowed row."
}
```

The two predicate types answer different questions:

| Predicate | What it does | Operations to remember |
|---|---|---|
| **FILTER** | Silently makes disallowed rows unavailable | `SELECT`, `UPDATE`, and `DELETE` are affected; a caller cannot access rows filtered out |
| **BLOCK** | Raises an error for a write that violates the rule | `AFTER INSERT`, `AFTER UPDATE`, `BEFORE UPDATE`, or `BEFORE DELETE` |

For example, a policy can include a block predicate alongside the filter:

```sql
ALTER SECURITY POLICY Security.OrdersByRepPolicy
ADD BLOCK PREDICATE Security.fn_orders_for_user(SalesRep)
ON Sales.Orders AFTER INSERT;
GO
```

> [!WARNING]
> “A user cannot see the row after the update” is not the same as “the update
> was prevented.” When the requirement says **must not write** another user's
> or tenant's data, look for a **BLOCK** predicate.

## Checkpoint 4: the administrator trap

```check
{
  "tag": "Exam trap",
  "q": "A db_owner queries Sales.Orders after the enabled policy is created. What should you expect if the predicate does not contain a db_owner or manager allowance?",
  "options": [
    "The db_owner is filtered by the policy like any other user",
    "The db_owner always sees every row",
    "The policy switches itself off for administrators"
  ],
  "answer": 0,
  "hints": [null, "RLS does not grant an automatic administrator bypass.", "Enabled policies stay enabled until someone changes their state or drops them."],
  "why": "RLS policies apply to dbo, db_owner, and table owners too. If a support or manager role must see all rows, the predicate must expressly permit it."
}
```

Do not write an administrator bypass by habit. Add it only when the
requirement calls for it. The `Manager` check in this lesson is intentional:

```sql
WHERE @SalesRep = USER_NAME()
   OR USER_NAME() = N'Manager'
```

The same rule can use a tenant identifier, a database role, or a lookup table
instead of `USER_NAME()`. The exam skill is to recognise the **predicate
rule**, not to memorise only this username example.

## Enable, inspect, and change a policy

The policy in the example is active because of `WITH (STATE = ON)`. During
maintenance, a privileged policy manager can turn it off or drop it:

```sql
ALTER SECURITY POLICY Security.OrdersByRepPolicy
WITH (STATE = OFF);
GO

DROP SECURITY POLICY Security.OrdersByRepPolicy;
DROP FUNCTION Security.fn_orders_for_user;
GO
```

Drop the security policy before dropping the predicate function that it uses.
To inspect configured policies and predicates, query `sys.security_policies`
and `sys.security_predicates`.

> [!NOTE]
> `SCHEMABINDING = ON` is the default for a security policy. With schema
> binding on, users querying the target table do not need extra permission
> checks on the predicate function or objects it uses. With schema binding off,
> they do. A user creating the policy still needs the required permissions on
> the function, target table, and referenced columns.

## 60-second exam recall

1. **RLS controls rows; object permissions control the table; column
   permissions control columns.**
2. **An inline table-valued predicate function decides whether each row is
   allowed.**
3. **A security policy binds the predicate to a target table.**
4. **FILTER hides or makes rows unavailable; BLOCK rejects violating writes.**
5. **dbo and db_owner are filtered too unless the predicate gives them an
   explicit route to all rows.**

## Key takeaways

- RLS is for “same table, different rows” requirements such as tenant,
  department, region, or sales-rep isolation.
- Implement it with an inline table-valued function and a security policy.
- Use a FILTER predicate for row visibility and a BLOCK predicate when a
  disallowed write must fail.
- Keep the RLS objects in a separate security schema and use schema binding
  deliberately.
- RLS complements permissions, encryption, and masking; it does not replace
  them.

Next: make it on your database, in
[Row-level security in practice](/learn/security-and-compliance/row-level-security-in-practice).
