---
title: "Common table expressions (CTE)"
lede: A CTE gives a name to a query, for the one statement that follows. It makes a long query readable, and it is the only query form that can call itself. The exam asks for the syntax, the lifetime, and the recursion limit.
quiz:
  - q: "How long does a CTE exist?"
    options:
      - "For the session"
      - "For the one statement that follows it"
      - "Until you drop it"
    answer: 1
    why: "Nothing is stored. The next statement cannot see it."
  - q: "Which part of a recursive CTE names the CTE itself?"
    options:
      - "The anchor member"
      - "The recursive member"
      - "The two of them"
    answer: 1
    why: "The anchor member is a normal query that runs one time. The recursive member reads the rows of the round before."
  - q: "When does a recursive CTE stop?"
    options:
      - "When the recursive member returns no rows"
      - "After the anchor member runs"
      - "After 10 rounds"
    answer: 0
    why: "An empty round ends it. If that never occurs, the limit of 100 rounds stops the statement with an error."
  - q: "A category tree is 300 levels deep. What do you add?"
    options:
      - "OPTION (MAXRECURSION 300) at the end of the statement"
      - "MAXRECURSION 300 inside the CTE"
      - "Nothing, there is no limit"
    answer: 0
    why: "The default limit is 100. The hint goes on the outer statement, in an OPTION clause."
  - q: "Three reports in one stored procedure need the same intermediate result. Which one fits?"
    options:
      - "A CTE"
      - "A temporary table"
      - "A recursive CTE"
    answer: 1
    why: "A CTE is gone after one statement. A temporary table lives for the session, so three statements can read it."
---

# Common Table Expressions (CTE)

## 1. The problem: a query inside a query

The ordering app has a chat bot. A customer asks: *"What are your best
sellers?"* The bot needs the revenue of each product, then the product names.

With a subquery in `FROM` (a **derived table**), you read the query from the
middle to the outside:

```sql
SELECT p.Name, s.Revenue
FROM ( SELECT ProductID, SUM(LineTotal) AS Revenue
       FROM dbo.OrderItems
       GROUP BY ProductID ) AS s
JOIN dbo.Products AS p ON p.ProductID = s.ProductID;
```

```check
{
  "tag": "Predict",
  "q": "The query must also compare each product with the average revenue of all products. The derived table s is needed a second time. What must you do with a derived table?",
  "options": [
    "Use the alias s again in a second FROM",
    "Write the full subquery a second time",
    "Nothing, the engine keeps it"
  ],
  "answer": 1,
  "hints": ["An alias of a derived table is known only in the FROM clause where it is written.", null, "A derived table is not kept anywhere."],
  "why": "A derived table has no name that the rest of the statement can use. A CTE has one, so you write the query one time and use it many times."
}
```

## 2. A CTE is a name for a query

```sql
WITH ProductSales AS                         -- the name
(
    SELECT ProductID, SUM(LineTotal) AS Revenue
    FROM dbo.OrderItems
    GROUP BY ProductID
)
SELECT p.Name, s.Revenue                     -- the statement that uses it
FROM ProductSales AS s
JOIN dbo.Products AS p ON p.ProductID = s.ProductID
WHERE s.Revenue > (SELECT AVG(Revenue) FROM ProductSales);   -- used again
```

`WITH`, a name, `AS`, a query in parentheses. Then **one** statement:
`SELECT`, `INSERT`, `UPDATE` or `DELETE`.

![Two statements. In statement 1, WITH defines the CTE ProductSales and the SELECT that follows uses it. A semicolon ends the statement and the CTE is gone. In statement 2, a new SELECT from ProductSales fails with Invalid object name.](cte-1-one-statement.svg)

```check
{
  "tag": "Exam style",
  "q": "A stored procedure defines the CTE ProductSales and selects from it. The next line is a second SELECT … FROM ProductSales. What is the result?",
  "options": [
    "The second SELECT uses the stored result of the first",
    "The second SELECT fails: Invalid object name 'ProductSales'",
    "The second SELECT runs the CTE query again"
  ],
  "answer": 1,
  "hints": ["A CTE stores nothing.", null, "The definition is gone, so there is nothing to run."],
  "why": "A CTE exists only for the statement that directly follows it. For two statements, define it two times or use a temporary table."
}
```

## 3. More than one CTE

The bot wants the **top two** products. That is three steps: sum, rank, keep.

```sql
WITH ProductSales AS
(
    SELECT ProductID, SUM(LineTotal) AS Revenue
    FROM dbo.OrderItems
    GROUP BY ProductID
),                                           -- a comma, not a second WITH
Ranked AS
(
    SELECT ProductID, Revenue,
           RANK() OVER (ORDER BY Revenue DESC) AS Rnk
    FROM ProductSales                        -- reads the first CTE
)
SELECT p.Name, r.Revenue
FROM Ranked AS r
JOIN dbo.Products AS p ON p.ProductID = r.ProductID
WHERE r.Rnk <= 2;
```

![Three steps in a line. The CTE ProductSales makes a sum for each product. A comma. The CTE Ranked reads ProductSales and adds a rank. The statement reads Ranked and keeps the top two.](cte-2-chain.svg)

```check
{
  "tag": "Exam style",
  "q": "Which TWO statements about several CTEs in one query are correct?",
  "options": [
    "Each CTE starts with its own WITH",
    "The CTEs are separated by commas",
    "A CTE can read a CTE that is defined before it",
    "A CTE can read a CTE that is defined after it"
  ],
  "answer": [1, 2],
  "hints": ["WITH is written one time, at the start.", null, null, "When a CTE is read, the later one does not exist yet."],
  "why": "One WITH, commas between the definitions, and each step can build on the steps before it."
}
```

## 4. A CTE that calls itself

A customer asks the bot for **shoes**. The products are in *Trail*, *Road*
and *Indoor*, and those are below *Running shoes* and *Gym shoes*, and those
are below *Shoes*. Each row of `dbo.Categories` has a `ParentCategoryID`.

```check
{
  "tag": "Predict",
  "q": "You want all categories below Shoes. Today the tree is 3 levels deep. Next month a manager adds a 4th level. How many self joins do you write?",
  "options": [
    "3 joins, and change the query each time the tree grows",
    "100 joins, to be safe",
    "No fixed number. The query must repeat one join until no more rows come"
  ],
  "answer": 2,
  "hints": ["Then the bot loses the new categories until a developer changes the query.", "A query with 100 joins is not the answer in T-SQL.", null],
  "why": "A join has a fixed depth. A recursive CTE repeats one join, round after round, until a round is empty."
}
```

```sql
WITH Tree AS
(
    SELECT CategoryID, Name, 0 AS Level          -- anchor member
    FROM dbo.Categories
    WHERE Name = N'Shoes'

    UNION ALL

    SELECT c.CategoryID, c.Name, t.Level + 1     -- recursive member
    FROM dbo.Categories AS c
    JOIN Tree AS t ON c.ParentCategoryID = t.CategoryID
)
SELECT p.Name
FROM dbo.Products AS p
JOIN Tree AS t ON t.CategoryID = p.CategoryID;
```

![An animation. The anchor member finds Shoes at level 0. Round 1 of the recursive member finds Running shoes and Gym shoes. Round 2 finds Trail, Road and Indoor. Round 3 finds no rows, so the recursion stops. The result is 6 rows. The default limit is 100 rounds.](cte-3-recursion.svg)

| Part | What it is | Runs |
|---|---|---|
| **Anchor member** | A normal query. The start rows. | One time |
| `UNION ALL` | Joins the two members | |
| **Recursive member** | Names the CTE. Reads the rows of the round before. | Until it returns no rows |

```check
{
  "tag": "Exam style",
  "q": "In the query above, which line makes it recursive?",
  "options": [
    "WHERE Name = N'Shoes'",
    "JOIN Tree AS t ON c.ParentCategoryID = t.CategoryID",
    "0 AS Level"
  ],
  "answer": 1,
  "hints": ["That selects the start row. It is in the anchor member.", null, "That is a constant column of the anchor member."],
  "why": "The recursive member is the one that reads the CTE by its own name. Here: the children of the rows that the round before found."
}
```

## 5. The limit

| | |
|---|---|
| Default | **100** rounds |
| More than the limit | The statement **fails** with error 530 |
| Change it | `OPTION (MAXRECURSION n)` at the **end of the outer statement** |
| `n` | 0 to 32,767. **0 = no limit** |
| Why a limit | Data with a loop (A is the parent of B, B is the parent of A) never gives an empty round |

```sql
SELECT * FROM Tree
OPTION (MAXRECURSION 500);
```

```check
{
  "tag": "Exam style",
  "q": "A recursive CTE over an employee table fails: 'The maximum recursion 100 has been exhausted before statement completion'. The organization has 12 levels. What is the most probable cause?",
  "options": [
    "The organization is too deep, set MAXRECURSION 0",
    "The data has a loop: an employee is, through other rows, their own manager",
    "UNION ALL must be UNION"
  ],
  "answer": 1,
  "hints": ["12 levels is far below 100. With 0, a loop in the data runs without end.", null, "A recursive CTE needs UNION ALL."],
  "why": "A tree of 12 levels ends after 12 rounds. 100 rounds means the rows go in a circle. Correct the data. Do not remove the limit."
}
```

## 6. A sequence with no table

The bot is asked: *"How many orders on each day of January?"* A day with no
orders has no row in `dbo.Orders`, so it is missing from a `GROUP BY`. A
recursive CTE makes one row for each day:

```sql
WITH Days AS
(
    SELECT CAST('20260101' AS date) AS D
    UNION ALL
    SELECT DATEADD(DAY, 1, D) FROM Days WHERE D < '20260131'   -- the stop
)
SELECT d.D, COUNT(o.OrderID) AS Orders
FROM Days AS d
LEFT JOIN dbo.Orders AS o ON CAST(o.OrderDate AS date) = d.D
GROUP BY d.D
OPTION (MAXRECURSION 31);
```

31 days is below 100, so the hint is not required here. A full year (365
rows) **does** need it.

## 7. A CTE before a data change

```sql
WITH OldProducts AS
(
    SELECT ProductID FROM dbo.Products
    WHERE SellEndDate < DATEADD(YEAR, -2, GETDATE())
)
UPDATE dbo.Products
SET DiscontinuedDate = GETDATE()
WHERE ProductID IN (SELECT ProductID FROM OldProducts);
```

The CTE finds the rows. The `UPDATE` (or `DELETE`, or `INSERT`) is the one
statement.

## 8. Which one

| You need | Use |
|---|---|
| A named step in one statement | **CTE** |
| A hierarchy with a depth you do not know | **Recursive CTE** |
| The same result in more than one statement | **Temporary table** `#t` |
| A definition that stays in the database | **View** |

```check
{
  "tag": "Exam style",
  "q": "The bot shows a product and all its parent categories as a breadcrumb: Shoes > Running shoes > Trail. The depth is different for each product. Which one do you use?",
  "options": [
    "A recursive CTE that starts at the category of the product and goes to the parent in each round",
    "A temporary table with one column for each level",
    "Three LEFT JOINs to dbo.Categories"
  ],
  "answer": 0,
  "hints": [null, "The number of levels is not fixed, so the number of columns is not known.", "That is correct for 3 levels only."],
  "why": "Recursion goes up as well as down. The anchor is the Trail row, and the recursive member joins on t.ParentCategoryID = c.CategoryID."
}
```

> [!WARNING]
> **Exam traps**
>
> - A CTE lives for **one statement**. It stores nothing.
> - Several CTEs: **one `WITH`**, then **commas**.
> - Recursive: **anchor member**, **`UNION ALL`**, **recursive member**.
>   `UNION` is an error.
> - Default limit **100**. Above it the statement **fails**. It does not
>   return a part of the rows.
> - **`MAXRECURSION 0` = no limit**, not "no recursion".
> - `OPTION (MAXRECURSION n)` goes on the **outer statement**, not in the
>   CTE.
> - The statement before `WITH` must end with **`;`**.
> - No `ORDER BY` inside a CTE (without `TOP` or `OFFSET`). Sort in the outer
>   statement.

Next: [the same facts on one page](02-cte-exam-summary.md).
