---
title: "WHERE: keep some rows, and how the engine finds them"
lede: SELECT cuts columns. WHERE cuts rows. The engine has two ways to find the rows, read everything or go straight there, and what you write in WHERE decides which one it can use.
quiz:
  - q: Which clause changes the number of rows in the result?
    options:
      - SELECT
      - FROM
      - WHERE
    answer: 2
    why: The SELECT clause chooses columns. The number of rows stays 295 until a WHERE clause removes some.
  - q: "WHERE ProductID > 710. Is the row with ProductID 710 in the result?"
    options:
      - Yes
      - No. 710 is not more than 710
      - Only if it is the first row
    answer: 1
    why: To include 710, write >= 710. The order of the two signs is fixed. It is >=, never =>.
  - q: "WHERE Color = \"White\" gives an error about an invalid column name. Why?"
    options:
      - Double quotation marks mean a name, such as a column. A text value needs single quotation marks
      - White is a reserved word
      - Text cannot be compared with =
    answer: 0
    why: "'White' is a string literal. \"White\" and [White] are names of objects. The engine looked for a column named White."
  - q: ProductID is the primary key. Which predicate lets the engine go straight to the row?
    options:
      - WHERE ProductID + 1 = 711
      - WHERE ProductID = 710
      - WHERE NOT (ProductID = 710)
    answer: 1
    why: The column is alone on its side, so the engine can use the index to seek. A calculation on the column forces a test of each row. NOT returns nearly all rows, so there is nothing to seek.
  - q: "SELECT Color AS ProductColor FROM SalesLT.Product WHERE ProductColor = 'White'. What happens?"
    options:
      - It works
      - An error. WHERE runs before SELECT, so the alias does not exist yet
      - It returns no rows
    answer: 1
    why: The engine filters the rows before it names the columns. Use the real column name in WHERE.
---

# WHERE: Keep Some Rows

So far each query returned all 295 rows. The `SELECT` clause can remove
columns. It can never remove a row.

![The SELECT clause cuts the table from the side: fewer columns. The WHERE clause cuts it from the top: fewer rows.](where-1-columns-and-rows.svg)

```sql
SELECT ProductID, Name, Color, ListPrice
FROM SalesLT.Product
WHERE ProductID = 710;             -- 1 row
```

## Three words first

You know [statement and clause](04-statement-and-clause.md). The `WHERE`
clause has three smaller parts, and each has an exact name.

| Word | What it is | In `WHERE ProductID = 710` |
|---|---|---|
| **Predicate** | The full test. For each row it is true or it is not | `ProductID = 710` |
| **Operator** | The sign that compares | `=` |
| **Literal** | A value that you typed, not a column | `710` |

The engine tests the predicate on a row. True: the row stays. Not true: the
row is dropped.

## The comparison operators

![Six operators on a line of numbers around 710. Each one shows which side it keeps and if 710 is included.](where-2-operators.svg)

| Operator | Meaning | Note |
|---|---|---|
| `=` | Equal | **One** sign. Not `==` as in JavaScript. |
| `>` `<` | More than, less than | The value itself is not included. |
| `>=` `<=` | More than or equal, less than or equal | The order is fixed: `>=`. `=>` is an error. |
| `<>` | Not equal | The standard form. |
| `!=` | Not equal | The same as `<>`. Works, but `<>` is the usual one in T-SQL. |

`NOT` turns a predicate into its opposite:

```sql
WHERE NOT (ProductID = 710)        -- the same rows as ProductID <> 710
```

The parentheses are optional. Write them. With a long condition, they show
what the `NOT` applies to.

## Text needs single quotation marks

```sql
WHERE Color = White                -- error: Invalid column name 'White'
WHERE Color = 'White'              -- correct
```

Without quotation marks, the engine reads `White` as a **name**. It looks for
a column named `White`. Three kinds of marks, three meanings:

| You write | The engine reads | It is called |
|---|---|---|
| `'White'` | The text *White* | A **string literal** |
| `[White]` or `"White"` | A column or table named *White* | An **identifier** |
| `White` | A column or table named *White* | An identifier |
| `N'White'` | The text *White*, in Unicode | An `nvarchar` string literal |

The `N` is not a part of the text. It says which **type** of text this is.
The data type lesson explains `varchar` and `nvarchar`. For now: `N'White'`
looks for *White*, not for *NWhite*.

> [!NOTE]
> In this database, `'white'`, `'WHITE'` and `'White'` find the same rows. The
> default collation does not look at upper and lower case. In JavaScript,
> `'white' === 'White'` is false. In the database, the collation decides.

## The alias does not work here

```sql
SELECT Color AS ProductColor
FROM SalesLT.Product
WHERE ProductColor = 'White';      -- error: Invalid column name 'ProductColor'

SELECT Color AS ProductColor
FROM SalesLT.Product
WHERE Color = 'White';             -- correct: the real column name
```

You saw why in [column aliases](05-column-aliases.md): the engine runs `FROM`,
then `WHERE`, and only then `SELECT`. When `WHERE` runs, the name
`ProductColor` does not exist yet.

## How the engine finds the rows

The table has 295 rows on the disk, in **pages**. A page is a block of 8 KB
with some tens of rows in it. To answer a `WHERE`, the engine must find the
rows that pass. It has two ways.

![A seek goes down the index to one page. A scan reads all the pages.](where-3-seek-and-scan.svg)

### Way 1: a scan. Read everything

```sql
SELECT Name FROM SalesLT.Product WHERE Color = 'White';
```

There is no index on `Color`. The engine has no idea where the white products
are. Press play.

```flow
{
  "title": "Scan: test each row",
  "counter": { "label": "Rows read", "expected": 295 },
  "actors": [
    { "id": "t", "label": "All pages of the table", "icon": "database" },
    { "id": "f", "label": "Predicate: Color = 'White'", "icon": "server" },
    { "id": "r", "label": "Result", "icon": "user" }
  ],
  "steps": [
    { "title": "The engine starts at the first page.", "text": "It does not know where the white products are. So each row must be tested.", "focus": "t", "count": 0,
      "status": { "t": { "text": "295 rows", "tone": "info" } } },
    { "title": "Row 1: Color is Black.", "text": "Black = White is not true. The row is dropped.", "from": "t", "to": "f", "label": "Black", "lost": true, "count": 1 },
    { "title": "Row 2: Color is Red.", "text": "Dropped.", "from": "t", "to": "f", "label": "Red", "lost": true, "count": 2 },
    { "title": "Many more rows. Then one with White.", "from": "t", "to": "f", "label": "White", "count": 30,
      "status": { "f": { "text": "True", "tone": "ok" } } },
    { "title": "The predicate is true. The row goes to the result.", "from": "f", "to": "r", "label": "Mountain Bike Socks, M",
      "status": { "r": { "text": "1 row", "tone": "ok" } } },
    { "title": "The engine cannot stop.", "text": "A white product could be anywhere. It reads on to the last row.", "from": "t", "to": "f", "label": "… all the rest", "count": 295,
      "status": { "t": { "text": "All read", "tone": "warn" }, "f": { "text": "Tested 295 times", "tone": "warn" } } },
    { "title": "Done. A few rows out, 295 rows read.", "text": "The cost depends on the size of the table, not on the size of the result.", "focus": "r",
      "status": { "r": { "text": "A few white products", "tone": "ok" } } }
  ]
}
```

### Way 2: a seek. Go straight there

```sql
SELECT Name FROM SalesLT.Product WHERE ProductID = 710;
```

`ProductID` is the primary key. The primary key has an **index**: the rows are
kept in the order of `ProductID`, with a small map above them that says which
range of numbers is on which page. Press play.

```flow
{
  "title": "Seek: follow the map",
  "counter": { "label": "Pages read", "expected": 2 },
  "actors": [
    { "id": "q", "label": "WHERE ProductID = 710", "icon": "user" },
    { "id": "root", "label": "Index: the map", "icon": "log" },
    { "id": "leaf", "label": "Page with 680–779", "icon": "database" }
  ],
  "steps": [
    { "title": "The engine reads the top of the index.", "text": "It is one page: a list of ranges, and the page for each range.", "from": "q", "to": "root", "label": "where is 710?", "count": 1,
      "status": { "root": { "text": "680–779 → page A · 780–889 → page B · …", "tone": "info" } } },
    { "title": "710 is between 680 and 779.", "text": "So it can only be on page A. The other pages are never read.", "from": "root", "to": "leaf", "label": "page A", "count": 2,
      "status": { "leaf": { "text": "Rows 680 … 779, in order", "tone": "info" } } },
    { "title": "On page A, the rows are in order.", "text": "The engine goes to 710 directly.", "focus": "leaf",
      "status": { "leaf": { "text": "Found: 710", "tone": "ok" } } },
    { "title": "One row comes back.", "text": "Two pages read. With a million rows, it would be three or four. Not a million.", "from": "leaf", "to": "q", "label": "Mountain Bike Socks, L",
      "status": { "q": { "text": "1 row", "tone": "ok" } } }
  ]
}
```

This map is a **B-tree**. It is the same idea as the index at the back of a
book: you do not read the book to find a word.

### What each operator lets the engine do

This is where the operators of this lesson meet the engine.

| Predicate | With an index on the column | Why |
|---|---|---|
| `ProductID = 710` | **Seek** to one row | The map points to it. |
| `ProductID > 710` | **Seek** to 710, then read on to the end | The rows after 710 are next to each other. |
| `ProductID <> 710` | **Scan** | Nearly all rows pass. There is no place to go to. |
| `NOT (ProductID = 710)` | **Scan** | The same thing. |
| `ProductID + 1 = 711` | **Scan** | The index is on `ProductID`, not on `ProductID + 1`. The engine must calculate it for each row. |

> [!IMPORTANT]
> Keep the column **alone** on one side of the operator. `ProductID = 710` can
> seek. `ProductID + 1 = 711` gives the same row, but it cannot. A function or
> a calculation on the column hides it from the index.

A scan is not an error. On 295 rows, it takes no time. On 50 million rows, it
is the difference between 3 milliseconds and 30 seconds. The fix for
`Color = 'White'` is an index on that column:

```sql
CREATE INDEX IX_Product_Color ON SalesLT.Product (Color);
```

## In an app with an ORM

A product page: `GET /products/710`. A filter: `GET /products?color=White`.
Each one is a `WHERE` clause. In NestJS with TypeORM:

```ts
this.productRepo.findOneBy({ productId: 710 });
this.productRepo.findBy({ color: 'White' });
this.productRepo.findBy({ productId: MoreThan(710) });
this.productRepo.findBy({ productId: Not(710) });
```

The database does not get `710` or `'White'` in the text of the query. It
gets a **parameter**:

```sql
SELECT … FROM "SalesLT"."Product" "p" WHERE "p"."Color" = @0
-- @0 = N'White'
```

The value travels next to the query, not in it. That is what protects you:

```ts
// Never. The text of the user becomes a part of the statement.
this.dataSource.query(`SELECT * FROM SalesLT.Product WHERE Color = '${color}'`);

// The value stays a value.
this.dataSource.query('SELECT * FROM SalesLT.Product WHERE Color = @0', [color]);
```

If `color` is `' OR 1 = 1 --`, the first line returns the full table. This is
**SQL injection**. With a parameter, the engine looks for a product with that
strange colour, and finds none.

> [!TIP]
> A JavaScript string usually arrives as `nvarchar`: the `N'…'` type. If the
> column is `varchar`, the engine must convert the **column** to compare, for
> each row. That is a calculation on the column, so a seek can become a scan.
> When a simple lookup is slow, compare the type of the parameter with the
> type of the column.

## Key takeaways

- `SELECT` chooses columns. **`WHERE` chooses rows.**
- A **predicate** is a test. Rows where it is true stay.
- `=` is one sign. `>=` and `<=` have a fixed order. `<>` and `!=` mean not
  equal. `NOT (…)` gives the opposite.
- `'White'` is text. `"White"`, `[White]` and `White` are names. `N'…'` is
  Unicode text.
- An alias from `SELECT` cannot be used in `WHERE`.
- The engine finds rows with a **scan** (read all, test each) or a **seek**
  (follow the index to the place).
- `=`, `>`, `<` on an indexed column can seek. `<>`, `NOT` and a calculation
  on the column cannot.
- Keep the column alone on its side of the operator.
- In an app, values go as **parameters**. Never build a `WHERE` from text.
