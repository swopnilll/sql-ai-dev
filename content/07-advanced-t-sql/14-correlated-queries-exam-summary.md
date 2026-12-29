---
title: "Correlated subqueries: the exam summary"
lede: "Correlated subqueries on one page: how to recognize one, the four places it is used, EXISTS and IN, which tool for which need, and the traps."
mins: 4
quiz:
  - q: "How many times does a correlated subquery run, logically?"
    options:
      - "One time"
      - "One time for each row of the outer query"
      - "One time for each row of the inner table"
    answer: 1
    why: "For each outer row, with the values of that row. The optimizer can do it differently, with a join."
  - q: "Inside EXISTS, what is the difference between SELECT 1 and SELECT *?"
    options:
      - "SELECT * is slower"
      - "There is no difference"
      - "SELECT 1 returns only one row"
    answer: 1
    why: "EXISTS tests only if a row is there. The SELECT list is not used."
  - q: "x NOT IN (1, 2, NULL) for x = 3 is:"
    options:
      - "TRUE"
      - "FALSE"
      - "UNKNOWN"
    answer: 2
    why: "3 <> NULL is UNKNOWN, and TRUE AND TRUE AND UNKNOWN is UNKNOWN. WHERE drops the row."
  - q: "A correlated subquery in the SELECT list finds no row. What is the value of the column?"
    options:
      - "NULL"
      - "0"
      - "The outer row is removed"
    answer: 0
    why: "NULL, and the outer row stays. Only COUNT returns 0 for no rows."
  - q: "Which rewrite keeps the ties, as (SELECT COUNT(*) … WHERE p2.Price > p.Price) < 3 does?"
    options:
      - "ROW_NUMBER() <= 3"
      - "RANK() <= 3"
      - "NTILE(3) = 1"
    answer: 1
    why: "Counting the strictly higher rows gives tied rows the same position. That is RANK."
---

# Correlated subqueries: the exam summary

The pictures and the questions are in
[the lesson before this one](13-correlated-queries.md).

## Recognize it

```sql
SELECT p.Name
FROM dbo.Products AS p
WHERE p.Price > ( SELECT AVG(p2.Price)
                  FROM dbo.Products AS p2
                  WHERE p2.CategoryID = p.CategoryID );   -- p = the outer query
```

| | Normal subquery | Correlated subquery |
|---|---|---|
| Column of the outer query in it | No | **Yes** |
| Runs alone | Yes | No |
| Runs (logically) | One time | For each outer row |
| Result | The same for all rows | Can change for each row |

## Where it is used

| Place | Example | Rule |
|---|---|---|
| `WHERE`, a comparison | `Price > (SELECT AVG(…) … same category)` | The subquery returns one value |
| `WHERE EXISTS` | `EXISTS (SELECT 1 … WHERE o.CustomerID = c.CustomerID)` | TRUE if at least one row |
| `WHERE NOT EXISTS` | Customers with no orders | TRUE if no row |
| `SELECT` list | `(SELECT COUNT(*) … ) AS OrderCount` | **One value**. 2 rows = error. 0 rows = `NULL` |
| `WHERE … IN` | `IN (SELECT TOP (3) … ORDER BY …)` | Top N for each group |

## EXISTS, IN, JOIN

| | `EXISTS` | `IN` | `JOIN` |
|---|---|---|---|
| Returns | TRUE / FALSE | TRUE / FALSE / UNKNOWN | Rows of the two tables |
| Stops at the first match | **Yes** | Not always | No |
| Duplicates of the outer row | No | No | **Yes**, one for each match |
| With `NOT` and a `NULL` | `NOT EXISTS` is **safe** | `NOT IN` returns **no rows** | |
| Columns of the other table | No | No | Yes |

## Which one for the scenario

| The question says | Use |
|---|---|
| "Above the average **of its own** category / customer" | Correlated subquery in `WHERE` |
| "Customers that have at least one …" | `EXISTS` |
| "Customers that have **no** …", "never ordered" | `NOT EXISTS` |
| "Categories where **all** products …" | `NOT EXISTS` with the opposite condition |
| "For each customer, the number of orders and the last date" | Correlated subqueries in `SELECT`, or a join with `GROUP BY` |
| "Top 3 for each category" | `ROW_NUMBER()` in a CTE. Old form: `IN (SELECT TOP (3) …)` |
| "The row before", "change from the last order" | `LAG()`. Old form: `TOP (1) … ORDER BY … DESC` |
| "Running total", "rank" | Window function |
| "Columns from the two tables" | Join |
| "The same result used two times", "named steps" | CTE |
| "The correlated subquery is slow" | Index on the correlation column, then the plan |

## Performance

| | |
|---|---|
| Index | On the **correlation column**, plus the column the subquery reads: `(CategoryID, Price)` |
| The optimizer | Often makes a join of it. Look at the plan, do not guess |
| Tools | The actual execution plan, `SET STATISTICS IO ON` |
| Rewrite | A join or a window function is often one pass |
| Test | With real data volumes |

## Traps

| # | The trap | The fact |
|---|---|---|
| 1 | "A subquery in `WHERE` is a correlated subquery" | Only if it uses a column of the outer query. |
| 2 | "A correlated subquery always runs a loop" | Logically, yes. The optimizer can make a join. |
| 3 | `NOT IN (subquery)` and a `NULL` in the result | No rows. Use `NOT EXISTS`. |
| 4 | `SELECT *` in `EXISTS` is slow | The list is not used. |
| 5 | A join to test "has at least one" | Duplicates. `EXISTS`, or `DISTINCT`. |
| 6 | A subquery in `SELECT` that returns two rows | An error. Aggregate or `TOP (1)`. |
| 7 | "No row found removes the outer row" | In `SELECT` it gives `NULL`. The row stays. |
| 8 | A correlated subquery for the row before | It works. `LAG()` is the better answer. |
| 9 | An index on the column in the `SELECT` of the subquery only | The **correlation column** must be the first key. |
| 10 | `COUNT(*) … > 0` for existence | It reads all matches. `EXISTS` stops at one. |
