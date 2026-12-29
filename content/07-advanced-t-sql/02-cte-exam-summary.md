---
title: "CTEs: the exam summary"
lede: A common table expression on one page. The syntax, the two kinds, the recursion limit and the traps.
mins: 4
quiz:
  - q: A recursive CTE walks an organization chart that is 150 levels deep. No query hint is given. What happens?
    options:
      - It returns the first 100 levels and stops with no error
      - The statement fails with an error at level 101
      - It returns all 150 levels
    answer: 1
    why: The default limit is 100 recursion levels. Above it the statement fails. Add OPTION (MAXRECURSION 150) or more.
  - q: What does OPTION (MAXRECURSION 0) mean?
    options:
      - No recursion is permitted
      - The default of 100 is used
      - There is no limit
    answer: 2
    why: 0 removes the limit. A recursive member with no stop condition then runs without end.
  - q: Which operator joins the anchor member to the recursive member?
    options:
      - UNION ALL
      - UNION
      - JOIN
    answer: 0
    why: Anchor member, UNION ALL, recursive member. The recursive member is the one that names the CTE itself.
  - q: You define a CTE, run one SELECT from it, then run a second SELECT from it as a new statement. What happens?
    options:
      - The second SELECT works, the CTE lives for the session
      - The second SELECT fails, the CTE is gone
      - The second SELECT works but is slower
    answer: 1
    why: A CTE exists for the one statement that follows it. For more than one statement, use a temporary table.
  - q: How do you define two CTEs for one query?
    options:
      - Two WITH clauses, one after the other
      - One WITH clause, the CTEs separated by commas
      - Nest the second WITH inside the first CTE
    answer: 1
    why: WITH is written one time. A later CTE can use an earlier one, not the other way.
---

# CTEs: the exam summary

A **common table expression** (CTE) is a named result set that you define with
`WITH` and use in the **one statement** that follows. The pictures and the
questions are in [the lesson before this one](01-common-table-expressions.md).

```sql
WITH SalesSummary (ProductID, TotalQty) AS      -- column list is optional
(
    SELECT ProductID, SUM(OrderQty)
    FROM SalesLT.SalesOrderDetail
    GROUP BY ProductID
)
SELECT p.Name, s.TotalQty                       -- the one statement
FROM SalesSummary AS s
JOIN SalesLT.Product AS p ON p.ProductID = s.ProductID;
```

## The facts

| Fact | Detail |
|---|---|
| Lifetime | The **one statement** that follows. Nothing is stored, no cleanup. |
| Used by | `SELECT`, `INSERT`, `UPDATE`, `DELETE` (also `MERGE`). |
| Why not a subquery | Easier to read, can be used **more than one time** in the statement, can **refer to itself**. |
| More than one CTE | One `WITH`, the CTEs separated by **commas**. A later CTE can use an earlier one. |
| Two kinds | **Nonrecursive** (organize a query) and **recursive** (hierarchy, sequence). |

## Recursive CTE

```sql
WITH EmployeeHierarchy AS
(
    SELECT EmployeeID, ManagerID, 0 AS Level          -- anchor member: the start
    FROM HumanResources.Employee
    WHERE ManagerID IS NULL

    UNION ALL

    SELECT e.EmployeeID, e.ManagerID, eh.Level + 1    -- recursive member: uses the CTE
    FROM HumanResources.Employee AS e
    JOIN EmployeeHierarchy AS eh ON e.ManagerID = eh.EmployeeID
)
SELECT * FROM EmployeeHierarchy
OPTION (MAXRECURSION 200);
```

| Part | Rule |
|---|---|
| **Anchor member** | Runs one time. Does not name the CTE. |
| `UNION ALL` | Joins the two members. |
| **Recursive member** | Names the CTE. Runs again and again until it returns no rows. |
| Default limit | **100** levels. Above it the statement **fails** (error 530). |
| `OPTION (MAXRECURSION n)` | `n` from 0 to 32,767. **0 = no limit.** Written at the end of the outer statement, not inside the CTE. |
| No stop condition | An infinite loop. The limit is what stops it. |

**Uses to recognize in a question:** organization chart, bill of materials,
category tree, and a **sequence** of numbers or dates with no numbers table
(for example, one row for each day, then `LEFT JOIN` the orders to fill the
days with no sales).

## CTE with a data change

```sql
WITH OldProducts AS
(
    SELECT ProductID FROM SalesLT.Product
    WHERE SellEndDate < DATEADD(YEAR, -2, GETDATE())
)
UPDATE SalesLT.Product
SET DiscontinuedDate = GETDATE()
WHERE ProductID IN (SELECT ProductID FROM OldProducts);
```

Use it when the rows to change need a complex filter or a calculation first.

## Which one

| Need | Use |
|---|---|
| A named step for one statement | **CTE** |
| A hierarchy of unknown depth | **Recursive CTE** |
| The result in **more than one statement** | Temporary table (`#t`) |
| The definition kept in the database | View |

## Traps

| # | The trap | The fact |
|---|---|---|
| 1 | "The CTE is available for the session" | One statement only. |
| 2 | 150 levels, no hint | Fails at the default of 100. Add `MAXRECURSION`. |
| 3 | `MAXRECURSION 0` means no recursion | It means **no limit**. |
| 4 | `UNION` between the members | It must be `UNION ALL`. |
| 5 | A second `WITH` for the second CTE | One `WITH`, then commas. |
| 6 | The statement before `WITH` has no `;` | It must end with a semicolon. That is why you see `;WITH`. |
| 7 | `ORDER BY` inside the CTE | Not permitted without `TOP` or `OFFSET`. Sort in the outer query. |
| 8 | "A CTE stores its result, so it is faster" | It is not stored. Each use can run the query again. |
