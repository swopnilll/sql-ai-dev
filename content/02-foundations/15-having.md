---
title: "HAVING: remove groups, not rows"
lede: WHERE tests one row at a time, before the groups exist. HAVING tests one group at a time, after it is counted. They are the same idea at two different moments.
quiz:
  - q: "WHERE COUNT(*) >= 30 gives an error. Why?"
    options:
      - COUNT cannot be compared with a number
      - WHERE runs on one row at a time, before the groups are made. There is no count yet
      - The alias must be used
    answer: 1
    why: A count is a value of a full group. When WHERE runs, no group exists. The test must wait until after GROUP BY, and that is HAVING.
  - q: Where does the HAVING clause go?
    options:
      - Before GROUP BY
      - After GROUP BY
      - After ORDER BY
    answer: 1
    why: The written order is SELECT, FROM, WHERE, GROUP BY, HAVING, ORDER BY. HAVING works on the groups, so it comes after the clause that makes them.
  - q: "SELECT Color, COUNT(*) AS N … GROUP BY Color HAVING N >= 30. What happens?"
    options:
      - It works
      - An error. HAVING runs before SELECT, so the alias N does not exist yet
      - It returns all groups
    answer: 1
    why: Write the aggregate again. HAVING COUNT(*) >= 30.
  - q: You want only the red and black products, counted for each colour. Where does the colour test go?
    options:
      - In WHERE
      - In HAVING
      - It makes no difference at all
    answer: 0
    why: The two give the same result, but WHERE removes the rows before they are grouped, and it can use an index. A test with no aggregate belongs in WHERE.
  - q: "A query has WHERE Price > 30 and HAVING COUNT(*) >= 2. What does the COUNT count?"
    options:
      - All the rows of the group in the table
      - Only the rows that passed the WHERE
      - The rows that failed the WHERE
    answer: 1
    why: WHERE runs first. A row that it removed never reaches a group, so it is not counted.
  - q: Which query finds email addresses that are in the table more than one time?
    options:
      - "SELECT Email FROM Users WHERE COUNT(*) > 1"
      - "SELECT Email FROM Users GROUP BY Email HAVING COUNT(*) > 1"
      - "SELECT DISTINCT Email FROM Users"
    answer: 1
    why: One group for each address, and keep the groups with more than one row. This is the standard way to find duplicates.
---

# HAVING: Remove Groups, Not Rows

[The last lesson](14-group-by.md) counted the products of each colour. Now
you want only the colours with **at least 30 products**.

It looks like a job for `WHERE`.

## Two tries that fail

```sql
SELECT Color, COUNT(*) AS NumberOfRows
FROM SalesLT.Product
WHERE NumberOfRows >= 30           -- error: Invalid column name
GROUP BY Color;
```

You know this one: the alias does not exist when `WHERE` runs. So write the
count itself:

```sql
WHERE COUNT(*) >= 30               -- error
```

```text
Msg 147: An aggregate may not appear in the WHERE clause unless it is in a
subquery contained in a HAVING clause or a select list …
```

Think about the cards. `WHERE` looks at **one card**, before any pile exists.
*"Is this card in a pile of 30 or more?"* Nobody can say. The piles are not
made yet.

The test is about a **full pile**. It can only run after the piles are
counted.

## HAVING is the WHERE for groups

```sql
SELECT Color, COUNT(*) AS NumberOfRows
FROM SalesLT.Product
GROUP BY Color
HAVING COUNT(*) >= 30;
```

![Two filters at two moments. WHERE removes rows before the groups are made. HAVING removes groups after they are counted.](having-1-rows-or-groups.svg)

| | `WHERE` | `HAVING` |
|---|---|---|
| Tests | One **row** | One **group** |
| Runs | Before `GROUP BY` | After `GROUP BY` |
| Can use an aggregate | No. There are no groups yet | Yes. That is its job |
| Written | Before `GROUP BY` | After `GROUP BY` |

You cannot move the `WHERE` clause below `GROUP BY` to get the same effect.
T-SQL has two different words for the two moments.

## Watch it: a test on full boxes

The same eight products. Keep the colours with at least 2 products.

```groupby
{
  "title": "Animation 1: HAVING tests each box one time",
  "sql": ["SELECT Color, COUNT(*) AS N", "FROM Product", "GROUP BY Color", "HAVING COUNT(*) >= 2"],
  "columns": ["ID", "Color", "Category", "Price"],
  "rows": [[680, "Black", "Frames", 1400], [706, "Red", "Frames", 1400], [707, "Red", "Helmets", 35], [708, "Black", "Helmets", 35], [709, "White", "Socks", 10], [771, "Black", "Bikes", 3400], [994, null, "Bearings", 54], [710, "White", "Socks", 10]],
  "groupBy": ["Color"],
  "aggregates": [{ "fn": "COUNT", "column": "*", "as": "N" }],
  "having": { "as": "N", "op": ">=", "value": 2 }
}
```

Look at the last three steps:

1. **The boxes are complete.** Only now is each count final. After row 1,
   Black had a count of 1. Dropping it then would have been wrong.
2. **`HAVING` runs one time for each box**, not one time for each row. The
   NULL box has 1 product. It fails, and the full box goes.
3. **`SELECT` makes a row for each box that is left.**

## Watch it: WHERE and HAVING in one query

The two can be in the same query. They do not do the same job two times.

*For products that cost more than 30: which colours have at least 2 of
them?*

```groupby
{
  "title": "Animation 2: rows out first, then groups out",
  "sql": ["SELECT Color, COUNT(*) AS N, SUM(Price) AS Total", "FROM Product", "WHERE Price > 30", "GROUP BY Color", "HAVING COUNT(*) >= 2"],
  "columns": ["ID", "Color", "Category", "Price"],
  "rows": [[680, "Black", "Frames", 1400], [706, "Red", "Frames", 1400], [707, "Red", "Helmets", 35], [708, "Black", "Helmets", 35], [709, "White", "Socks", 10], [771, "Black", "Bikes", 3400], [994, null, "Bearings", 54], [710, "White", "Socks", 10]],
  "where": { "column": "Price", "op": ">", "value": 30 },
  "groupBy": ["Color"],
  "aggregates": [{ "fn": "COUNT", "column": "*", "as": "N" }, { "fn": "SUM", "column": "Price", "as": "Total" }],
  "having": { "as": "N", "op": ">=", "value": 2 }
}
```

In animation 1, White passed: it has 2 products. Here it is not in the
result, and `HAVING` never saw it. **`WHERE` removed the two socks first**, so
no White box was made.

> [!IMPORTANT]
> `HAVING` counts what `WHERE` left. A row that `WHERE` removed is in no
> group, so no aggregate sees it. If a number in a report is lower than you
> expect, look at the `WHERE` first.

## The alias, one more time

```sql
HAVING NumberOfRows >= 30          -- error: Invalid column name
HAVING COUNT(*) >= 30              -- correct
```

| Step | Clause | The alias |
|---|---|---|
| 1 | `FROM` | |
| 2 | `WHERE` | Does not exist |
| 3 | `GROUP BY` | Does not exist |
| 4 | `HAVING` | Does not exist |
| 5 | `SELECT` | **Made here** |
| 6 | `ORDER BY` | Works |

One rule for all of them: an alias works only in `ORDER BY`.

## A test with no aggregate: put it in WHERE

This is permitted:

```sql
GROUP BY Color
HAVING Color = 'Red';
```

It gives the correct result, and nearly nobody writes it. The better form:

```sql
WHERE Color = 'Red'
GROUP BY Color;
```

The result is the same. The work is not. With `HAVING`, the engine puts all
295 rows into boxes and then throws nine boxes away. With `WHERE`, it removes
257 rows first, can use an index to find the red ones, and makes one box.

| The test is about | Put it in |
|---|---|
| A column of one row: `Color`, `Price`, a date | `WHERE` |
| A value of a full group: `COUNT(*)`, `SUM(Price)`, `MAX(…)` | `HAVING` |

> [!NOTE]
> In the execution plan, `HAVING` is a **Filter** operator that sits after the
> aggregate. `WHERE` is part of the scan or the seek at the start. The plan
> shows the two moments as two different places.

## In an app with an ORM

`HAVING` is the least used of the six clauses, but a few real questions need
it:

- **Duplicates.** Which email addresses are in the table more than one time?
- **Good customers.** Customers with more than 5 orders this year.
- **Low stock.** Categories where the total stock is less than 10.
- **Alerts.** Endpoints with more than 100 errors in the last hour.

```sql
SELECT Email, COUNT(*) AS Times
FROM dbo.Users
GROUP BY Email
HAVING COUNT(*) > 1;
```

In NestJS with TypeORM:

```ts
const rows = await this.orderRepo
  .createQueryBuilder('o')
  .select('o.CustomerID', 'customerId')
  .addSelect('COUNT(*)', 'orders')
  .where('o.OrderDate >= :from', { from })        // rows: this year
  .groupBy('o.CustomerID')
  .having('COUNT(*) > :min', { min: 5 })          // groups: more than 5
  .getRawMany();
```

`.where()` and `.having()` are two methods for the same reason that T-SQL has
two words. Put the row tests in the first and the group tests in the second.
The values are parameters in the two of them.

## Key takeaways

- **`WHERE` removes rows. `HAVING` removes groups.**
- `WHERE` runs before `GROUP BY`. `HAVING` runs after it.
- An aggregate cannot be in `WHERE`: when it runs, no group exists.
- `HAVING` goes after `GROUP BY` in the statement.
- `HAVING` runs one time for each group, on its final values.
- A row that `WHERE` removed is not counted by `HAVING`.
- An alias does not work in `WHERE`, `GROUP BY` or `HAVING`. It works in
  `ORDER BY`.
- A test with no aggregate belongs in `WHERE`: fewer rows to group, and an
  index can help.
- The standard duplicate finder: `GROUP BY … HAVING COUNT(*) > 1`.
