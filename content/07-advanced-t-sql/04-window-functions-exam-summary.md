---
title: "Window functions: the exam summary"
lede: Window functions on one page. The OVER clause, each function in one line, the frame defaults and the traps.
mins: 5
quiz:
  - q: "Values 50, 50, 40. What do ROW_NUMBER, RANK and DENSE_RANK give the row at 40 (ORDER BY value DESC)?"
    options:
      - "3, 3, 2"
      - "3, 2, 2"
      - "3, 3, 3"
    answer: 0
    why: "ROW_NUMBER always counts on. RANK leaves a gap after the tie. DENSE_RANK does not."
  - q: "What is the default frame when OVER has ORDER BY and no frame?"
    options:
      - "ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW"
      - "RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW"
      - "ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING"
    answer: 1
    why: "RANGE, not ROWS. So rows with the same ORDER BY value get the same running total."
  - q: "LAG(Total) on the first row of a partition returns:"
    options:
      - "0"
      - "NULL"
      - "The Total of the row"
    answer: 1
    why: "The default is NULL. Give a third argument for a different value: LAG(Total, 1, 0)."
  - q: "10 rows, NTILE(4). How many rows are in the four groups?"
    options:
      - "3, 3, 2, 2"
      - "2, 2, 3, 3"
      - "4, 2, 2, 2"
    answer: 0
    why: "When the rows do not divide equally, the first groups get one row more."
  - q: "Which one can be 0?"
    options:
      - "CUME_DIST()"
      - "PERCENT_RANK()"
      - "The two of them"
    answer: 1
    why: "PERCENT_RANK is 0 on the first row. CUME_DIST includes the current row, so it is always above 0."
  - q: "Where can a window function be written?"
    options:
      - "In SELECT and ORDER BY only"
      - "In WHERE and HAVING"
      - "In all clauses"
    answer: 0
    why: "To filter on it, calculate it in a CTE or a derived table first."
---

# Window functions: the exam summary

A **window function** calculates over a set of rows and returns a value on
**each row**. `GROUP BY` returns one row for each group.

```sql
function(…) OVER ( PARTITION BY CustomerID     -- the groups
                   ORDER BY OrderDate          -- the order in a group
                   ROWS BETWEEN … AND … )      -- the frame
```

| Part | If you leave it out |
|---|---|
| `PARTITION BY` | All rows are one partition |
| `ORDER BY` | An aggregate reads the full partition |
| `ROWS` / `RANGE` | With `ORDER BY`: `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW` |

The pictures and the questions are in
[the lesson before this one](03-window-functions.md).

## The functions

| Function | Returns | Ties (values 50, 50, 40) |
|---|---|---|
| `ROW_NUMBER()` | 1, 2, 3 … always different | 1, 2, 3 |
| `RANK()` | Equal for ties, then a **gap** | 1, 1, 3 |
| `DENSE_RANK()` | Equal for ties, **no gap** | 1, 1, 2 |
| `NTILE(n)` | The number of the group, `n` groups | Not looked at |

| Function | Returns |
|---|---|
| `SUM` `AVG` `COUNT` `MIN` `MAX` + `OVER` | The aggregate of the frame |
| `LAG(col, offset, default)` | The value `offset` rows **before**. Offset 1, default `NULL` |
| `LEAD(col, offset, default)` | The value `offset` rows **after** |
| `FIRST_VALUE(col)` | The value of the first row of the **frame** |
| `LAST_VALUE(col)` | The value of the last row of the **frame** |
| `PERCENT_RANK()` | 0 to 1. The part of the other rows that are lower. First row = **0** |
| `CUME_DIST()` | Above 0 to 1. The part of the rows that are lower **or equal** |

## Which one for the scenario

| The question says | Use |
|---|---|
| "The top one / top N of each group", "remove duplicates", "page 3" | `ROW_NUMBER()` with `PARTITION BY`, in a CTE |
| "Ties get the same position, the next position is skipped" | `RANK()` |
| "The second highest salary", "no gaps" | `DENSE_RANK()` |
| "Quartiles", "four equal groups" | `NTILE(4)` |
| "Running total", "cumulative" | `SUM(…) OVER (… ORDER BY …)` |
| "Moving average of the last 3" | `AVG(…) OVER (ORDER BY … ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)` |
| "Compare with the row before / the month before" | `LAG` |
| "The next order", "days until the next" | `LEAD` |
| "Each row with the total of its group, the rows kept" | `SUM(…) OVER (PARTITION BY …)` |
| "Percentile", "what part of the rows is below" | `PERCENT_RANK` / `CUME_DIST` |

## The frame

| You write | The function reads |
|---|---|
| `OVER (PARTITION BY c)` | The full partition |
| `OVER (PARTITION BY c ORDER BY d)` | First row → current row (default, `RANGE`) |
| `ROWS BETWEEN 2 PRECEDING AND CURRENT ROW` | 3 rows |
| `ROWS BETWEEN 1 PRECEDING AND 1 FOLLOWING` | 3 rows, the current one in the middle |
| `ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING` | The full partition, also with `ORDER BY` |

**`ROWS`** counts physical rows. **`RANGE`** takes rows with the same
`ORDER BY` value together.

```sql
-- 10 (Jan 1), 20 (Jan 2), 30 (Jan 2)
SUM(Total) OVER (ORDER BY OrderDate)                    -- 10, 60, 60  (RANGE)
SUM(Total) OVER (ORDER BY OrderDate
                 ROWS BETWEEN UNBOUNDED PRECEDING
                          AND CURRENT ROW)              -- 10, 30, 60
```

## The pattern to know: top one of each group

```sql
WITH Numbered AS
(
    SELECT Name, CategoryID, Price,
           ROW_NUMBER() OVER (PARTITION BY CategoryID
                              ORDER BY Price DESC) AS rn
    FROM dbo.Products
)
SELECT Name, CategoryID, Price
FROM Numbered
WHERE rn = 1;
```

## Traps

| # | The trap | The fact |
|---|---|---|
| 1 | "`OVER` returns one row for each partition" | It keeps all rows. |
| 2 | `WHERE ROW_NUMBER() OVER (…) = 1` | Error. Only in `SELECT` and `ORDER BY`. Use a CTE. |
| 3 | `RANK()` for "the second highest" with ties | 1, 1, 3: no row has 2. Use `DENSE_RANK()`. |
| 4 | `ROW_NUMBER()` to show ties | It gives ties different numbers, in an arbitrary order. |
| 5 | `LAST_VALUE` with only `ORDER BY` | Returns the current row. Add the frame to `UNBOUNDED FOLLOWING`. |
| 6 | "The default frame is `ROWS`" | It is `RANGE`. Tied rows get the same running total. |
| 7 | A frame that goes past the start | It is shorter. It is not `NULL` and not an error. |
| 8 | `LAG` on the first row | `NULL`, not 0. Give the third argument. |
| 9 | `ROW_NUMBER()` or `RANK()` with no `ORDER BY` in `OVER` | Error. The ranking functions need it. |
| 10 | `NTILE(4)` with 10 rows | 3, 3, 2, 2. The first groups are larger. |
