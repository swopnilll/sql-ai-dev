---
title: "Aggregate functions: many rows in, one value out"
lede: COUNT, SUM, MIN, MAX and AVG turn a column of 295 values into one number. All of them leave the NULLs out, and that changes the answer more often than you think.
quiz:
  - q: The table has 295 rows. 97 of them have NULL in Weight. What does COUNT(Weight) return?
    options:
      - 295
      - 198
      - 97
    answer: 1
    why: COUNT of a column counts the values that are not NULL. 295 - 97 = 198. COUNT(*) counts rows, so it returns 295.
  - q: "Six rows have the weights 1000, NULL, 2000, 3000, NULL, 2000. What is AVG(Weight)?"
    options:
      - 1333
      - 2000
      - NULL
    answer: 1
    why: AVG leaves the NULLs out. It divides 8000 by 4, not by 6. The two products with no weight are not counted as zero.
  - q: There are 10 different values in Color if you count NULL. What does COUNT(DISTINCT Color) return?
    options:
      - 10
      - 9
      - 295
    answer: 1
    why: An aggregate function ignores NULL, so NULL is not counted as a colour. SELECT DISTINCT Color shows 10 rows, because it has a row for NULL.
  - q: "SELECT COUNT(*) FROM SalesLT.Product WHERE Color = 'Pink'. No product is pink. What comes back?"
    options:
      - No rows
      - One row with 0
      - One row with NULL
    answer: 1
    why: An aggregate with no GROUP BY always returns one row. COUNT of nothing is 0. SUM, MIN, MAX and AVG of nothing are NULL.
  - q: Which function works on a text column?
    options:
      - SUM
      - AVG
      - MIN
    answer: 2
    why: MIN and MAX need only an order, and text has one, the alphabet of its collation. SUM and AVG need numbers.
---

# Aggregate Functions: Many Rows In, One Value Out

Until now, each row of the table gave at most one row of the result. An
**aggregate function** is different. It takes **many rows** and returns **one
value**.

```sql
SELECT COUNT(*) AS NumberOfRows
FROM SalesLT.Product;              -- 1 row: 295
```

295 rows went in. One row came out.

## The five functions

![Six rows of a Weight column, two of them NULL, go into five aggregate functions. Each one returns one value, and each one leaves the NULLs out.](agg-1-many-rows-one-value.svg)

| Function | Returns | Works on |
|---|---|---|
| `COUNT(*)` | The number of **rows** | Anything |
| `COUNT(Column)` | The number of values that are **not NULL** | Anything |
| `SUM(Column)` | The total | Numbers |
| `AVG(Column)` | The average | Numbers |
| `MIN(Column)` `MAX(Column)` | The smallest and the largest | Numbers, dates, text |

`MIN` and `MAX` need only an order. A date has one (the earliest, the latest),
and text has one (the first and the last in the alphabet). `SUM` of a text
column is an error.

> [!NOTE]
> The result of an aggregate has **no column name**. Give it an alias:
> `COUNT(*) AS NumberOfRows`. Without one, an app gets a column with an empty
> name.

## COUNT(*) and COUNT(Column) are different

```sql
SELECT COUNT(*)      AS AllRows,        -- 295
       COUNT(Weight) AS WithWeight      -- 198
FROM SalesLT.Product;
```

| You write | It counts | Result |
|---|---|---|
| `COUNT(*)` | Rows | 295 |
| `COUNT(ProductID)` | Values that are not NULL. `ProductID` is never NULL | 295 |
| `COUNT(Weight)` | Values that are not NULL | 198 |
| `COUNT(*) … WHERE Weight IS NULL` | Rows with no weight | 97 |

198 + 97 = 295. The 97 products with no weight are the difference.

## All aggregates leave NULL out

This is [the NULL lesson](11-null.md) again. A NULL is not known, so it cannot
be added, compared or counted as a value. The functions **skip** it.

Usually that is what you want. In two places it surprises you.

**1. `AVG` divides by the values, not by the rows.**

For the six rows in the picture: `SUM` is 8000, and four rows have a weight.
`AVG` is 8000 ÷ 4 = **2000**, not 8000 ÷ 6 = 1333.

Which one is correct depends on the question. *The average weight of the
products that we weighed*: 2000. If a missing weight means zero, you must say
so yourself. The engine does not guess.

**2. `COUNT(DISTINCT Color)` is 9, not 10.**

```sql
SELECT DISTINCT Color FROM SalesLT.Product;           -- 10 rows, one is NULL
SELECT COUNT(DISTINCT Color) FROM SalesLT.Product;    -- 9
```

`DISTINCT` shows a row for NULL. `COUNT` then leaves it out.

## No rows: 0 or NULL

```sql
SELECT COUNT(*) AS N, SUM(ListPrice) AS Total
FROM SalesLT.Product
WHERE Color = 'Pink';
```

```text
N   Total
--  -----
0   NULL
```

An aggregate with no `GROUP BY` **always returns one row**, also when no row
passed the `WHERE`. `COUNT` of nothing is `0`. `SUM`, `AVG`, `MIN` and `MAX`
of nothing are `NULL`: there is no total of nothing.

## How the engine does it

The engine does not collect the 295 values and then calculate. It keeps one
small **running value** for each function, and updates it as each row goes
by. Press play.

```flow
{
  "title": "COUNT(*), COUNT(Weight) and SUM(Weight) in one pass",
  "counter": { "label": "Rows read", "expected": 4 },
  "actors": [
    { "id": "t", "label": "Rows", "icon": "database" },
    { "id": "a", "label": "Running values", "icon": "server" },
    { "id": "r", "label": "Result", "icon": "user" }
  ],
  "steps": [
    { "title": "Three running values start empty.", "text": "They are three small numbers in memory. That is all the engine keeps.", "focus": "a", "count": 0,
      "status": { "a": { "text": "rows 0 · weights 0 · sum –", "tone": "info" } } },
    { "title": "Row 1: Weight 1000.", "from": "t", "to": "a", "label": "1000", "count": 1,
      "status": { "a": { "text": "rows 1 · weights 1 · sum 1000", "tone": "ok" } } },
    { "title": "Row 2: Weight is NULL.", "text": "COUNT(*) counts the row. The two functions on the column skip it.", "from": "t", "to": "a", "label": "NULL", "count": 2,
      "status": { "a": { "text": "rows 2 · weights 1 · sum 1000", "tone": "warn" } } },
    { "title": "Row 3: Weight 2000.", "from": "t", "to": "a", "label": "2000", "count": 3,
      "status": { "a": { "text": "rows 3 · weights 2 · sum 3000", "tone": "ok" } } },
    { "title": "Row 4: Weight 3000.", "text": "The row is used and then forgotten. The engine never holds the rows.", "from": "t", "to": "a", "label": "3000", "count": 4,
      "status": { "a": { "text": "rows 4 · weights 3 · sum 6000", "tone": "ok" } } },
    { "title": "No more rows. The running values are the result.", "text": "One row out. AVG is not kept separately: it is the sum divided by the count of weights, 6000 ÷ 3.", "from": "a", "to": "r", "label": "4 · 3 · 6000",
      "status": { "r": { "text": "1 row", "tone": "ok" } } }
  ]
}
```

In the execution plan this is a **Stream Aggregate**. It needs almost no
memory: 295 rows or 295 million rows, it keeps the same three numbers.

The rows must still be read. Two shortcuts make that cheap:

| You ask | With an index, the engine |
|---|---|
| `COUNT(*)` | Reads the **smallest index** of the table, not the full rows. It only needs to know that a row exists. |
| `MIN(ProductID)`, `MAX(ProductID)` | Reads **one row**: the first or the last of the index. The index is sorted, so the answer is at the end. |

## In an app with an ORM

The business cases: *"1–20 of 295 products"*, the number on a dashboard tile,
the total of a basket.

```ts
const total = await this.productRepo.count();
const { sum } = await this.productRepo
  .createQueryBuilder('p')
  .select('SUM(p.ListPrice)', 'sum')
  .getRawOne();
```

> [!IMPORTANT]
> Let the database count. `(await repo.find()).length` moves all rows to the
> app to get one number, and `rows.reduce(…)` does the same for a sum. The
> database returns the number in one small row, and can use an index to get
> it.

Two things to check in your code:

- **A sum of nothing is `null`**, not `0`. A basket with no items gives
  `SUM(…) = NULL`. If the page shows "Total: null", this is why. Handle it in
  the app, or in the query with a function that replaces NULL.
- **An average over a column with NULLs** is an average over the rows that
  have a value. Make sure the person who reads the report knows that.

## Key takeaways

- An **aggregate function** takes many rows and returns one value.
- **`COUNT(*)`** counts rows. **`COUNT(Column)`** counts values that are not
  NULL.
- `SUM`, `AVG`, `MIN`, `MAX` and `COUNT(Column)` all **leave NULL out**.
- `AVG` divides by the number of values, not the number of rows.
- `COUNT(DISTINCT Column)` does not count NULL as a value.
- With no rows, `COUNT` returns `0`. The other functions return `NULL`.
- `MIN` and `MAX` work on numbers, dates and text. `SUM` and `AVG` need
  numbers.
- Always give the result an **alias**.
- The engine keeps one running value for each function and reads the rows one
  time.

Next: [one value for each group, with GROUP BY](14-group-by.md).
