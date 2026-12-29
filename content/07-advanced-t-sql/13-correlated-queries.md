---
title: "Correlated subqueries"
lede: "A normal subquery runs one time and gives one answer. A correlated subquery uses a column of the outer row, so its answer is different for each row. The exam asks you to recognize one, to choose between EXISTS, IN, a join and a window function, and to make it fast."
quiz:
  - q: "What makes a subquery correlated?"
    options:
      - "It is in the WHERE clause"
      - "It uses a column of the outer query"
      - "It returns more than one row"
    answer: 1
    why: "The reference to the outer row is the correlation. That is why its result can change for each row."
  - q: "Which query finds the customers that have no orders?"
    options:
      - "WHERE EXISTS (SELECT 1 FROM Orders AS o WHERE o.CustomerID = c.CustomerID)"
      - "WHERE NOT EXISTS (SELECT 1 FROM Orders AS o WHERE o.CustomerID = c.CustomerID)"
      - "WHERE (SELECT 1 FROM Orders) IS NULL"
    answer: 1
    why: "NOT EXISTS is TRUE when the subquery finds no row for this customer."
  - q: "A subquery in the SELECT list returns two rows for one outer row. What happens?"
    options:
      - "The first row is used"
      - "The outer row is shown two times"
      - "An error: the subquery returned more than 1 value"
    answer: 2
    why: "A subquery in SELECT must return one value. Use an aggregate or TOP (1)."
  - q: "For 'the total of the order before this one', which is usually the better tool?"
    options:
      - "A correlated subquery with TOP (1) and ORDER BY"
      - "LAG() with OVER"
      - "NOT EXISTS"
    answer: 1
    why: "A window function reads the row before with one pass. The subquery works, but it is more text and often more work."
  - q: "A correlated subquery has WHERE p2.CategoryID = p.CategoryID and reads p2.Price. Which index helps it most?"
    options:
      - "An index on (CategoryID, Price)"
      - "An index on (Price)"
      - "An index on (Name)"
    answer: 0
    why: "The correlation column first, to seek. Then the column that the subquery reads, so the index covers it."
---

# Correlated Subqueries

## 1. The problem: compared with what?

The chat bot of the ordering app is asked: *"Which products are expensive
for what they are?"*

```check
{
  "tag": "Predict",
  "q": "Shoes cost 120, 90 and 60. Bags cost 40 and 20. The query is WHERE Price > (SELECT AVG(Price) FROM dbo.Products). The average of all five is 66. Is the bag at 40 in the result?",
  "options": [
    "Yes, it is the most expensive bag",
    "No, 40 is below 66",
    "It gives an error"
  ],
  "answer": 1,
  "hints": ["The subquery knows nothing about bags. It returns one number for all rows.", null, "The query is correct."],
  "why": "The subquery runs one time and returns 66 for every row. To compare a bag with bags, the subquery must know which row it is working for."
}
```

## 2. A subquery that looks at the outer row

```sql
SELECT p.Name, p.Price
FROM dbo.Products AS p
WHERE p.Price > ( SELECT AVG(p2.Price)
                  FROM dbo.Products AS p2
                  WHERE p2.CategoryID = p.CategoryID );   -- the outer row
```

![An animation with five products. A subquery that is not correlated runs one time and returns 66. A correlated subquery runs for each outer row with the category of that row, and returns 90 for the shoes and 30 for the bags.](corr-1-once-or-each-row.svg)

| | Normal subquery | Correlated subquery |
|---|---|---|
| Uses a column of the outer query | No | **Yes** |
| Can run on its own | Yes | No. It has no meaning with no outer row |
| Runs (logically) | One time | One time **for each outer row** |

Think of it as a loop: for each row of the outer query, run the subquery
with the values of that row.

> [!NOTE]
> That is the **logical** meaning. The optimizer often changes a correlated
> subquery into a join and does not run a loop. You write for the correct
> result, and you read the execution plan to see what was done.

```check
{
  "tag": "Exam style",
  "q": "Which query is a correlated subquery?",
  "options": [
    "WHERE o.Total > (SELECT AVG(Total) FROM dbo.Orders)",
    "WHERE o.Total > (SELECT AVG(o2.Total) FROM dbo.Orders AS o2 WHERE o2.CustomerID = o.CustomerID)",
    "WHERE o.CustomerID IN (SELECT CustomerID FROM dbo.Customers WHERE City = N'Sydney')"
  ],
  "answer": 1,
  "hints": ["The subquery uses no column of the outer query. You can run it alone.", null, "This subquery can also run alone. It returns a fixed list."],
  "why": "o.CustomerID comes from the outer query. The subquery returns the average of THIS customer: orders that are above the customer's own average."
}
```

## 3. EXISTS and NOT EXISTS

*"Which customers have at least one order?"* You do not want the orders.
You want yes or no.

```sql
SELECT c.CustomerID, c.Name
FROM dbo.Customers AS c
WHERE EXISTS ( SELECT 1
               FROM dbo.Orders AS o
               WHERE o.CustomerID = c.CustomerID );
```

![Three customers and their orders. For Asha, EXISTS finds the first order, stops, and is TRUE. Ben has no orders, so EXISTS is FALSE and NOT EXISTS is TRUE.](corr-2-exists.svg)

| | |
|---|---|
| `EXISTS (subquery)` | TRUE if the subquery returns **at least one row** |
| `NOT EXISTS (subquery)` | TRUE if it returns **no row** |
| The `SELECT` list in it | Not used. `SELECT 1` and `SELECT *` are the same |
| Speed | The engine can **stop at the first match** |

`NOT EXISTS` also says "**all**": *all products of the category cost more
than 100* = *no product exists that costs 100 or less*.

```sql
SELECT cat.Name
FROM dbo.Categories AS cat
WHERE NOT EXISTS ( SELECT 1 FROM dbo.Products AS p
                   WHERE p.CategoryID = cat.CategoryID
                     AND p.Price <= 100 );
```

```check
{
  "tag": "Exam style",
  "q": "You need the products that were ordered at least one time with a quantity above 10. The order items table has 50 million rows. Which form is the best fit?",
  "options": [
    "WHERE EXISTS (SELECT 1 FROM dbo.OrderItems AS oi WHERE oi.ProductID = p.ProductID AND oi.Qty > 10)",
    "JOIN dbo.OrderItems AS oi ON oi.ProductID = p.ProductID WHERE oi.Qty > 10",
    "WHERE (SELECT COUNT(*) FROM dbo.OrderItems AS oi WHERE oi.ProductID = p.ProductID AND oi.Qty > 10) > 0"
  ],
  "answer": 0,
  "hints": [null, "The join returns the product one time for each matching order item. You then need DISTINCT.", "COUNT reads all the matching rows to count them. You only need to know that one exists."],
  "why": "EXISTS answers yes or no for each product, returns each product one time, and can stop at the first matching row."
}
```

### NOT IN and NULL

![Which products were never ordered? With NOT IN and one NULL in the list, the comparison with NULL is UNKNOWN and the query returns no rows. With NOT EXISTS, no matching row is found and the product is returned.](corr-3-not-in-null.svg)

`x NOT IN (1, 2, NULL)` is `x <> 1 AND x <> 2 AND x <> NULL`. The last part
is never TRUE, so no row passes. You saw the rule in
[NULL](/learn/foundations/null). For "not in the other table", write
**`NOT EXISTS`**.

```check
{
  "tag": "Exam style",
  "q": "SELECT … FROM dbo.Products WHERE ProductID NOT IN (SELECT ProductID FROM dbo.OrderItems) returns no rows, but you know that some products were never ordered. What is the most probable cause?",
  "options": [
    "OrderItems.ProductID has a NULL in at least one row",
    "NOT IN cannot be used with a subquery",
    "The subquery must be correlated"
  ],
  "answer": 0,
  "hints": [null, "It can. It is the NULL that breaks it.", "NOT IN works with a normal subquery."],
  "why": "One NULL in the list makes NOT IN UNKNOWN for every row. Use NOT EXISTS, or add WHERE ProductID IS NOT NULL in the subquery."
}
```

## 4. A value for each row, in SELECT

```sql
SELECT c.Name,
       ( SELECT COUNT(*) FROM dbo.Orders AS o
         WHERE o.CustomerID = c.CustomerID )       AS OrderCount,
       ( SELECT MAX(o.OrderDate) FROM dbo.Orders AS o
         WHERE o.CustomerID = c.CustomerID )       AS LastOrder
FROM dbo.Customers AS c;
```

| The subquery returns | The result |
|---|---|
| One value | That value |
| No row | `NULL` (`COUNT` gives 0, `MAX` gives `NULL`) |
| More than one row | An **error**: *Subquery returned more than 1 value* |

So a subquery in `SELECT` is nearly always an **aggregate** or a
`TOP (1) … ORDER BY`.

```check
{
  "tag": "Exam style",
  "q": "A report has the column (SELECT o.Total FROM dbo.Orders AS o WHERE o.CustomerID = c.CustomerID). It works in the test database and fails in production. Why?",
  "options": [
    "In production, a customer has more than one order",
    "A subquery is not permitted in the SELECT list",
    "The Orders table is too large"
  ],
  "answer": 0,
  "hints": [null, "It is permitted, if it returns one value.", "The size makes it slow. It does not make it fail."],
  "why": "With one order for each customer, the subquery returns one value. With two, it returns two rows and the statement fails. Use SUM, MAX or TOP (1) with ORDER BY."
}
```

## 5. Top N for each group, and the row before

Two old patterns with a correlated subquery. A window function does the two
of them better, but you must be able to **read** these forms.

```sql
-- the 3 most expensive products of each category
WHERE p.ProductID IN ( SELECT TOP (3) p2.ProductID
                       FROM dbo.Products AS p2
                       WHERE p2.CategoryID = p.CategoryID
                       ORDER BY p2.Price DESC );

-- the same idea, by counting: fewer than 3 products of my category cost more
WHERE ( SELECT COUNT(*) FROM dbo.Products AS p2
        WHERE p2.CategoryID = p.CategoryID
          AND p2.Price > p.Price ) < 3;

-- the total of the order before this one
( SELECT TOP (1) o2.Total FROM dbo.Orders AS o2
  WHERE o2.CustomerID = o.CustomerID AND o2.OrderDate < o.OrderDate
  ORDER BY o2.OrderDate DESC ) AS PreviousTotal
```

| Correlated form | The same with a window function |
|---|---|
| `IN (SELECT TOP (3) … ORDER BY …)` | `ROW_NUMBER() OVER (PARTITION BY … ORDER BY …) <= 3` |
| `(SELECT COUNT(*) … higher) < 3` | `RANK() … <= 3`: the two keep the ties |
| `TOP (1) … earlier date … ORDER BY date DESC` | `LAG(Total) OVER (PARTITION BY … ORDER BY …)` |

[Window functions](03-window-functions.md)

## 6. Which tool

| You need | Use |
|---|---|
| Compare each row with a value **calculated for that row**. Test if a related row exists. One related value with a complex rule | **Correlated subquery** |
| Columns from more than one table, a simple relationship | **Join** |
| Running totals, ranks, the row before or after | **Window function** |
| The same result used more than one time, or named steps | **CTE** |

```check
{
  "tag": "Exam style",
  "q": "Match the need with the tool: (1) a running total of the orders of each customer, (2) the customers that never placed an order.",
  "options": [
    "(1) window function, (2) NOT EXISTS",
    "(1) NOT EXISTS, (2) window function",
    "(1) correlated subquery in SELECT, (2) INNER JOIN"
  ],
  "answer": 0,
  "hints": [null, "NOT EXISTS answers yes or no. It cannot add up values.", "The subquery works for (1) but is the slow form. An INNER JOIN returns only customers WITH orders."],
  "why": "A running total is SUM … OVER (PARTITION BY … ORDER BY …). 'No related row' is NOT EXISTS."
}
```

## 7. Make it fast

The subquery can run for each outer row, so each run must be cheap.

| Do | Why |
|---|---|
| An **index on the correlation column** | Each run is a seek, not a scan of the full table |
| Add the column that the subquery reads: `(CategoryID, Price)` | The index covers the subquery |
| Try a join or a window function | Often one pass in place of many |
| Read the execution plan, `SET STATISTICS IO ON` | See if the optimizer made a join or a loop |
| Test with real data volumes | Fast on 100 rows says nothing about 10 million |

```check
{
  "tag": "Exam style",
  "q": "This filter is slow on 2 million products: WHERE p.Price > (SELECT AVG(p2.Price) FROM dbo.Products AS p2 WHERE p2.CategoryID = p.CategoryID). The plan shows a scan of dbo.Products for the inner side. What do you create first?",
  "options": [
    "CREATE INDEX IX ON dbo.Products (CategoryID, Price)",
    "CREATE INDEX IX ON dbo.Products (Price)",
    "CREATE INDEX IX ON dbo.Products (Name) INCLUDE (Price)"
  ],
  "answer": 0,
  "hints": [null, "The subquery looks for a category. An index sorted by price does not help it find one.", "The subquery does not use the name."],
  "why": "The correlation column is the key, so the engine can seek to the category. Price is in the index too, so the average is calculated from the index alone."
}
```

> [!WARNING]
> **Exam traps**
>
> - Correlated = it uses a **column of the outer query**. It cannot run
>   alone.
> - Logically it runs **for each outer row**. The optimizer can make a join
>   of it.
> - **`EXISTS`** = TRUE/FALSE, stops at the first row, `SELECT 1`.
> - "No related row" → **`NOT EXISTS`**. `NOT IN` with a `NULL` returns
>   **no rows**.
> - A join for an existence test gives **duplicates**. `EXISTS` does not.
> - A subquery in `SELECT` must return **one value**. Two rows = an error.
>   No row = `NULL`.
> - Row before, rank, running total → a **window function** is the better
>   tool.
> - Slow → an **index on the correlation column**.

Next: [the same facts on one page](14-correlated-queries-exam-summary.md).
