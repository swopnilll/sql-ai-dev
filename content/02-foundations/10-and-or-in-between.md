---
title: "AND, OR, IN, BETWEEN: more than one condition"
lede: One predicate is a test. Real questions need two or three. AND makes the result smaller, OR makes it larger, and when you mix them without parentheses, the engine groups them in a way you did not mean.
quiz:
  - q: 4 products are white. 5 products have a ProductID below 710. One product is in the two groups. How many rows does OR return?
    options:
      - 9
      - 8
      - 1
    answer: 1
    why: OR keeps a row if at least one predicate is true. The product that is in the two groups comes back one time, not two. 4 + 5 - 1 = 8.
  - q: "WHERE Color = 'White' OR 'Multi'. What is wrong?"
    options:
      - Nothing
      - Each side of OR must be a complete predicate. 'Multi' alone is not a test
      - OR cannot be used with text
    answer: 1
    why: "Write Color = 'White' OR Color = 'Multi', or shorter, Color IN ('White', 'Multi')."
  - q: "WHERE ProductID BETWEEN 710 AND 719. Are 710 and 719 in the result?"
    options:
      - Yes, the two ends are included
      - Only 710
      - No, only 711 to 718
    answer: 0
    why: "BETWEEN is the same as >= 710 AND <= 719. The two ends are included."
  - q: "WHERE A OR B AND C. How does the engine group this?"
    options:
      - (A OR B) AND C
      - A OR (B AND C)
      - From left to right
    answer: 1
    why: AND is done before OR, the same as multiplication before addition. If you meant the first form, you must write the parentheses.
  - q: You want ProductID from 710 to 719. Which word goes between the two predicates, ProductID >= 710 and ProductID <= 719?
    options:
      - OR
      - AND
      - IN
    answer: 1
    why: The two must be true for the same row. With OR, 800 passes because it is more than 710, and each row of the table passes one of the two.
  - q: Can a WHERE clause use a column that is not in the SELECT clause?
    options:
      - No
      - Yes. WHERE runs before SELECT and has all the columns of the table
      - Only with an alias
    answer: 1
    why: The engine takes the table from FROM, filters with WHERE, and chooses the columns after that.
---

# AND, OR, IN, BETWEEN

One predicate answers a simple question: *which products are white?* Real
questions have more parts: *white, and cheap. Or on sale. But not socks.*

Two words join predicates: **`AND`** and **`OR`**. They are the **logical
operators**.

## Two groups

Start with two predicates and look at each one alone.

```sql
WHERE Color = 'White'              -- 4 rows
WHERE ProductID < 710              -- 5 rows
```

![Two groups of products that have one product in common. OR keeps all of the two groups. AND keeps only the product that is in the two.](logic-1-two-groups.svg)

| | Keeps a row if | Result | Compared with one predicate |
|---|---|---|---|
| **`OR`** | **At least one** predicate is true | 8 rows | Larger, or the same |
| **`AND`** | **The two** predicates are true | 1 row | Smaller, or the same |

```sql
WHERE Color = 'White' OR  ProductID < 710     -- 8 rows, not 9
WHERE Color = 'White' AND ProductID < 710     -- 1 row: product 709
```

Why 8 and not 4 + 5 = 9? Product 709 is white **and** below 710. `OR` asks
each row one question, *is at least one true?*, so the row comes back one
time.

> [!NOTE]
> `WHERE` can use a column that is not in your `SELECT` list. The engine
> filters first, with all the columns of the table, and chooses the columns to
> return after that.

## Each side must be a complete predicate

```sql
WHERE Color = 'White' OR 'Multi'              -- error
WHERE Color = 'White' OR Color = 'Multi'      -- correct
```

In English you say "white or multi". The engine does not fill in the missing
part. Each side of `AND` and `OR` must be a full test with its own column.

## IN: one of a list

Many `OR`s on the same column are long. `IN` is the short form.

```sql
WHERE Color IN ('White', 'Multi')             -- 12 rows
-- the same as: Color = 'White' OR Color = 'Multi'
```

`IN` is a list of **exact values**. Wildcards do not work in it: `IN ('W%')`
looks for a colour named `W%`.

## BETWEEN: a range

For a range you need two predicates on the same column. Which word joins
them?

```sql
WHERE ProductID >= 710 OR  ProductID <= 719   -- all 295 rows
WHERE ProductID >= 710 AND ProductID <= 719   -- 710 to 719
```

With `OR`, product 800 passes: it is more than 710, and one true side is
enough. Each number is on one side or the other, so each row passes. A range
needs **`AND`**: the two tests must be true for the same row.

`BETWEEN` is the short form:

```sql
WHERE ProductID BETWEEN 710 AND 719           -- the same rows
```

![IN is a list of exact points. BETWEEN is a range that includes its two ends.](logic-2-points-and-range.svg)

> [!WARNING]
> `BETWEEN` **includes the two ends**. That is fine for whole numbers. For a
> date with a time, it is a trap: `BETWEEN '20050701' AND '20050731'` stops at
> midnight at the start of 31 July, and loses the orders of that last day.
> Use the range from [the dates lesson](08-where-with-dates.md): `>=` the
> first day `AND <` the day after the last.

The opposite forms work as you expect: `NOT IN (…)` and `NOT BETWEEN … AND …`.

## Mix AND and OR: the order is not left to right

This is the part that causes real damage.

```sql
WHERE Color = 'White' OR Color = 'Multi' AND ListPrice < 10
```

You mean: *white or multi, and cheap.* The engine reads it differently,
because **`AND` is done before `OR`**. It is the same rule as in arithmetic:
`2 + 3 × 4` is 14, not 20.

![The same three predicates, grouped in two ways. Without parentheses, AND takes its two neighbours first.](logic-3-and-before-or.svg)

| Step | Operator |
|---|---|
| 1 | `NOT` |
| 2 | `AND` |
| 3 | `OR` |

```sql
-- What the engine does:
WHERE Color = 'White' OR (Color = 'Multi' AND ListPrice < 10)

-- What you meant:
WHERE (Color = 'White' OR Color = 'Multi') AND ListPrice < 10
```

> [!IMPORTANT]
> When a `WHERE` has an `AND` and an `OR`, **write the parentheses**. Always.
> Do not learn to read the order. Make it visible.

## How the engine does it

The operators of this lesson change what the engine can do with an index.

**`AND`: seek with one, test the other.** Press play.

```flow
{
  "title": "WHERE ProductID < 710 AND Color = 'White'",
  "counter": { "label": "Rows read", "expected": 5 },
  "actors": [
    { "id": "o", "label": "Optimizer", "icon": "server" },
    { "id": "i", "label": "Index on ProductID", "icon": "database" },
    { "id": "f", "label": "Test: Color = 'White'", "icon": "log" },
    { "id": "r", "label": "Result", "icon": "user" }
  ],
  "steps": [
    { "title": "Two predicates. Which one first?", "text": "The engine does not use your order. It takes the predicate that has an index and removes the most rows.", "focus": "o", "count": 0,
      "status": { "o": { "text": "ProductID has an index", "tone": "info" } } },
    { "title": "It seeks with ProductID < 710.", "text": "A range at the start of the index. Five rows.", "from": "o", "to": "i", "label": "< 710", "count": 5,
      "status": { "i": { "text": "680, 706, 707, 708, 709", "tone": "ok" } } },
    { "title": "Only these five rows get the second test.", "text": "The other 290 rows are never read, so their colour is never looked at.", "from": "i", "to": "f", "label": "5 rows",
      "status": { "f": { "text": "Black, Red, Red, Black, White", "tone": "info" } } },
    { "title": "One row is white.", "from": "f", "to": "r", "label": "709",
      "status": { "r": { "text": "1 row", "tone": "ok" } } },
    { "title": "AND makes the work smaller.", "text": "Each predicate that is added can only remove rows. The engine starts with the cheapest way in.", "focus": "r" }
  ]
}
```

**`OR`: two places to look.** With `Color = 'White' OR ProductID < 710`, there
is no single place in one index where all the rows are. The engine has two
choices: do **one seek for each side** and put the results together without
duplicates, or **scan** the table and test the two predicates on each row. If
one side has no index, only the scan is left.

| You write | The engine can | Note |
|---|---|---|
| `A AND B` | Seek with the better one, test the other | More predicates, less work |
| `A OR B` | One seek for each side, then join. Or a scan | One side with no index forces a scan |
| `Color IN ('White', 'Multi')` | One seek for each value | Needs an index on the column |
| `BETWEEN 710 AND 719` | One range seek | It is `>= AND <=` |

> [!NOTE]
> In JavaScript, `a && b` tests `a` first, and does not touch `b` if `a` is
> false. SQL gives **no such promise**. The engine can test the predicates in
> any order. Do not write a `WHERE` that is only safe if the first test runs
> first.

## In an app with an ORM

In TypeORM, the shape of the object is the logic:

```ts
// One object: AND
this.repo.findBy({ color: 'White', productId: LessThan(710) });

// An array of objects: OR
this.repo.findBy([{ color: 'White' }, { productId: LessThan(710) }]);

// IN and BETWEEN
this.repo.findBy({ color: In(['White', 'Multi']) });
this.repo.findBy({ productId: Between(710, 719) });
```

The precedence trap is worst here, because you do not see the SQL. A real
case: an app with many customers in one database, and each query must stay
inside one customer.

```ts
qb.where('o.tenantId = :tenantId', { tenantId })
  .andWhere("o.status = 'open'")
  .orWhere("o.status = 'pending'");
```

```sql
WHERE o.tenantId = @0 AND o.status = 'open' OR o.status = 'pending'
-- the engine reads:
WHERE (o.tenantId = @0 AND o.status = 'open') OR o.status = 'pending'
```

The pending orders of **all customers** come back. That is not a slow query.
It is a data leak. The fix is the parentheses, which TypeORM calls `Brackets`:

```ts
qb.where('o.tenantId = :tenantId', { tenantId })
  .andWhere(new Brackets((b) =>
    b.where("o.status = 'open'").orWhere("o.status = 'pending'")));
// better: .andWhere('o.status IN (:...statuses)', { statuses: ['open', 'pending'] })
```

> [!TIP]
> `IN` with a list from the app is fine for tens of values. For thousands, it
> is not: each value is a parameter, and SQL Server permits about 2,100
> parameters in one request. A long list belongs in a table that you join.

## Key takeaways

- **`OR`**: at least one predicate is true. The result gets larger.
  **`AND`**: all are true. The result gets smaller.
- A row that passes the two sides of an `OR` comes back one time.
- Each side of `AND` and `OR` is a **complete predicate**.
- **`IN (…)`** is a list of exact values. No wildcards.
- **`BETWEEN a AND b`** is `>= a AND <= b`. The two ends are included. Do not
  use it for dates with a time.
- A range needs `AND`, not `OR`.
- The order is **`NOT`, then `AND`, then `OR`**. With `AND` and `OR` together,
  always write parentheses.
- `AND` lets the engine seek with one predicate and test the rest. `OR` needs
  one seek for each side, or a scan.
- SQL does not promise the order in which the predicates are tested.
