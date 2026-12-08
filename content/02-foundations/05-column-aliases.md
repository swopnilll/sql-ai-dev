---
title: "Column aliases: a new name for a column"
lede: The table says Name. Your screen, your report or your API wants productName. An alias changes the name on the way out, and costs nothing.
quiz:
  - q: "SELECT ProductID, Name Color, ListPrice FROM SalesLT.Product. How many columns come back?"
    options:
      - 4, but it is an error
      - 3. The column Name comes back with the heading Color
      - 4
    answer: 1
    why: There is no comma after Name, so Color is read as an alias. No error is shown. This is why you always write AS.
  - q: Does an alias change the table?
    options:
      - Yes, the column is renamed
      - No. It changes only the name in the result of this query
      - Yes, until you disconnect
    answer: 1
    why: An alias is a label on the result. The table and its data are not touched.
  - q: "SELECT ListPrice AS Price FROM SalesLT.Product WHERE Price > 100. Why does this fail?"
    options:
      - WHERE runs before SELECT, so the name Price does not exist yet
      - Price is a reserved word
      - An alias cannot be used in any other clause
    answer: 0
    why: The engine filters rows first and names the columns after. ORDER BY runs after SELECT, so the alias works there.
  - q: When does an alias need square brackets?
    options:
      - Always
      - When it has a space in it
      - Never
    answer: 1
    why: "AS Product Color is two words, and the engine cannot tell where the name ends. AS [Product Color] is one name. Better: use no space."
---

# Column Aliases: A New Name for a Column

The table gives each column a name. You do not have to return that name.

```sql
SELECT ProductID, Name AS ProductName, ListPrice
FROM SalesLT.Product;
```

`AS ProductName` is a **column alias**. The result has the heading
`ProductName`. The table still says `Name`.

## Where you need it

| Who reads the result | Wants | Query |
|---|---|---|
| A person, in a report | `Product Name` | `Name AS [Product Name]` |
| A JavaScript app | `productName` | `Name AS productName` |
| A calculation, which has no name at all | `PriceWithTax` | `ListPrice * 1.1 AS PriceWithTax` |

The third row is the important one. A calculated column has **no name** until
you give it one. A view or an API cannot use a column with no name.

## Always write AS

`AS` is optional. This is why you write it each time.

![With the comma, five columns come back. Without the comma, Color becomes the alias of Name, and four columns come back with no error.](alias-1-missing-comma.svg)

One missing comma, no error, and a column with the wrong data under the wrong
heading. With a habit of always writing `AS`, a name next to a name with no
`AS` is clearly a mistake.

## Names with a space

```sql
SELECT Color AS Product Color      -- error: two words
FROM SalesLT.Product;

SELECT Color AS [Product Color]    -- one name
FROM SalesLT.Product;
```

Brackets make the two words one name. For a report, that is fine. For an app,
use `ProductColor` or `productColor`: a name with a space is hard to use in
code.

## What the engine does with an alias

Nothing to the data. An alias is a **label**.

When the engine sends a result, it first sends one small header: the names and
types of the columns. Then it sends the rows. The alias changes one word in
that header. No row is copied or changed.

So an alias is free. Use as many as you want.

## Where the alias exists, and where it does not

You write `SELECT` first. The engine does not run it first.

![The engine runs FROM, then WHERE, then SELECT, then ORDER BY. The alias is made in SELECT. WHERE cannot see it. ORDER BY can.](alias-2-order.svg)

```sql
SELECT ListPrice * 1.1 AS PriceWithTax
FROM SalesLT.Product
WHERE PriceWithTax > 100;          -- error: Invalid column name 'PriceWithTax'

SELECT ListPrice * 1.1 AS PriceWithTax
FROM SalesLT.Product
WHERE ListPrice * 1.1 > 100        -- write the calculation again
ORDER BY PriceWithTax;             -- the alias works here
```

## In an app with an ORM

In a NestJS app you do not write this SQL. The ORM writes it, and it uses
aliases all the time. With TypeORM:

```ts
const rows = await this.productRepo
  .createQueryBuilder('p')
  .select('p.ProductID', 'id')
  .addSelect('p.Name', 'productName')
  .getRawMany();
// [{ id: 680, productName: 'HL Road Frame - Black, 58' }, …]
```

The second argument is the alias. It becomes the key of the JavaScript object.
The SQL that goes to the database is the one from the top of this lesson:

```sql
SELECT "p"."ProductID" AS "id", "p"."Name" AS "productName"
FROM "SalesLT"."Product" "p"
```

Two more aliases are in that line. `"p"` is an alias for the **table**: the
same idea, for a table name. And look at the `FROM`: the ORM writes the
schema, because the entity said so.

```ts
@Entity({ schema: 'SalesLT', name: 'Product' })
export class Product { … }
```

> [!TIP]
> When an ORM gives you objects with odd keys such as `p_Name`, those are the
> aliases that it made for you. Turn on query logging and read the SQL. It is
> the fastest way to see what the database was asked.

## Key takeaways

- `AS NewName` changes the name of a column **in the result only**.
- A calculated column has no name. Give it an alias.
- **Always write `AS`.** A missing comma then cannot hide as an alias.
- A name with a space needs brackets. In an app, use a name with no space.
- An alias is a label in the header of the result. It costs nothing.
- The alias is made in `SELECT`. `WHERE` runs before that and cannot use it.
  `ORDER BY` runs after and can.
- An ORM writes aliases for you. They become the keys of your objects.

Next: [DISTINCT, and what the engine does to find the duplicates](06-distinct.md).
