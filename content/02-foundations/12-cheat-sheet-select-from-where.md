---
title: "One page: SELECT, FROM, WHERE"
lede: All of the last eight lessons on one page. Read it before the exam, and keep it open when you write a query without help.
mins: 6
quiz:
  - q: In which order does the engine run these clauses?
    options:
      - SELECT, FROM, WHERE
      - FROM, WHERE, SELECT
      - FROM, SELECT, WHERE
    answer: 1
    why: Get the table, filter the rows, then choose and name the columns. That is why an alias does not work in WHERE.
  - q: Which predicate finds the rows where Color has no value?
    options:
      - Color = NULL
      - Color = ''
      - Color IS NULL
    answer: 2
    why: A comparison with NULL is UNKNOWN for every row. IS NULL is the only test that answers TRUE or FALSE.
  - q: Which date literal is safe for all date types and all session settings?
    options:
      - "'20050701'"
      - "'2005-07-01'"
      - "'07/01/2005'"
    answer: 0
    why: Year, month, day with no separators. The form with hyphens is not safe for the older datetime type.
  - q: "WHERE A OR B AND C is read as:"
    options:
      - (A OR B) AND C
      - A OR (B AND C)
      - It is an error
    answer: 1
    why: AND is done before OR. Write the parentheses each time you mix them.
  - q: Which of these can use an index on Name to seek?
    options:
      - "Name LIKE '%Frame%'"
      - "Name LIKE 'LL Mountain%'"
      - "Name <> 'LL Mountain Frame'"
    answer: 1
    why: Only a pattern with a fixed start is a range in the sorted index. A leading wildcard and a not-equal test must read all rows.
  - q: 295 rows. 4 are white, 50 are NULL. How many rows for WHERE Color <> 'White'?
    options:
      - 291
      - 245
      - 241
    answer: 2
    why: The 50 NULL rows are UNKNOWN, and WHERE keeps only TRUE. Add OR Color IS NULL to get 291.
---

# One Page: SELECT, FROM, WHERE

![One query with its four clauses, the order in which the engine runs them, and the four kinds of value you write in a WHERE clause.](cheat-1-one-picture.svg)

## The skeleton

```sql
SELECT DISTINCT Name AS ProductName, ListPrice     -- 3. which columns
FROM SalesLT.Product                               -- 1. which table
WHERE Color = 'White' AND ListPrice < 100          -- 2. which rows
ORDER BY ProductName;                              -- 4. in which order
```

| You write | The engine runs | So |
|---|---|---|
| `SELECT` first | `FROM` → `WHERE` → `SELECT` → `DISTINCT` → `ORDER BY` | An alias does **not** work in `WHERE`. It works in `ORDER BY`. |

One **statement**, made of **clauses**. Only the `SELECT` clause is required.
[More](04-statement-and-clause.md)

## SELECT: the columns

| You write | You get | Remember |
|---|---|---|
| `SELECT *` | All columns | For a look only. Name the columns in real code. |
| `SELECT Name, Color` | Two columns | The number of rows does not change. |
| `Name AS ProductName` | A new name in the result | **Always write `AS`.** A missing comma makes an alias with no error. |
| `AS [Product Name]` | A name with a space | Needs brackets. |
| `ListPrice * 1.1 AS WithTax` | A calculated column | It has no name until you give it one. |
| `SELECT DISTINCT Color` | Each value one time | It is the **combination of all columns**. `NULL` is one value. No order is promised. |

[Aliases](05-column-aliases.md) · [DISTINCT](06-distinct.md)

## FROM: the table

| You write | Remember |
|---|---|
| `FROM SalesLT.Product` | **schema.table**. Always write the two parts. |
| `FROM Product` | Looked up in your default schema, then in `dbo`, and nowhere else. |
| `dbo` | *Database owner*. A user, and also the default schema. |
| `[Order Details]` | Brackets for a name with a space or a reserved word. |

[Schemas and dbo](03-schemas-and-dbo.md)

## WHERE: the rows

`WHERE` keeps a row only if the predicate is **TRUE**.

| Operator | Example | Remember |
|---|---|---|
| `=` | `ProductID = 710` | One sign, not `==`. |
| `<>` `!=` | `ProductID <> 710` | The same. `<>` is the usual one. |
| `>` `<` | `ProductID > 710` | 710 is **not** included. |
| `>=` `<=` | `ProductID >= 710` | 710 **is** included. Never `=>`. |
| `AND` | `A AND B` | The two are true. Fewer rows. |
| `OR` | `A OR B` | At least one is true. More rows. Each side is a full predicate. |
| `NOT` | `NOT (A)` | The opposite. Write the parentheses. |
| `IN` | `Color IN ('White', 'Multi')` | Exact values. No wildcards. |
| `BETWEEN` | `ProductID BETWEEN 710 AND 719` | **The two ends are included.** Not for dates with a time. |
| `LIKE` | `Name LIKE 'LL%'` | A pattern. Wildcards work only here. |
| `IS NULL` | `Color IS NULL` | The only test for a missing value. |

**Order: `NOT`, then `AND`, then `OR`.** With `AND` and `OR` together, always
write parentheses.

[WHERE](07-where.md) · [AND, OR, IN, BETWEEN](10-and-or-in-between.md)

## The values you type

| Kind | Write | Do not write | Why |
|---|---|---|---|
| Number | `710` | `'710'` | No quotation marks. |
| Text | `'White'` | `"White"`, `White` | Double marks and no marks mean a **name**. |
| Unicode text | `N'White'` | | The `N` is the type, not a part of the text. |
| Date | `'20050701'` | `'07/01/2005'`, `'01/07/05'` | Two meanings, by session setting. Four digits for the year. |
| Date and time | `'2005-07-01T14:30:00'` | | The `T` form is safe for all types. |
| Missing | `IS NULL` | `= NULL`, `= ''` | NULL is not a value that you compare. |

A full day in a column with times:

```sql
WHERE OrderDate >= '20050701' AND OrderDate < '20050702'
```

[Dates](08-where-with-dates.md)

## LIKE patterns

| Pattern | Finds |
|---|---|
| `'LL%'` | Starts with LL |
| `'%38'` | Ends with 38 |
| `'%Frame%'` | Contains Frame |
| `'_L%'` | One character, then L, then anything |
| `'[bm]%'` | Starts with b or m |
| `'[b-m]%'` | Starts with a letter from b to m |
| `'[^b-m]%'` | Starts with a letter not from b to m |
| `'%[_]%'` `'%[%]%'` | A real underscore, a real percent sign |

`%` = any number of characters, also none. `_` = one character. Not `*` and
`?`. If `b` finds `B` depends on the **collation**: `CI` is case insensitive,
`CS` is case sensitive.

[LIKE](09-like.md)

## NULL

| Fact | Consequence |
|---|---|
| NULL means **not known**. Not `''`, not `0`. | |
| A comparison with NULL is **UNKNOWN**. | The row is dropped: by `=`, `<>`, `<`, `LIKE`, `IN`, `BETWEEN`. |
| `Color <> 'White'` | Does **not** return the NULL rows. Add `OR Color IS NULL`. |
| `TRUE OR UNKNOWN` = TRUE | One true side decides an `OR`. |
| `FALSE AND UNKNOWN` = FALSE | One false side decides an `AND`. |
| `NOT UNKNOWN` = UNKNOWN | `NOT` does not bring the rows back. |
| `NOT IN (…, NULL)` | Returns **no rows**. |

[NULL](11-null.md)

## Fast or slow: seek or scan

With an index on the column:

| Seek: goes to the rows | Scan: reads all rows |
|---|---|
| `Col = value` | `Col <> value` |
| `Col > value`, `Col BETWEEN a AND b` | `NOT (Col = value)` |
| `Col LIKE 'text%'` | `Col LIKE '%text'`, `'%text%'` |
| `Col IN (a, b)` | `Col + 1 = value`, `YEAR(Col) = 2005` |
| `Col IS NULL` | `ISNULL(Col, '') = ''` |

**One rule: keep the column alone on its side of the operator.** No index on
the column means a scan, whatever you write.

For `DISTINCT`, the engine uses a hash table, a sort, or an index that is
already in order. It makes no temporary table.

## Ten traps

| # | The trap | The fix |
|---|---|---|
| 1 | "The SELECT clause has six statements" | A **statement** has **clauses**. Never the other way. |
| 2 | `SELECT ProductID, Name Color` | A missing comma is an alias. Always write `AS`. |
| 3 | `WHERE ProductColor = 'White'` (an alias) | Use the real column name in `WHERE`. |
| 4 | `WHERE Color = "White"` | Single quotation marks for text. |
| 5 | `WHERE Name = 'LL%'` | Wildcards need `LIKE`. |
| 6 | `WHERE Color = NULL` | `IS NULL`. |
| 7 | `WHERE Color <> 'White'` loses rows | Add `OR Color IS NULL`. |
| 8 | `WHERE A OR B AND C` | Parentheses. `AND` is done first. |
| 9 | `WHERE Color = 'White' OR 'Multi'` | `Color IN ('White', 'Multi')`. |
| 10 | `WHERE SellStartDate = '07/01/2005'` | `'20050701'`. |

## In an app

| In the database | In NestJS with TypeORM |
|---|---|
| `SELECT Name AS productName` | `.select('p.Name', 'productName')` |
| `SELECT DISTINCT` | `.distinct(true)`. Do it in the database, not with a `Set`. |
| `WHERE a AND b` | One object: `{ a, b }` |
| `WHERE a OR b` | An array: `[{ a }, { b }]` |
| `IN`, `BETWEEN`, `LIKE` | `In([…])`, `Between(a, b)`, `Like('x%')` |
| `IS NULL` | `IsNull()`. Never pass `null` or `undefined` as a filter value. |
| `AND (… OR …)` | `new Brackets(…)` |
| A value in a `WHERE` | Always a **parameter**. Never text that you join. |

When a result is wrong or slow, turn on the query log and read the SQL. Then
use this page.
