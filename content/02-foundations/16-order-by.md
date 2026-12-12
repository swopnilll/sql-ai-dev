---
title: "ORDER BY and TOP: the order is yours to ask for"
lede: A table has no order. A result has one only if you ask, and only as exact as you ask. A sort key with ties is half an order, and paging on half an order loses rows.
quiz:
  - q: "SELECT * FROM SalesLT.Product, with no ORDER BY. In which order do the rows come back?"
    options:
      - By ProductID, always
      - In the order they were inserted
      - No order is promised
    answer: 2
    why: It often looks sorted by the primary key, because that is the cheapest way to read a small table. It is an effect of the method, not a promise.
  - q: "ORDER BY ProductCategoryID, ProductModelID, ProductID DESC. Which columns are sorted descending?"
    options:
      - All three
      - Only ProductID
      - Only ProductCategoryID
    answer: 1
    why: DESC applies to the one column in front of it. The other two are ascending, which is the default.
  - q: When is an order deterministic?
    options:
      - When it has an ORDER BY clause
      - When the columns in the ORDER BY, together, are unique for each row
      - When it uses ASC
    answer: 1
    why: If two rows have the same values in all the sort columns, the engine can return them in any order. Add a unique column at the end to break the ties.
  - q: "ORDER BY Weight, ascending. Where are the rows with NULL in Weight?"
    options:
      - At the start
      - At the end
      - They are left out
    answer: 0
    why: For sorting, NULL is lower than any value. Ascending puts it first, descending puts it last. T-SQL has no NULLS FIRST or NULLS LAST.
  - q: "SELECT Weight AS WeightKg … ORDER BY WeightKg. Does the alias work?"
    options:
      - No, as in WHERE and GROUP BY
      - Yes. ORDER BY runs after SELECT
      - Only with TOP
    answer: 1
    why: ORDER BY is the last step, after the aliases are made. It is the only clause where an alias works.
  - q: "SELECT TOP (10) * FROM SalesLT.Product, with no ORDER BY. Which 10 rows?"
    options:
      - The 10 with the lowest ProductID
      - Any 10 rows
      - The 10 newest
    answer: 1
    why: TOP takes the first rows of the order. With no order, the first rows are whatever the engine reads first. TOP without ORDER BY is a random sample in practice.
---

# ORDER BY and TOP

Run `SELECT * FROM SalesLT.Product`. The rows come back sorted by
`ProductID`. So a table is sorted by its key?

No. A table is a **set** of rows. A set has no first and no last. What you see
is the order in which the engine happened to read them this time. On a small
table that is the order of the primary key. On a large table, with rows in
many places and many processors reading at one time, it can be any order.

> [!IMPORTANT]
> A result has an order **only if the statement has an `ORDER BY`**. Without
> one, nothing is promised. Not by the primary key, not by an index, and not
> by `GROUP BY` or `DISTINCT`.

## The basics

```sql
SELECT ProductID, Name, ListPrice
FROM SalesLT.Product
ORDER BY Name;                     -- A to Z

-- or, for Z to A:
-- ORDER BY Name DESC;
```

| Type | Ascending (the default) |
|---|---|
| Numbers | Smallest first |
| Text | A first, by the collation |
| Dates | Earliest first |

`ASC` is the default, so you do not write it. `DESC` reverses the order.

## More than one column: each has its own direction

```sql
ORDER BY ProductCategoryID, ProductModelID, ProductID DESC
```

![Three sort columns. Each column has its own direction. DESC applies only to the column in front of it.](order-1-each-column.svg)

The second column is used **only where the first has a tie**. The third only
where the first two have a tie.

`DESC` is for **one column**: the one in front of it. In the statement above,
only `ProductID` is descending. This is a common exam trap.

## Ties: an order that is not finished

```sql
ORDER BY ProductCategoryID
```

Many products are in category 5. The statement says that they come before
category 6. It says **nothing** about their order among themselves.

![Sorted by category only, the rows inside one category can come back in any order. With ProductID added, each row has one fixed place.](order-2-ties.svg)

Two words for this:

| Word | Meaning | Example |
|---|---|---|
| **Non-deterministic** | The same query can give a different order | `ORDER BY ProductCategoryID` |
| **Deterministic** | The same query always gives the same order | `ORDER BY ProductCategoryID, ProductID` |

The rule: an order is deterministic when the sort columns, **together, are
unique** for each row. The simple way to get there: put a unique column, such
as the primary key, at the end. It is the **tiebreaker**.

## Why ties matter: the paging bug

A product list shows 10 rows on each page. The order is by category. Press
play.

```flow
{
  "title": "Page 1, then page 2, with ORDER BY ProductCategoryID only",
  "actors": [
    { "id": "u", "label": "Customer", "icon": "user" },
    { "id": "a", "label": "App", "icon": "server" },
    { "id": "d", "label": "Database", "icon": "database" }
  ],
  "steps": [
    { "title": "The customer opens page 1.", "from": "u", "to": "a", "label": "page 1" },
    { "title": "The app asks for rows 1 to 10.", "text": "ORDER BY ProductCategoryID, skip 0, take 10.", "from": "a", "to": "d", "label": "rows 1–10" },
    { "title": "Category 5 has 32 products. All are ties.", "text": "The engine picks an order for them. This time, product 771 is in place 10.", "from": "d", "to": "a", "label": "… 771",
      "status": { "d": { "text": "771 is row 10", "tone": "info" } } },
    { "title": "The customer sees 771 at the end of page 1.", "from": "a", "to": "u", "label": "page 1",
      "status": { "u": { "text": "Saw 771", "tone": "ok" } } },
    { "title": "The customer clicks page 2.", "text": "A new query. The engine can pick a different order for the ties: other data is in memory, or a different plan is used.", "from": "a", "to": "d", "label": "rows 11–20" },
    { "title": "This time, 771 is in place 11, and 772 is in place 10.", "text": "Each query is correct by itself. The two do not agree.", "focus": "d",
      "status": { "d": { "text": "771 is row 11", "tone": "warn" } } },
    { "title": "Page 2 starts with 771 again.", "text": "And product 772 was on no page. The customer never sees it.", "from": "d", "to": "a", "label": "771 …",
      "status": { "u": { "text": "771 two times · 772 never", "tone": "bad" } } },
    { "title": "The fix: a tiebreaker.", "text": "ORDER BY ProductCategoryID, ProductID. Now each product has one fixed place, and the pages fit together.", "focus": "a",
      "status": { "d": { "text": "Order is fixed", "tone": "ok" }, "u": { "text": "Each product one time", "tone": "ok" } } }
  ]
}
```

No error, and on a small table it nearly never happens. It shows up in
production, on the large tables, and nobody can repeat it on a laptop.

## NULL sorts first

```sql
ORDER BY Weight           -- the 97 NULL rows, then the lightest … the heaviest
ORDER BY Weight DESC      -- the heaviest … the lightest, then the NULL rows
```

For sorting, NULL is **lower than every value**. Some databases let you write
`NULLS FIRST` or `NULLS LAST`. T-SQL does not. To put the NULLs at the end of
an ascending order, sort by "is it NULL" first:

```sql
ORDER BY CASE WHEN Weight IS NULL THEN 1 ELSE 0 END, Weight;
```

## The alias works here

```sql
SELECT Weight AS WeightKg
FROM SalesLT.Product
ORDER BY WeightKg;                 -- works
```

`ORDER BY` is the last clause that runs. The run order is now complete:

| Step | Clause | Does | Alias |
|---|---|---|---|
| 1 | `FROM` | Gets the table | |
| 2 | `WHERE` | Removes rows | No |
| 3 | `GROUP BY` | Makes the groups | No |
| 4 | `HAVING` | Removes groups | No |
| 5 | `SELECT` | Chooses and names the columns, then `DISTINCT` | **Made here** |
| 6 | `ORDER BY` | Sorts | **Yes** |
| 7 | `TOP` | Keeps the first rows | |

> [!WARNING]
> `ORDER BY 5, 1` sorts by the fifth and the first column of the `SELECT`
> list. It works, and you must not use it in code that stays. Somebody adds a
> column to the list, and the query sorts by a different column with no
> error.

## TOP: only the first rows

```sql
SELECT TOP (10) Name, ListPrice
FROM SalesLT.Product
ORDER BY ListPrice DESC;           -- the 10 most expensive
```

| Fact | Detail |
|---|---|
| Where it goes | After `SELECT`, and after `DISTINCT` if there is one: `SELECT DISTINCT TOP (10) …` |
| Parentheses | Optional with a number. **Needed** with a variable: `TOP (@n)`. Write them always |
| Other databases | `LIMIT 10`. Not in T-SQL |
| Without `ORDER BY` | **Any** 10 rows. `TOP` means "the first", and with no order there is no first |
| Ties at the edge | `TOP (10) WITH TIES` also returns the rows that tie with row 10 |

`TOP` with a non-deterministic order has the same problem as paging: if rows
10 and 11 have the same price, which one you get is not fixed.

For pages, T-SQL has a second form at the end of `ORDER BY`:

```sql
ORDER BY ProductCategoryID, ProductID
OFFSET 20 ROWS FETCH NEXT 10 ROWS ONLY;      -- page 3
```

## How the engine does it

A sort is one of the costly things a database does. The engine tries to avoid
it.

![Three ways to give sorted rows. Sort all the rows in memory. Read an index that already has the order. Or, for TOP, keep only the best N rows while reading.](order-3-three-ways.svg)

| Way | How | Cost |
|---|---|---|
| **Sort** | Read all rows into memory, sort, return | Memory for **all** the rows. No row comes out before the last is read. Too little memory: a spill to tempdb |
| **Index order** | An index on the sort column has the rows in order. Read it from one end. `DESC`: read it from the other end | No sort, no memory. The first row comes out at once |
| **Top N Sort** | For `TOP (10)`: keep only the 10 best rows seen so far | Memory for 10 rows, not for all |

Two things follow:

- **An index on the `ORDER BY` column removes the sort.** With `TOP (10)` and
  such an index, the engine reads 10 rows and stops.
- **`OFFSET 100000`** must read and throw away 100,000 rows to get to the
  page. Deep pages get slower and slower. The fix is to continue from the
  last row that was shown: `WHERE ProductID > @last ORDER BY ProductID`, with
  `TOP (10)`. That is a seek.

In the execution plan, look for the **Sort** operator. If it has a warning
sign, it spilled to tempdb.

## In an app with an ORM

Each list in an app has an order and a page size.

```ts
const page = await this.productRepo.find({
  order: { productCategoryId: 'ASC', productId: 'ASC' },   // the tiebreaker
  skip: 20,
  take: 10,
});
```

The database gets `ORDER BY … OFFSET 20 ROWS FETCH NEXT 10 ROWS ONLY`.

Three rules for real code:

- **Always send an order with `skip` and `take`.** SQL Server refuses
  `OFFSET` without `ORDER BY`, so the ORM adds one if you do not. Choose it
  yourself.
- **End the order with a unique column.** The user sorts by price or by
  date. You add the id after it.
- **Sort in the database, not with `Array.sort()`.** The database can use an
  index and return 10 rows. JavaScript needs all the rows first. And the
  two do not sort text the same way: the database uses the collation.

## Key takeaways

- With no `ORDER BY`, **no order is promised**.
- `ASC` is the default. **`DESC` applies to one column**: the one in front of
  it.
- A later sort column is used only for the ties of the columns before it.
- An order is **deterministic** only if the sort columns together are unique.
  Add a unique **tiebreaker** at the end.
- Paging and `TOP` on a non-deterministic order show rows two times and lose
  others.
- **NULL sorts first** in ascending order. T-SQL has no `NULLS LAST`.
- An **alias works** in `ORDER BY`, and only there.
- Do not sort by column number.
- **`TOP (n)`** keeps the first rows of the order. Without `ORDER BY` it is
  any rows. T-SQL has no `LIMIT`.
- An index on the sort column removes the sort. Deep `OFFSET` pages are slow.
