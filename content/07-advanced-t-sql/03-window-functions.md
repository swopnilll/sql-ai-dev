---
title: "Window functions"
lede: A window function calculates over many rows and gives the answer back on each row. No row is lost. The exam asks which function fits a scenario, what ties do to a rank, and which rows the frame includes.
quiz:
  - q: "What is the difference between SUM(Total) with GROUP BY and SUM(Total) OVER (…)?"
    options:
      - "GROUP BY returns one row for each group. OVER keeps all the rows"
      - "OVER is faster"
      - "There is no difference"
    answer: 0
    why: "A window function does not collapse the rows. It adds a column."
  - q: "Four products cost 120, 120, 120 and 90. What does RANK() give the product at 90 (ORDER BY Price DESC)?"
    options:
      - "2"
      - "4"
      - "3"
    answer: 1
    why: "RANK leaves a gap after ties: 1, 1, 1, 4. DENSE_RANK gives 2."
  - q: "SUM(Total) OVER (PARTITION BY CustomerID ORDER BY OrderDate) gives:"
    options:
      - "The total of the customer on each row"
      - "A running total for each customer"
      - "The total of all customers"
    answer: 1
    why: "ORDER BY in OVER makes the frame go from the first row of the partition to the current row."
  - q: "LAST_VALUE(Name) OVER (ORDER BY Price DESC) returns the name of the current row. Why?"
    options:
      - "The default frame ends at the current row"
      - "LAST_VALUE needs PARTITION BY"
      - "The order must be ASC"
    answer: 0
    why: "Add ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING to read to the end of the partition."
  - q: "Which function reads a value from the row before the current row?"
    options:
      - "LEAD"
      - "LAG"
      - "FIRST_VALUE"
    answer: 1
    why: "LAG looks back, LEAD looks forward."
  - q: "You want the single most expensive product of each category. Where does the test rn = 1 go?"
    options:
      - "In the WHERE of the same SELECT"
      - "In HAVING"
      - "In an outer query, for example after a CTE"
    answer: 2
    why: "A window function is permitted only in SELECT and ORDER BY. Calculate it in a CTE, then filter."
---

# Window Functions

## 1. The problem: GROUP BY loses the rows

A customer of the ordering app asks the chat bot: *"Show my orders, and what
I spent in total."* The bot needs each order **and** the sum.

```check
{
  "tag": "Predict",
  "q": "SELECT CustomerID, SUM(Total) FROM dbo.Orders GROUP BY CustomerID. The table has 5 orders of 2 customers. How many rows come back?",
  "options": ["5", "2", "1"],
  "answer": 1,
  "hints": ["GROUP BY makes one row for each group.", null, "One row comes back when there is no GROUP BY."],
  "why": "Two groups, two rows. The single orders are gone. To keep them and also get the sum, you need a window function."
}
```

```sql
SELECT OrderID, CustomerID, Total,
       SUM(Total) OVER (PARTITION BY CustomerID) AS CustSum
FROM dbo.Orders;
```

![In the middle, five order rows. On the left, GROUP BY gives two rows. On the right, SUM with OVER keeps the five rows and adds a column with the sum of the customer.](win-1-group-by-or-over.svg)

## 2. The OVER clause

`OVER` is what makes a function a window function. It has three parts, all
optional:

```sql
function(…) OVER ( PARTITION BY …      -- which rows belong together
                   ORDER BY …          -- their order in the partition
                   ROWS | RANGE … )    -- the frame: which of them to read
```

| Part | Question it answers | If you leave it out |
|---|---|---|
| `PARTITION BY` | Which rows are one group? | All rows are one partition |
| `ORDER BY` | In which order? | No order: no rank, no running total |
| `ROWS` / `RANGE` | Which rows around the current row? | A default frame (part 4) |

```check
{
  "tag": "Exam style",
  "q": "SELECT OrderID, Total, AVG(Total) OVER () AS X FROM dbo.Orders. What is X?",
  "options": [
    "An error, OVER needs PARTITION BY",
    "The average of all orders, the same value on each row",
    "The Total of the row"
  ],
  "answer": 1,
  "hints": ["All three parts are optional.", null, "The function reads the full partition, not one row."],
  "why": "An empty OVER () means one partition with all the rows. It is the way to compare each row with the overall average."
}
```

## 3. Ranking functions

The bot is asked for the most expensive products. Three have the same price.

![One table of six products, three tied at 120. ROW_NUMBER gives 1 to 6. RANK gives 1, 1, 1, 4, 5, 6. DENSE_RANK gives 1, 1, 1, 2, 3, 4. NTILE 3 gives 1, 1, 2, 2, 3, 3.](win-2-ranking.svg)

| Function | Ties | Use it for |
|---|---|---|
| `ROW_NUMBER()` | Different numbers | **Exactly one row** for each position: top N, paging, remove duplicates |
| `RANK()` | Equal, then a **gap** | A report that shows ties, as in sport: 1, 1, 3 |
| `DENSE_RANK()` | Equal, **no gap** | Count the different levels: "the 2nd highest price" |
| `NTILE(n)` | Not looked at | Cut the rows into `n` groups: quartiles, share work |

```check
{
  "tag": "Exam style",
  "q": "Prices: 500, 500, 300, 300, 100. You want all products that have the second highest price. Which expression gives them the value 2?",
  "options": [
    "ROW_NUMBER() OVER (ORDER BY Price DESC)",
    "RANK() OVER (ORDER BY Price DESC)",
    "DENSE_RANK() OVER (ORDER BY Price DESC)"
  ],
  "answer": 2,
  "hints": ["ROW_NUMBER gives 1, 2, 3, 4, 5. Row 2 is a product at 500.", "RANK gives 1, 1, 3, 3, 5. No row has 2.", null],
  "why": "DENSE_RANK gives 1, 1, 2, 2, 3. Each different price is one level, with no gap."
}
```

### Top one for each category

`PARTITION BY` starts the numbers again at 1 for each category:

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

```check
{
  "tag": "Exam style",
  "q": "A developer removes the CTE and writes WHERE ROW_NUMBER() OVER (PARTITION BY CategoryID ORDER BY Price DESC) = 1 in the same SELECT. What happens?",
  "options": [
    "It works and is faster",
    "An error: windowed functions can only appear in the SELECT or ORDER BY clauses",
    "It returns all rows"
  ],
  "answer": 1,
  "hints": ["WHERE runs before SELECT. The numbers do not exist yet.", null, "The statement does not run."],
  "why": "A window function is calculated in the SELECT step, after WHERE, GROUP BY and HAVING. So you calculate it in a CTE or a derived table, and filter outside."
}
```

## 4. Aggregates and the frame

`SUM`, `AVG`, `COUNT`, `MIN` and `MAX` can all have `OVER`. What they return
depends on the **frame**: the rows that the function reads for the current
row.

![An animation with three columns of the same five rows. With no ORDER BY the frame is the full partition and the sum is always 150. With ORDER BY the frame is from the first row to the current row and the sum grows. With ROWS BETWEEN 2 PRECEDING AND CURRENT ROW the frame is three rows that move.](win-3-frame.svg)

| You write | The frame | You get |
|---|---|---|
| `OVER (PARTITION BY c)` | The full partition | One total, on each row |
| `OVER (PARTITION BY c ORDER BY d)` | First row → current row | A **running total** |
| `… ROWS BETWEEN 2 PRECEDING AND CURRENT ROW` | 3 rows | A **moving** sum or average |

The words for the ends of a frame:

| Word | Meaning |
|---|---|
| `UNBOUNDED PRECEDING` | The first row of the partition |
| `n PRECEDING` | `n` rows before the current row |
| `CURRENT ROW` | The current row |
| `n FOLLOWING` | `n` rows after the current row |
| `UNBOUNDED FOLLOWING` | The last row of the partition |

```check
{
  "tag": "Predict",
  "q": "Order totals in date order: 10, 20, 30, 40. What does AVG(Total) OVER (ORDER BY OrderDate ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) return on the FIRST row?",
  "options": ["NULL, there are no 2 rows before it", "10", "20"],
  "answer": 1,
  "hints": ["A frame that goes past the start of the partition is only shorter.", null, "20 is the value on the third row: (10 + 20 + 30) / 3."],
  "why": "The frame has only the rows that exist. On row 1 that is one row, so the average is the Total itself."
}
```

### ROWS or RANGE

With `ORDER BY` and no frame, the default is
`RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`.

| | Counts | Rows with the same `ORDER BY` value |
|---|---|---|
| `ROWS` | Physical rows | Each row is on its own |
| `RANGE` | Values | They are **one unit**: all are in the frame together |

```check
{
  "tag": "Exam style",
  "q": "Three orders: 10 on Jan 1, 20 on Jan 2, 30 on Jan 2. SUM(Total) OVER (ORDER BY OrderDate) with no frame. What are the three values?",
  "options": ["10, 30, 60", "10, 60, 60", "60, 60, 60"],
  "answer": 1,
  "hints": ["That is the result with ROWS. The default is RANGE.", null, "That is the result with no ORDER BY."],
  "why": "The default frame is RANGE. The two rows of Jan 2 have the same ORDER BY value, so each one includes the other. For 10, 30, 60 write ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW, or add a column to ORDER BY that makes each row different."
}
```

## 5. LAG and LEAD

The customer asks: *"How does each order compare with my order before it?"*

```sql
SELECT OrderDate, Total,
       LAG(Total)  OVER (ORDER BY OrderDate) AS PreviousTotal,
       LEAD(Total) OVER (ORDER BY OrderDate) AS NextTotal,
       Total - LAG(Total, 1, 0) OVER (ORDER BY OrderDate) AS Change
FROM dbo.Orders
WHERE CustomerID = 42;
```

![Four orders in date order. From the current row, LAG reads the row before it and LEAD reads the row after it. The first row has NULL for LAG and the last row has NULL for LEAD.](win-4-lag-lead.svg)

`LAG(column, offset, default)`: the **offset** is 1 if you leave it out, and
the **default** is `NULL`.

```check
{
  "tag": "Exam style",
  "q": "A report must show, for each month, the sales of the same month one year before. The table has one row for each month. Which expression?",
  "options": [
    "LAG(Sales, 12) OVER (ORDER BY SalesMonth)",
    "LEAD(Sales, 12) OVER (ORDER BY SalesMonth)",
    "FIRST_VALUE(Sales) OVER (ORDER BY SalesMonth)"
  ],
  "answer": 0,
  "hints": [null, "LEAD looks forward, to the next year.", "That is the first month of all, the same on each row."],
  "why": "The second argument is how many rows to go back. No self join is necessary."
}
```

## 6. FIRST_VALUE and LAST_VALUE

`FIRST_VALUE` returns a value from the first row of the frame, `LAST_VALUE`
from the last row of the frame. **Of the frame, not of the partition.**

![Four products ordered by price from high to low. The current row is Road. With only ORDER BY the frame ends at the current row, so LAST_VALUE returns Road. With an explicit frame to UNBOUNDED FOLLOWING it returns Socks.](win-5-last-value.svg)

```sql
SELECT Name, CategoryID, Price,
       FIRST_VALUE(Name) OVER (PARTITION BY CategoryID ORDER BY Price DESC)
           AS MostExpensive,
       LAST_VALUE(Name)  OVER (PARTITION BY CategoryID ORDER BY Price DESC
                               ROWS BETWEEN UNBOUNDED PRECEDING
                                        AND UNBOUNDED FOLLOWING)
           AS Cheapest
FROM dbo.Products;
```

```check
{
  "tag": "Exam style",
  "q": "A query uses LAST_VALUE(Name) OVER (PARTITION BY CategoryID ORDER BY Price DESC) to show the cheapest product of each category. Each row shows its own name. What do you change?",
  "options": [
    "Change ORDER BY to ASC",
    "Add ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING",
    "Remove PARTITION BY"
  ],
  "answer": 1,
  "hints": ["The frame still ends at the current row, so each row still returns itself.", null, "Then the categories are mixed, and the frame still ends at the current row."],
  "why": "The default frame stops at the current row. The explicit frame reads to the end of the partition."
}
```

## 7. PERCENT_RANK and CUME_DIST

The two give the position of a row as a number from 0 to 1.

| Price | `PERCENT_RANK()` | `CUME_DIST()` |
|---|---|---|
| 10 | **0** | 0.2 |
| 20 | 0.25 | 0.4 |
| 30 | 0.5 | 0.6 |
| 40 | 0.75 | 0.8 |
| 50 | 1 | 1 |

| Function | Meaning | Starts at |
|---|---|---|
| `PERCENT_RANK()` | The part of the other rows that are **lower** | **0** |
| `CUME_DIST()` | The part of all rows that are **lower or equal** | Above 0, never 0 |

```check
{
  "tag": "Exam style",
  "q": "The bot must label a product as 'premium' when at least 90% of all products cost the same or less. Which expression do you test for >= 0.9?",
  "options": [
    "CUME_DIST() OVER (ORDER BY Price)",
    "NTILE(90) OVER (ORDER BY Price)",
    "ROW_NUMBER() OVER (ORDER BY Price)"
  ],
  "answer": 0,
  "hints": [null, "NTILE(90) makes 90 groups. It is not a percentage.", "A row number is a position, not a part of the total."],
  "why": "CUME_DIST is the part of the rows with a value lower than or equal to the current row."
}
```

> [!WARNING]
> **Exam traps**
>
> - A window function **keeps the rows**. `GROUP BY` does not.
> - Ties: `ROW_NUMBER` 1, 2, 3 · `RANK` 1, 1, 3 · `DENSE_RANK` 1, 1, 2.
> - "Exactly one row for each group" → **`ROW_NUMBER`**.
> - No `ORDER BY` in `OVER` → the full partition. With `ORDER BY` → a
>   **running** value.
> - Default frame with `ORDER BY`: **`RANGE BETWEEN UNBOUNDED PRECEDING AND
>   CURRENT ROW`**. Ties in the `ORDER BY` get the same running total.
> - **`ROWS`** counts rows. **`RANGE`** takes equal values together.
> - **`LAST_VALUE`** needs `ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED
>   FOLLOWING`.
> - `LAG` = back, `LEAD` = forward. Offset 1, default `NULL`.
> - Not permitted in `WHERE`. Use a **CTE**, then filter.

Next: [the same facts on one page](04-window-functions-exam-summary.md).
