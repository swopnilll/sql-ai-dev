---
title: "GROUP BY: one row for each group"
lede: An aggregate gives one number for the full table. GROUP BY cuts the table into groups first, and gives one number for each. One rule comes with it, and the rule has a simple reason.
quiz:
  - q: "SELECT Color, COUNT(*) FROM SalesLT.Product. There is no GROUP BY. What happens?"
    options:
      - It returns the count for each colour
      - An error. Color is not in an aggregate function and not in a GROUP BY clause
      - It returns one row with the first colour
    answer: 1
    why: COUNT gives one row for the full table. Color has 295 values. The engine cannot put the two in one result without a rule for the groups.
  - q: "A query has SELECT Color, ProductCategoryID, COUNT(*). What must be in the GROUP BY clause?"
    options:
      - Color
      - Color and ProductCategoryID
      - All three
    answer: 1
    why: Each column that is not in an aggregate function must be in GROUP BY. The aggregate itself is never there.
  - q: "SELECT Color FROM SalesLT.Product GROUP BY Color. No aggregate. What is the result?"
    options:
      - An error
      - The same 10 rows as SELECT DISTINCT Color
      - All 295 rows
    answer: 1
    why: GROUP BY makes one row for each group. Without an aggregate, that is the list of distinct values.
  - q: "SELECT Color AS ProductColor, COUNT(*) … GROUP BY ProductColor. Why does this fail?"
    options:
      - GROUP BY runs before SELECT, so the alias does not exist yet
      - An alias cannot be used with COUNT
      - ProductColor is a reserved word
    answer: 0
    why: The order is FROM, WHERE, GROUP BY, HAVING, SELECT, ORDER BY. Use the real column name in GROUP BY.
  - q: 50 products have NULL as colour. How does GROUP BY Color show them?
    options:
      - They are left out
      - As 50 groups of one row
      - As one group with a count of 50
    answer: 2
    why: For grouping, all NULLs go together. It is the same behaviour as DISTINCT, and the opposite of a comparison with =.
  - q: Does GROUP BY return the groups in a sorted order?
    options:
      - Yes, always
      - No. Add ORDER BY if you need an order
      - Only for text columns
    answer: 1
    why: A hash table returns the groups in no useful order. If the result looks sorted, that is the method the engine used this time, not a promise.
---

# GROUP BY: One Row for Each Group

`GROUP BY` is the clause that most people find hard. The reason is that you
cannot see it work: rows go in, different rows come out, and the middle is
hidden.

This lesson shows the middle. There are four animations. Use the **›** button
to go one row at a time.

## The job, with a pack of cards

Somebody gives you a pack of cards and asks: *how many of each suit?*

You do not look at all the cards and think. You do this:

1. Take the top card.
2. Is there a pile for its suit? If not, start one. Put the card on the pile.
3. Do that for each card.
4. Count each pile.

That is `GROUP BY`, all of it. The suit is the **group column**. A pile is a
**group**. The count is the **aggregate**. The engine does the same four
steps, and it counts while it deals, so step 4 is free.

## Watch it: how many of each colour?

Eight products. The question: how many of each colour?

```groupby
{
  "title": "Animation 1: one pile for each colour",
  "sql": ["SELECT Color, COUNT(*) AS N", "FROM Product", "GROUP BY Color"],
  "columns": ["ID", "Color", "Category", "Price"],
  "rows": [[680, "Black", "Frames", 1400], [706, "Red", "Frames", 1400], [707, "Red", "Helmets", 35], [708, "Black", "Helmets", 35], [709, "White", "Socks", 10], [771, "Black", "Bikes", 3400], [994, null, "Bearings", 54], [710, "White", "Socks", 10]],
  "groupBy": ["Color"],
  "aggregates": [{ "fn": "COUNT", "column": "*", "as": "N" }]
}
```

Look at three moments again:

- **Row 2 (Red).** No box for Red. A box is made. This is the only moment a
  group is created: when the engine meets a value for the first time.
- **Row 4 (Black).** The box exists. The row goes in, and the counter goes
  from 1 to 2. No new row of the result.
- **The row with NULL.** It gets its own box. For grouping, NULL is a value
  like the others.

At the end: 8 rows went in, 4 boxes exist, **4 rows come out**. The number of
rows in the result is the number of boxes. It is never the number of rows in
the table.

![The rows of the table are sorted into one box for each colour. Each box becomes one row of the result, with the colour and the count.](group-1-one-row-for-each-group.svg)

The real table works the same way: 295 rows, 10 boxes, 10 rows.

## Watch it: WHERE runs before the groups

Now two aggregates, and a `WHERE`. The question: for products that cost more
than 30, how many of each colour, and what is their total price?

```groupby
{
  "title": "Animation 2: WHERE first, then two running values",
  "sql": ["SELECT Color, COUNT(*) AS N, SUM(Price) AS Total", "FROM Product", "WHERE Price > 30", "GROUP BY Color"],
  "columns": ["ID", "Color", "Category", "Price"],
  "rows": [[680, "Black", "Frames", 1400], [706, "Red", "Frames", 1400], [707, "Red", "Helmets", 35], [708, "Black", "Helmets", 35], [709, "White", "Socks", 10], [771, "Black", "Bikes", 3400], [994, null, "Bearings", 54], [710, "White", "Socks", 10]],
  "where": { "column": "Price", "op": ">", "value": 30 },
  "groupBy": ["Color"],
  "aggregates": [{ "fn": "COUNT", "column": "*", "as": "N" }, { "fn": "SUM", "column": "Price", "as": "Total" }]
}
```

Two things to see:

- **The white socks are removed in step 2**, before any box exists. So there
  is **no White box**, and no White row in the result. `WHERE` does not give
  you "White, 0". It gives you nothing for White.
- **Each box has two running values.** One row updates the two of them. The
  engine still reads each row one time.

> [!IMPORTANT]
> `WHERE` removes **rows**, before the groups are made. To remove **groups**,
> after they are counted ("only colours with more than 2 products"), you need
> `HAVING`. That is the next lesson.

## The rule, and its reason

Try to add the name of the product:

```sql
SELECT Color, Name, COUNT(*) AS N
FROM SalesLT.Product
GROUP BY Color;
```

```text
Msg 8120: Column 'SalesLT.Product.Name' is invalid in the select list because
it is not contained in either an aggregate function or the GROUP BY clause.
```

Go back to animation 1 and look at the Black box at the end. It has three
products in it: 680, 708 and 771. The result has **one row** for that box.
Which of the three names goes into it?

![The group Black has 89 products with 89 different names. The result has one row for the group. The colour fits. A count fits. The name does not: there are 89 of them.](group-2-the-rule.svg)

| You ask for | One value for the box? | Permitted |
|---|---|---|
| `Color` | Yes. All rows in the box have the same colour: that is why they are in it | Yes |
| `COUNT(*)`, `MAX(Price)` | Yes. The function makes one value from all the rows | Yes |
| `Name` | **No.** Each row in the box has a different name | **Error 8120** |

The engine does not choose one for you. It refuses. So the rule is:

> Each column in the `SELECT` clause must be **in the `GROUP BY` clause** or
> **inside an aggregate function**.

When you get error 8120, ask one question about the column: *do I want a box
for each value of it, or one value from each box?* A box for each: add it to
`GROUP BY`. One value: put it in `MIN`, `MAX` or another aggregate.

## Watch it: two columns make more boxes

Add `Category` to the `GROUP BY`. A box is now for one **combination**.

```groupby
{
  "title": "Animation 3: a box for each combination",
  "sql": ["SELECT Color, Category, COUNT(*) AS N", "FROM Product", "GROUP BY Color, Category"],
  "columns": ["ID", "Color", "Category", "Price"],
  "rows": [[680, "Black", "Frames", 1400], [706, "Red", "Frames", 1400], [707, "Red", "Helmets", 35], [708, "Black", "Helmets", 35], [709, "White", "Socks", 10], [771, "Black", "Bikes", 3400], [994, null, "Bearings", 54], [710, "White", "Socks", 10]],
  "groupBy": ["Color", "Category"],
  "aggregates": [{ "fn": "COUNT", "column": "*", "as": "N" }]
}
```

With one column there were 4 boxes. Now there are 7. *Black + Frames* and
*Black + Helmets* are different boxes. Only the two white socks have the same
combination, so only that box gets a second row.

More columns in `GROUP BY` means **more boxes, with fewer rows in each**. In
the real table, `GROUP BY Color` gives 10 rows, and
`GROUP BY Color, ProductCategoryID` gives 48.

## Watch it: the second way, with sorted rows

The boxes above are a **hash table**: the engine calculates the box of a row
from its colour. It is the hash table from
[the DISTINCT lesson](06-distinct.md), with a running value in each bucket.

The engine has a second way. If the rows are **sorted** by colour, all the
rows of one colour are next to each other. Then it needs only **one open
box**.

```groupby
{
  "title": "Animation 4: sort first, then one open group",
  "sql": ["SELECT Color, COUNT(*) AS N, SUM(Price) AS Total", "FROM Product", "GROUP BY Color"],
  "columns": ["ID", "Color", "Category", "Price"],
  "rows": [[680, "Black", "Frames", 1400], [706, "Red", "Frames", 1400], [707, "Red", "Helmets", 35], [708, "Black", "Helmets", 35], [709, "White", "Socks", 10], [771, "Black", "Bikes", 3400], [994, null, "Bearings", 54], [710, "White", "Socks", 10]],
  "groupBy": ["Color"],
  "aggregates": [{ "fn": "COUNT", "column": "*", "as": "N" }, { "fn": "SUM", "column": "Price", "as": "Total" }],
  "mode": "sort"
}
```

See what is different:

- When the colour **changes**, the open group is finished. No later row can
  belong to it, because the rows are sorted. So it goes to the result at
  once.
- The engine remembers **one group**, not all of them.
- The result comes out in sorted order. That is an effect of the method, not
  a promise of `GROUP BY`.

| | Boxes (Hash Match) | Sorted (Stream Aggregate) |
|---|---|---|
| Needs sorted rows | No | Yes: a sort, or an index on the group column |
| Remembers | All the groups | One group |
| First result row | After the last row is read | When the first group ends |
| Good when | Many rows, few groups, no index | An index has the order, or the rows are few |

You do not choose. The optimizer does, and the execution plan shows which
one it took. With an index on `Color`, the sort step costs nothing.

## Four more facts

**1. `GROUP BY` without an aggregate is `DISTINCT`.** One row for each box,
and nothing counted: that is the list of different values.

```sql
SELECT Color FROM SalesLT.Product GROUP BY Color;     -- 10 rows
SELECT DISTINCT Color FROM SalesLT.Product;           -- the same 10 rows
```

**2. The alias does not work in `GROUP BY`.** The boxes are made before the
columns are named.

```sql
SELECT Color AS ProductColor, COUNT(*) AS N
FROM SalesLT.Product
GROUP BY Color;                    -- not: GROUP BY ProductColor
```

| Step | Clause | Does |
|---|---|---|
| 1 | `FROM` | Gets the table |
| 2 | `WHERE` | Removes **rows** |
| 3 | `GROUP BY` | Makes the boxes and the running values |
| 4 | `HAVING` | Removes **groups** |
| 5 | `SELECT` | One row for each box. The alias is made here |
| 6 | `ORDER BY` | Sorts |

The phase strip at the top of each animation shows the same order.

**3. NULL is one group.** In the real table, the 50 products with no colour
are one row of the result.

**4. No order is promised.** If you need the groups sorted, write `ORDER BY`.

## In an app with an ORM

`GROUP BY` is the query behind each dashboard and each report: *orders for
each status*, *sales for each month*, *users for each country*, and the
number next to each colour in the shop filter.

```ts
const rows = await this.productRepo
  .createQueryBuilder('p')
  .select('p.Color', 'color')
  .addSelect('COUNT(*)', 'count')
  .groupBy('p.Color')
  .getRawMany<{ color: string | null; count: number }>();
// [{ color: 'Black', count: 89 }, { color: null, count: 50 }, …]
```

Three things to know:

- The result is **not entities**. A row of a group is not a product, so the
  ORM cannot give you `Product` objects. Use `getRawMany()`, and the aliases
  are your keys.
- There is a row with `color: null`. The filter in the UI must do something
  with it: hide it, or show "No colour".
- Do not load all the rows and group them in JavaScript with a `Map`. It is
  animation 1, written by hand, after all the rows crossed the network.

## Key takeaways

- `GROUP BY` is **dealing cards into piles**: for each row, find its box or
  start a new one, and update the running values of that box.
- The result has **one row for each box**. The number of result rows is the
  number of groups.
- `WHERE` removes rows **before** the boxes are made. A value with no rows
  left has no box and no result row.
- Each column in `SELECT` must be **in `GROUP BY` or inside an aggregate**: a
  box has many values of other columns, and one row cannot hold them.
- More columns in `GROUP BY`: more boxes, fewer rows in each.
- The engine uses boxes in memory (**Hash Match**) or sorted rows with one
  open group (**Stream Aggregate**).
- `GROUP BY` without an aggregate is `DISTINCT`. An alias does not work in
  it. NULL is one group. No order is promised.
