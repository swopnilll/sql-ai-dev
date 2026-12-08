---
title: "DISTINCT: each value one time, and how the engine finds the duplicates"
lede: 295 products, 10 colours. DISTINCT gives the 10. To do that, the engine must remember what it has already seen. It has three ways, and no temporary table.
quiz:
  - q: "SELECT DISTINCT ProductCategoryID, ProductModelID FROM SalesLT.Product. What is made distinct?"
    options:
      - The first column only
      - Each column by itself
      - The combination of the two columns
    answer: 2
    why: DISTINCT looks at the full row of the result. Two rows are duplicates only if all their columns are the same.
  - q: The Color column has many rows with NULL. How many NULL rows does SELECT DISTINCT Color return?
    options:
      - None
      - One
      - All of them, because NULL is not equal to NULL
    answer: 1
    why: For DISTINCT, all NULLs are one group. That is different from a comparison in WHERE, where NULL = NULL is not true.
  - q: Does the engine make a temporary table to remove duplicates?
    options:
      - Yes, always
      - No. It uses a hash table or a sort in memory, or an index that is already sorted
      - No. It compares each row with all the other rows
    answer: 1
    why: The work is done in memory. Only when the memory is too small does the engine write a part of it to tempdb, and that is called a spill.
  - q: The table has an index on Color. Why is DISTINCT cheap now?
    options:
      - The index has the values in order, so the engine compares each row only with the row before it
      - The index stores the distinct values in a list
      - DISTINCT does not use indexes
    answer: 0
    why: In sorted input, equal values are next to each other. The engine needs to remember one value, not all of them. No hash table and no sort.
  - q: A query with a JOIN returns each order three times. A developer adds DISTINCT and the rows look correct. What is the problem?
    options:
      - There is no problem
      - DISTINCT hides the wrong join. The engine still makes all the duplicate rows and then pays to remove them
      - DISTINCT does not work with JOIN
    answer: 1
    why: Duplicates that you did not expect are a sign of a wrong join condition. Fix the join. Do not cover it.
---

# DISTINCT: Each Value One Time

```sql
SELECT Color
FROM SalesLT.Product;              -- 295 rows

SELECT DISTINCT Color
FROM SalesLT.Product;              -- 10 rows
```

`DISTINCT` goes after `SELECT`, before the first column. It removes the
duplicate rows from the result.

## It looks at the full row

`DISTINCT` is not about one column. It is about the **combination** of all the
columns in the `SELECT`.

![On the left, DISTINCT on one column gives each colour one time. On the right, DISTINCT on two columns gives each combination one time.](distinct-1-combination.svg)

```sql
SELECT DISTINCT ProductCategoryID, ProductModelID
FROM SalesLT.Product;              -- 119 combinations
```

One more column usually means more rows, because there are more combinations.

> [!NOTE]
> `NULL` is one value for `DISTINCT`. The colour column has many products with
> no colour, and the result has one `NULL` row. That is why the count is 10:
> nine colours, and `NULL`.

## The business case

A shop page has a filter: *Colour*. The list in that filter is this query.

```sql
SELECT DISTINCT Color
FROM SalesLT.Product
WHERE Color IS NOT NULL
ORDER BY Color;
```

Other real uses, all the same shape:

- Which countries do we ship to? `SELECT DISTINCT Country FROM Orders`
- Which customers ordered this month? `SELECT DISTINCT CustomerID FROM Orders WHERE …`
- Which category and model pairs exist? The 119 rows above.

## How does the engine know what it has seen?

Think about the job. The engine reads row 200. The colour is `Red`. Was `Red`
in the 199 rows before?

To compare with all 199 is too slow: for a million rows, that is millions of
millions of comparisons. The engine does not do that. It also does not make a
temporary table. It has three better ways.

![The three ways the engine removes duplicates: a hash table, a sort, or an index that is already in order.](distinct-2-three-ways.svg)

## Way 1: a hash table

This is the one to understand first. Press play.

```flow
{
  "title": "Hash Match: six rows, three colours",
  "counter": { "label": "Rows in the result", "expected": 3 },
  "actors": [
    { "id": "t", "label": "Table", "icon": "database" },
    { "id": "h", "label": "Hash function", "icon": "server" },
    { "id": "b", "label": "Hash table (memory)", "icon": "log" },
    { "id": "r", "label": "Result", "icon": "user" }
  ],
  "steps": [
    { "title": "The hash table starts empty.", "text": "It is a set of numbered buckets in memory. A hash function turns a value into a bucket number. The same value always gives the same number.", "focus": ["h", "b"], "count": 0,
      "status": { "b": { "text": "Empty", "tone": "info" } } },
    { "title": "Row 1: Black.", "from": "t", "to": "h", "label": "Black" },
    { "title": "hash(Black) = bucket 4. Bucket 4 is empty.", "text": "So Black is new. The engine puts it in the bucket.", "from": "h", "to": "b", "label": "bucket 4",
      "status": { "b": { "text": "4: Black", "tone": "ok" } } },
    { "title": "Black goes to the result.", "from": "b", "to": "r", "label": "Black", "count": 1,
      "status": { "r": { "text": "Black", "tone": "ok" } } },
    { "title": "Row 2: Red.", "text": "hash(Red) = bucket 1. Empty. Red is new.", "from": "t", "to": "h", "label": "Red",
      "status": { "b": { "text": "1: Red · 4: Black", "tone": "ok" } } },
    { "title": "Red goes to the result.", "from": "b", "to": "r", "label": "Red", "count": 2,
      "status": { "r": { "text": "Black, Red", "tone": "ok" } } },
    { "title": "Row 3: Black again.", "from": "t", "to": "h", "label": "Black" },
    { "title": "hash(Black) = bucket 4. Black is there.", "text": "One look in one bucket. A duplicate. The row is dropped. No other bucket was read.", "from": "h", "to": "b", "label": "bucket 4",
      "status": { "b": { "text": "Black: seen before", "tone": "warn" } } },
    { "title": "Row 4: Silver.", "text": "hash(Silver) = bucket 6. Empty. Silver is new.", "from": "t", "to": "h", "label": "Silver",
      "status": { "b": { "text": "1: Red · 4: Black · 6: Silver", "tone": "ok" } } },
    { "title": "Silver goes to the result.", "from": "b", "to": "r", "label": "Silver", "count": 3,
      "status": { "r": { "text": "Black, Red, Silver", "tone": "ok" } } },
    { "title": "Rows 5 and 6: Red, Black.", "text": "Buckets 1 and 4 already have them. The two rows are dropped.", "from": "t", "to": "h", "label": "Red, Black", "lost": true,
      "status": { "b": { "text": "No change", "tone": "info" } } },
    { "title": "Done: six rows in, three rows out.", "text": "Each row was read one time. Each check was one look in one bucket.", "focus": "r",
      "status": { "r": { "text": "3 distinct colours", "tone": "ok" } } }
  ]
}
```

That is the idea of hashing: **do not search for the value. Calculate where
it must be, and look there.**

In the execution plan this is the operator **Hash Match (Aggregate)**.

> [!NOTE]
> Two different values can get the same bucket number. Then the engine
> compares the real values in that bucket. A bucket narrows the search. It
> does not replace the comparison.

## Way 2: a sort

Sort all the rows by colour. Now equal values are next to each other:

```text
Black, Black, Black, Red, Red, Silver
```

Read from the top, and keep a row only if it is different from the row before.
In the plan this is **Sort (Distinct Sort)**.

A sort costs more than a hash for many rows. The engine uses it when the rows
are few, or when you asked for `ORDER BY` on the same columns: then one sort
does the two jobs.

## Way 3: an index that is already sorted

A sort is costly. But if there is an index on `Color`, the values are **already
in order** on the disk. Press play.

```flow
{
  "title": "Stream Aggregate: the index gives the rows in order",
  "counter": { "label": "Rows in the result", "expected": 3 },
  "actors": [
    { "id": "i", "label": "Index on Color", "icon": "database" },
    { "id": "s", "label": "Engine: remembers 1 value", "icon": "server" },
    { "id": "r", "label": "Result", "icon": "user" }
  ],
  "steps": [
    { "title": "The engine remembers only the last value.", "text": "No hash table. No sort. One value in memory.", "focus": "s", "count": 0,
      "status": { "i": { "text": "Black, Black, Black, Red, Red, Silver", "tone": "info" }, "s": { "text": "Last: nothing", "tone": "info" } } },
    { "title": "Black. Different from the last value.", "from": "i", "to": "s", "label": "Black",
      "status": { "s": { "text": "Last: Black", "tone": "ok" } } },
    { "title": "New, so it goes to the result.", "from": "s", "to": "r", "label": "Black", "count": 1,
      "status": { "r": { "text": "Black", "tone": "ok" } } },
    { "title": "Black, Black. The same as the last value.", "text": "Dropped. One comparison for each row.", "from": "i", "to": "s", "label": "Black, Black", "lost": true },
    { "title": "Red. Different.", "text": "Because the input is sorted, Black can never come again. The engine can forget it.", "from": "i", "to": "s", "label": "Red",
      "status": { "s": { "text": "Last: Red", "tone": "ok" } } },
    { "title": "Red goes to the result.", "from": "s", "to": "r", "label": "Red", "count": 2,
      "status": { "r": { "text": "Black, Red", "tone": "ok" } } },
    { "title": "Red again: dropped. Then Silver: different.", "from": "i", "to": "s", "label": "Red, Silver",
      "status": { "s": { "text": "Last: Silver", "tone": "ok" } } },
    { "title": "Silver goes to the result.", "from": "s", "to": "r", "label": "Silver", "count": 3,
      "status": { "r": { "text": "Black, Red, Silver", "tone": "ok" } } }
  ]
}
```

In the plan this is **Stream Aggregate**. It is the cheapest of the three, and
it needs almost no memory.

```sql
CREATE INDEX IX_Product_Color ON SalesLT.Product (Color);
```

## Which way does the engine choose?

You do not choose. The **query optimizer** estimates the cost of each way and
takes the cheapest.

| | Hash Match | Distinct Sort | Stream Aggregate |
|---|---|---|---|
| Needs sorted input | No | No. It makes it | **Yes** |
| Memory | For all distinct values | For all rows | For one value |
| Good when | Many rows, few distinct values | Few rows, or `ORDER BY` is asked | An index has the order |
| Result comes out sorted | No | Yes | Yes |

To see what it chose, show the plan:

```sql
SET SHOWPLAN_TEXT ON;
GO
SELECT DISTINCT Color FROM SalesLT.Product;
GO
SET SHOWPLAN_TEXT OFF;
```

> [!WARNING]
> `DISTINCT` gives no promise about order. A hash table returns the values in
> no useful order. If you need them sorted, write `ORDER BY`.

## So where is the temporary table?

There is none. The hash table and the sort are in **memory**. Before the query
starts, the engine asks for an amount of memory from its estimate of the rows.
This is the **memory grant**.

If the estimate was too low, the memory runs out in the middle. Then the
engine writes a part of the work to **tempdb**, the scratch database of the
server, and reads it back later. This is a **spill**. The query still gives
the correct result, but slower. The plan shows a warning sign on the operator.

So tempdb is the emergency exit, not the method.

## In an app with an ORM

In NestJS with TypeORM, the colour filter is:

```ts
const colours = await this.productRepo
  .createQueryBuilder('p')
  .select('p.Color', 'colour')
  .distinct(true)
  .where('p.Color IS NOT NULL')
  .getRawMany<{ colour: string }>();
```

The database gets `SELECT DISTINCT … AS "colour" …`, and does the work
described on this page. The ORM writes the SQL. It does not do the work.

> [!IMPORTANT]
> Do the distinct **in the database**, not in JavaScript. `new Set(rows.map(…))`
> on the result of a plain `find()` moves all 295 rows over the network to
> throw away 285 of them. With a million rows, it moves a million. Some ORM
> functions named "distinct" do their work in the app in the same way. Read
> the SQL in the query log to be sure.

Two traps from real projects:

- **DISTINCT on each page load.** On a table with millions of rows, the
  colour list is costly and nearly never changes. Cache it, or keep a small
  `Colour` table and read that.
- **DISTINCT to hide a wrong join.** If a query with a join gives rows two
  times, the join is wrong. `DISTINCT` makes it look correct, and the engine
  pays for a hash table to remove rows that should not exist.

## Key takeaways

- `SELECT DISTINCT` removes duplicate **rows of the result**: the combination
  of all the selected columns.
- `NULL` is one value for `DISTINCT`.
- The engine does not compare each row with all the others, and it makes no
  temporary table.
- **Hash Match:** calculate the bucket of the value, and look in that bucket
  only.
- **Distinct Sort:** sort, then compare each row with the row before.
- **Stream Aggregate:** the same, but an index already has the order. The
  cheapest way.
- The optimizer chooses. The execution plan shows the choice.
- The work is in memory. **tempdb** is used only if the memory grant was too
  small: a spill.
- `DISTINCT` does not sort. Use `ORDER BY`.
- In an app, let the database do the distinct. Do not use it to hide a wrong
  join.
