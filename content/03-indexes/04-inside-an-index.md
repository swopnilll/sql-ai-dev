---
title: "Inside an index: what the engine builds"
lede: When you create an index, the engine reads the table, sorts a copy of one column, writes it into new pages, and puts a small tree of pages on top. This lesson shows each step, before you write the statement.
quiz:
  - q: "What is the first thing the engine does when you create an index on a table?"
    options:
      - It deletes the table
      - It reads all the rows of the table
      - It asks you for the sort order of each row
    answer: 1
    why: The engine needs the value of the key column of each row. So it reads the full table one time. On a large table, this takes time.
  - q: "What is on the leaf pages of an index?"
    options:
      - One entry for each row of the table, in sorted order
      - Only the first and the last value
      - The SQL of the queries that use the index
    answer: 0
    why: The leaf level is the full sorted list. The levels above it are only there to find the correct leaf page quickly.
  - q: "What is the root of an index?"
    options:
      - The first leaf page
      - The table that the index is for
      - The one page at the top, where each seek starts
    answer: 2
    why: An index has one root page. It says which page of the next level to read.
  - q: "An index has 3 levels. How many index pages does a seek for one value read?"
    options:
      - 3
      - All the leaf pages
      - It depends on the number of rows in the result
    answer: 0
    why: One page for each level. Root, intermediate, leaf.
  - q: "A table grows from 1 million rows to 100 million rows. What happens to a seek?"
    options:
      - It is 100 times slower
      - It reads perhaps one more page, because the index gets one more level
      - It becomes a scan
    answer: 1
    why: Each page of an upper level points to hundreds of pages below it. One more level holds hundreds of times more rows.
  - q: "Why are the leaf pages linked to each other?"
    options:
      - So that the engine can read a range in order, from one leaf page to the next
      - So that the index can be deleted
      - They are not linked
    answer: 0
    why: For Name BETWEEN 'D' AND 'G', the engine seeks to D and then follows the links. It does not go back to the root.
  - q: "The index on Name gives the engine the entry for Kofi. The query also wants the Email column. What does the engine do?"
    options:
      - It reads the Email from the index
      - It goes from the entry to the table to get the row
      - It scans the table
    answer: 1
    why: The index entry has only the key and a pointer. The other columns are in the table, so there is one more step.
---

# Inside an Index: What the Engine Builds

In [the pages lesson](/learn/indexes/pages) you saw that all the
data is in pages of 8 KB, and that the cost of a query is the number of
pages it reads.

Now the question: you run `CREATE INDEX`. **What does the engine do?**

The example is an index on the `Name` column of `school.Pupils`. To keep
the pictures small, the table has 16 pupils and a page has room for 4
names.

## The engine does four things

Press play.

```flow
{
  "title": "Animation: what CREATE INDEX does",
  "actors": [
    { "id": "t", "label": "The table: Pupils", "icon": "database" },
    { "id": "s", "label": "The engine: sort", "icon": "log" },
    { "id": "l", "label": "New pages: leaf level", "icon": "log" },
    { "id": "u", "label": "New pages: upper levels", "icon": "log" }
  ],
  "steps": [
    { "title": "1. The engine reads all the rows of the table.", "text": "It is a scan. There is no other way to see each name.", "focus": "t",
      "status": { "t": { "text": "16 rows read", "tone": "info" } } },
    { "title": "2. From each row it takes two things.", "text": "The name, and where the row is. The other columns stay in the table.", "from": "t", "to": "s", "label": "name + where the row is",
      "status": { "s": { "text": "16 entries, not sorted", "tone": "warn" } } },
    { "title": "3. It sorts the entries by name.", "text": "Alice, Bob, Charlie … Pia.", "focus": "s",
      "status": { "s": { "text": "16 entries, sorted", "tone": "ok" } } },
    { "title": "4. It writes the sorted entries into new pages.", "text": "4 names for each page. Each page gets a link to the next page and the page before. This is the leaf level.", "from": "s", "to": "l", "label": "4 pages",
      "status": { "l": { "text": "4 leaf pages, linked", "tone": "ok" } } },
    { "title": "5. It builds a level above the leaf pages.", "text": "One entry for each leaf page: the first name on the page, and the page. Then a level above that, until there is only one page: the root.", "from": "l", "to": "u", "label": "first name of each page",
      "status": { "u": { "text": "2 pages + 1 root", "tone": "ok" } } },
    { "title": "The table did not change.", "text": "The index is 7 new pages next to the table. From now on, each INSERT, UPDATE and DELETE must also change these pages.", "focus": "t",
      "status": { "t": { "text": "not changed", "tone": "ok" } } }
  ]
}
```

| Step | What the engine does |
|---|---|
| 1. **Read** | Scans the table to get the key value of each row. |
| 2. **Copy** | Takes the key and where the row is. Not the other columns. |
| 3. **Sort** | Puts the entries in the order of the key. |
| 4. **Write** | Puts the sorted entries into new pages, and builds the levels above them. |

> [!NOTE]
> Steps 1 and 3 are the reason why `CREATE INDEX` on a large table takes
> time. The engine must read all the table and sort all the values.

## What it builds: a tree of pages

![The index on Name as a tree of pages. The root at the top points to page A and page B. Page B points to leaf 3 and leaf 4. The four leaf pages hold all 16 names in sorted order and are linked. The path to Kofi is marked: root, page B, leaf 3.](tree-1-three-levels.svg)

Read the picture from the bottom to the top.

> **Leaf level**: the pages at the bottom. They hold **one entry for each
> row**, in sorted order. The pages are linked in the two directions.

The leaf level is the "small sorted list" of lesson 1. It is the index.

But there is a problem. With 1 million entries, the leaf level is
thousands of pages. To find Kofi, which leaf page do you read? You need an
index **for the index**.

> **Intermediate level**: pages that say which leaf page has which range
> of values.
>
> **Root**: the one page at the top. Each seek starts here.

It is the same idea two times. The upper levels are a small list about
the leaf pages, as the leaf pages are a small list about the table.

This structure has a name: a **B-tree**. In the documentation you see also
"rowstore index". For now, the words are the same thing.

## A seek, page by page

Find Kofi.

| Page read | What it says | The engine goes to |
|---|---|---|
| **Root** | From Alice: page A. From Ivan: page B. | Page B. Kofi is after Ivan. |
| **Page B** | From Ivan: leaf 3. From Maya: leaf 4. | Leaf 3. Kofi is before Maya. |
| **Leaf 3** | Ivan, Jana, **Kofi**, Lena. | Found. |

**3 pages read.** The other 4 pages of the index were not read.

Now the important part. In a real index, a page of an upper level does not
point to 2 pages. It points to **hundreds**.

| Levels | Rows the index can hold (500 entries for each page) |
|---|---|
| 1 | 500 |
| 2 | 250,000 |
| 3 | 125,000,000 |
| 4 | 62,500,000,000 |

A table of 100 million rows: a seek reads **3 pages**. That is why the
cost of a seek does not depend on the size of the table.

## A range: follow the links

`WHERE Name BETWEEN 'D' AND 'G'`.

The engine seeks to the first name from D: Daisy, on leaf 1. Then it does
not go back to the root. It reads on, and at the end of leaf 1 it follows
the **link** to leaf 2: Ethan, Fiona, Gita. Stop.

This is the "one small block" of
[the SARGable lesson](/learn/indexes/sargable). In pages: one
seek to the start of the block, then the next leaf page, and the next.

It is also why the order of the pages is important. If leaf 2 is far from
leaf 1 on the disk, to follow the link is slower. The lesson on
fragmentation is about this.

## From the entry to the row

The leaf entry for Kofi has two things: the name, and **where the row
is**.

If the query wants only the name, the engine has it. If the query wants
the `Email` too, the index does not have it. The engine must go to the
table and read the page that has the row.

```flow
{
  "title": "Animation: SELECT Name, Email ... WHERE Name = 'Kofi'",
  "counter": { "label": "Pages read", "expected": 4 },
  "actors": [
    { "id": "q", "label": "Your query", "icon": "user" },
    { "id": "i", "label": "The index on Name", "icon": "log" },
    { "id": "t", "label": "The table", "icon": "database" }
  ],
  "steps": [
    { "title": "The engine reads the root.", "from": "q", "to": "i", "label": "where is Kofi?", "count": 1,
      "status": { "i": { "text": "root → page B", "tone": "info" } } },
    { "title": "It reads page B.", "focus": "i", "count": 2,
      "status": { "i": { "text": "page B → leaf 3", "tone": "info" } } },
    { "title": "It reads leaf 3 and finds the entry.", "text": "The entry says: Kofi, and where the row is.", "focus": "i", "count": 3,
      "status": { "i": { "text": "Kofi → the row", "tone": "ok" } } },
    { "title": "The Email is not in the index.", "text": "So the engine goes to the table and reads the page with the row.", "from": "i", "to": "t", "label": "get the row", "count": 4,
      "status": { "t": { "text": "1 page read", "tone": "ok" } } },
    { "title": "4 pages. A scan of the table reads all of its pages.", "from": "t", "to": "q", "label": "Kofi, email" }
  ]
}
```

That last step has a name, the **lookup**. It is cheap for one row and
expensive for many rows.
[Covering index](/learn/indexes/covering-index) shows how to remove it.

## Key takeaways

- `CREATE INDEX` makes the engine **read** the table, **copy** the key
  and where each row is, **sort** the entries, and **write** them into new
  pages.
- The table does not change. The index is extra pages that must stay
  correct with each write.
- The **leaf level** has one entry for each row, sorted, with the pages
  linked in the two directions.
- The **intermediate level** and the **root** say which page of the next
  level to read. The structure is a **B-tree**.
- A **seek** reads one page for each level: usually 3 or 4, also for a
  very large table.
- A **range** is one seek, then the links from leaf page to leaf page.
- If the query needs a column that is not in the index, the engine does a
  **lookup**: it goes to the table for the row.
