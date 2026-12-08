---
title: "Schemas and dbo: the folders in a database"
lede: The word in front of a table name is a schema. It is a folder inside the database. One more box, and the full name of a table is complete.
quiz:
  - q: In SalesLT.Product, what is SalesLT?
    options:
      - The database
      - The schema, a folder inside the database
      - The owner of the table
    answer: 1
    why: The name is schema.table. The database is not in the name, because the connection already gave it.
  - q: What does dbo mean?
    options:
      - Database object
      - Database owner
      - Default backup option
    answer: 1
    why: dbo is the user that owns the database. There is also a schema with the same name, and that user owns it.
  - q: Your default schema is dbo. You run SELECT * FROM Product. The table is in SalesLT. What happens?
    options:
      - SQL Server finds it, because there is only one table named Product
      - An error. SQL Server looks in dbo and stops
      - SQL Server asks which schema you mean
    answer: 1
    why: A name with no schema is looked up in your default schema, then in dbo. No other schema is searched.
  - q: All the tables in SalesLT have the same owner. Why?
    options:
      - A table takes the owner of its schema
      - The person who made the tables is always the owner
      - Tables have no owner
    answer: 0
    why: The schema has one owner, and the objects in it take that owner. So one folder means one owner.
---

# Schemas and dbo: The Folders in a Database

In the [last lesson](02-connect-from-your-computer.md) you connected and saw
the list of tables. Each name had a word in front:

```text
SalesLT.Product
SalesLT.Customer
dbo.ErrorLog
```

That word is the **schema**.

## One more box

You know four boxes. The schema is the fifth, inside the database. The table
is inside the schema.

![From the server down to the table. The connection gives the server and the database. The query gives the schema and the table.](schema-1-zoom.svg)

The connection already said which server and which database. So a query needs
only the last two names: **schema.table**.

```sql
SELECT ProductID, Name, ListPrice
FROM SalesLT.Product;
```

## A schema is a folder

Think of the files on your computer. You do not put them all in one place.
You make folders. A schema is a folder for tables.

![The sample database has two schemas. SalesLT holds the sales tables. dbo holds two tables. Each schema has one owner.](schema-2-folders.svg)

A folder gives you three things:

| | With files | With schemas |
|---|---|---|
| **Order** | Photos in one folder, invoices in another | Sales tables in `SalesLT`, billing tables in `Billing` |
| **The same name two times** | `2025/report.pdf` and `2026/report.pdf` | `SalesLT.Product` and `Billing.Product` |
| **One rule for all** | Share a folder, and all its files are shared | Give access to a schema, and all its tables are readable |

## dbo

`dbo` means **database owner**. It is two things with one name:

- A **user**: the one that owns the database and can do everything in it.
- A **schema**: the folder that each database has from the start.

If you make a table and name no schema, it goes into `dbo`. That is why most
databases you have seen are full of `dbo.` names. Nobody chose it. It is the
default folder.

## Owner

Each schema has **one owner**. The tables in it take that owner.

So the sentence to remember is:

> All the objects in one schema have the same owner.

In the sample database, the `dbo` user owns the schema `SalesLT` and the
schema `dbo`. Two folders, one owner.

A company can make it different: the sales team owns `Sales`, the finance team
owns `Billing`. Then the folder also says who is responsible for the tables.

> [!NOTE]
> The owner becomes important in the security section. For now, remember only
> this: **the schema has the owner, and the tables get it from the schema.**

## Leave the schema out, and SQL Server must guess

Each user has a **default schema**. For you, it is `dbo`. Press play.

```flow
{
  "title": "The same table, asked for in two ways",
  "actors": [
    { "id": "q", "label": "Your query", "icon": "user" },
    { "id": "dbo", "label": "dbo (your default)", "icon": "database" },
    { "id": "sales", "label": "SalesLT", "icon": "database" }
  ],
  "steps": [
    { "title": "The two folders.", "text": "The table Product is in SalesLT. It is not in dbo.", "focus": ["dbo", "sales"],
      "status": { "dbo": { "text": "ErrorLog, BuildVersion", "tone": "info" }, "sales": { "text": "Product, Customer, …", "tone": "info" } } },
    { "title": "You ask for a table with no schema.", "text": "SQL Server looks in your default schema.", "from": "q", "to": "dbo", "label": "FROM Product",
      "status": { "q": { "text": "FROM Product", "tone": "info" } } },
    { "title": "It is not there.", "text": "The second place to look is dbo. For you that is the same folder. SQL Server stops.", "from": "dbo", "to": "q", "label": "not found",
      "status": { "q": { "text": "Invalid object name 'Product'", "tone": "bad" } } },
    { "title": "SalesLT was never searched.", "text": "SQL Server does not look in all the folders. It looks in two, at most.", "focus": "sales",
      "status": { "sales": { "text": "Not searched", "tone": "warn" } } },
    { "title": "Now you say which folder.", "from": "q", "to": "sales", "label": "FROM SalesLT.Product",
      "status": { "q": { "text": "FROM SalesLT.Product", "tone": "info" }, "sales": { "text": "Product: found", "tone": "ok" } } },
    { "title": "The rows come back.", "from": "sales", "to": "q", "label": "295 rows",
      "status": { "q": { "text": "295 rows", "tone": "ok" } } }
  ]
}
```

The rule, in one line: a name with no schema is looked up in **your default
schema, then in `dbo`**, and nowhere else.

> [!TIP]
> Always write the two names: `SalesLT.Product`, `dbo.ErrorLog`. Then there is
> nothing to guess, for you or for a different user.

## Three small things about names

- **Square brackets** are for names that need them: a name with a space
  (`[Order Details]`) or a reserved word (`[Order]`). `[SalesLT].[Product]` and
  `SalesLT.Product` are the same.
- **`SELECT *`** means all the columns. Good for a look. In code that stays,
  name the columns.
- **The semicolon** at the end is optional in most places. Write it each time,
  and you never have to know the exceptions.

## Key takeaways

- A **schema** is a folder inside the database. A table name is
  **schema.table**.
- The full path is server → database → schema → table. The connection gives
  the first two. The query gives the last two.
- **`dbo`** means database owner. It is a user, and also the default schema.
- A schema has **one owner**. The tables in it take that owner.
- With no schema in the name, SQL Server looks in **your default schema, then
  `dbo`**, and stops.
- Write **schema.table** each time.
