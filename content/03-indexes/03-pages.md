---
title: "Pages: where the rows really are"
lede: A table is not one long list on the disk. It is many small blocks of 8 KB, and each block is a page. Before you create an index, you must see the pages, because an index is made of them too.
quiz:
  - q: "How large is one page?"
    options:
      - 8 KB
      - 1 MB
      - It depends on the table
    answer: 0
    why: "A page is always 8 KB: 8,192 bytes. This is the same for each table and each index."
  - q: "The engine needs one row. How much does it read from the disk?"
    options:
      - Only that row
      - The full page that has the row
      - The full table
    answer: 1
    why: The page is the unit of reading and writing. The engine cannot read less than a page.
  - q: "What is the best measure of the cost of a query?"
    options:
      - The number of rows in the result
      - The number of characters in the SQL
      - The number of pages the engine reads
    answer: 2
    why: Each page is a read. A query that reads 3 pages is cheap. A query that reads 10,000 pages is not.
  - q: "Why does an index on one column need fewer pages than the table?"
    options:
      - The index does not have all the rows
      - Each index entry is narrow, so many more entries go on one page
      - Index pages are larger than table pages
    answer: 1
    why: The index has an entry for each row, but an entry holds only the key and where the row is. Narrow entries, fewer pages.
  - q: "What is in the header of a page?"
    options:
      - The names of the columns
      - Data about the page, for example its number and the links to the next page and the page before
      - The SQL that made the table
    answer: 1
    why: The header is 96 bytes of data about the page itself. The links are how the engine goes from one page to the next.
  - q: "What is a heap?"
    options:
      - A table with no clustered index. Its rows are in no special order
      - An index with too many columns
      - A page that is full
    answer: 0
    why: In a heap, a new row goes into a page that has room. There is no sort order.
---

# Pages: Where the Rows Really Are

Until now, a table was a grid: rows and columns. That picture is good for
writing queries. It is not how the data is on the disk.

This lesson has no index in it. It shows the thing that indexes are made
of. The next lesson uses it.

## The file is cut into pages

Your database is a file on a disk in Azure. The engine does not see the
file as one long text. It cuts the file into blocks of the same size.

> **Page**: a block of **8 KB** (8,192 bytes) in the database file. It is
> the smallest piece that the engine reads or writes.

![Left: the database file as a grid of numbered pages. Right: page 7, large. A header of 96 bytes at the top, then the rows one after the other, then free space, then the row offsets at the bottom.](page-1-file-of-pages.svg)

Think of a ring binder. The table is the binder. A page is one sheet of
paper. You cannot take half a sheet out of a binder: you take the sheet.

## What is in one page

| Part | What it holds |
|---|---|
| **Header** (96 bytes) | Data about the page: its number, which table or index it is for, the **next page** and the **page before**, how much space is free. |
| **Rows** | The rows, one after the other. |
| **Free space** | Room for more rows. When there is none, the page is **full**. |
| **Row offsets** | A small list at the end: where each row starts in the page. |

Two things in this table come back in the next lessons:

- The **links** to the next page and the page before. They let the engine
  read pages in order.
- **Full**. A full page with a new row to put in it is where the problems
  start.

## The engine reads pages, not rows

This is the most important sentence of the lesson.

To give you one row, the engine reads the **full page** that has the row.
To test 1,000 rows that are on 10 pages, it reads 10 pages.

```flow
{
  "title": "Animation: one row wanted, one page read",
  "counter": { "label": "Pages read", "expected": 1 },
  "actors": [
    { "id": "q", "label": "Your query", "icon": "user" },
    { "id": "e", "label": "The engine", "icon": "log" },
    { "id": "d", "label": "The file: pages on disk", "icon": "database" }
  ],
  "steps": [
    { "title": "You ask for one row.", "text": "ScoreID = 4.", "from": "q", "to": "e", "label": "one row", "count": 0 },
    { "title": "The engine knows the row is on page 7.", "text": "How it knows is the next lesson.", "focus": "e",
      "status": { "e": { "text": "row 4 → page 7", "tone": "info" } } },
    { "title": "It reads page 7. All of it.", "text": "8 KB, with all the rows that are on the page.", "from": "d", "to": "e", "label": "page 7 · 8 KB", "count": 1,
      "status": { "d": { "text": "1 page read", "tone": "ok" } } },
    { "title": "It takes your row out of the page.", "text": "The other rows on the page were read too. They are not sent.", "from": "e", "to": "q", "label": "1 row" }
  ]
}
```

So the cost of a query is not the number of rows. It is the **number of
pages read**.

| Query does | Pages read (table of 10,000 pages) |
|---|---|
| A **scan**: read all the rows | 10,000 |
| A **seek**: go to the row | 3 or 4 |

That is the seek and the scan from
[Why an index](/learn/indexes/why-an-index), now counted in the
unit that the engine uses.

## Wide rows, narrow entries

How many rows go on one page? It depends on how wide the row is.

![Left: a page of the table. Each row has all the columns, so only 4 go on the page. Right: a page of an index on PupilID. Each entry has only the key and where the row is, so 16 go on the page.](page-2-wide-and-narrow.svg)

A table row has **all the columns**. An index entry has only the **key**
and **where the row is**. So many more entries go on one page.

Lesson 1 said that an index is useful because it is small. Now you can say
it exactly: **the same number of entries, on fewer pages**.

## A table with no order: the heap

If a table has no clustered index, its pages are in no special order. A
new row goes into a page that has room.

> **Heap**: a table with no clustered index. The rows have no sort order.

To find a row in a heap with no index, the engine has only one way: read
all the pages.

## See the pages of your table

You can ask the engine how many pages a table uses. Run this in your
`dp-800` database:

```sql
SELECT index_id, row_count, used_page_count
FROM sys.dm_db_partition_stats
WHERE object_id = OBJECT_ID('SalesLT.Product');
```

You get one line for each index of the table. `used_page_count` is the
number of pages. Compare it with `row_count`: 295 rows are on a small
number of pages.

## Key takeaways

- The database file is cut into **pages** of **8 KB**. Tables and indexes
  are stored in pages.
- A page has a **header** (96 bytes, with the links to the next page and
  the page before), the **rows**, **free space**, and the **row offsets**.
- The engine reads and writes **full pages**. Never one row by itself.
- The cost of a query is the **number of pages read**.
- Wide rows: few on a page. Narrow index entries: many on a page. That is
  why an index is small.
- A **heap** is a table with no clustered index. Its rows are in no order.
