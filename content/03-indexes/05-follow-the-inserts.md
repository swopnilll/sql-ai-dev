---
title: "Follow the inserts: a table with a primary key"
lede: Take one small table with a primary key and put 100 rows in it, one at a time. You see where each row goes, when a new page appears, and how the index grows on top. Nothing here is syntax to learn. It is what the engine does.
quiz:
  - q: "A table has a PRIMARY KEY on Id, and foreign keys on ProductId and UserId. You created no index. How many indexes does the table have?"
    options:
      - None
      - One, on Id
      - Three, one for each key
    answer: 1
    why: The primary key gives a clustered index. A foreign key does NOT create an index in SQL Server.
  - q: "What is a clustered index?"
    options:
      - A copy of the table, sorted
      - The table itself. Its leaf pages are the rows, kept in key order
      - A list of the foreign keys
    answer: 1
    why: There is no second copy. The clustered index is the structure that holds the rows.
  - q: "The keys are 1, 2, 3 … in ascending order. Where does row 98 go?"
    options:
      - Into the last page
      - Into a random page that has room
      - Into the root page
    answer: 0
    why: The rows are kept in key order. 98 is larger than all the keys in the table, so its place is at the end.
  - q: "The last page is full and a new row with the largest key comes in. What does the engine do?"
    options:
      - It moves half the rows of the last page to a new page
      - It rejects the insert
      - It adds a new page at the end and puts the row there
    answer: 2
    why: With an ascending key there is nothing to move. The engine adds a page, links it, and adds one entry in the level above.
  - q: "A table has only 5 rows. How many pages does its clustered index need?"
    options:
      - One. The page is the root and the leaf at the same time
      - Three. A root, an intermediate page and a leaf page
      - None. Small tables have no pages
    answer: 0
    why: The tree grows only when it must. Levels are added as the table grows.
  - q: "Who decides when a new page or a new level is added?"
    options:
      - You, with CREATE PAGE
      - The engine
      - The application
    answer: 1
    why: There is no statement for pages. The engine adds them when a row has no room.
---

# Follow the Inserts: a Table With a Primary Key

In [Inside an index](/learn/indexes/inside-an-index) the engine
built an index on a table that was full already. Now the other direction:
an **empty** table, and the rows come in one at a time.

## The table

```sql
CREATE TABLE Orders
(
    Id        UNIQUEIDENTIFIER PRIMARY KEY,
    OrderCode VARCHAR(100),
    ProductId INT,   -- foreign key to Products
    UserId    INT    -- foreign key to Users
);
```

Before the first insert, one question: **which indexes does this table
have?** You created none.

| Column | Index? | Why |
|---|---|---|
| `Id` | **Yes** | It is the primary key. The engine makes an index for it. |
| `OrderCode` | No | |
| `ProductId` | No | |
| `UserId` | No | |

> [!IMPORTANT]
> A **foreign key does not create an index** in SQL Server. Only the
> primary key (and a `UNIQUE` constraint) does. If you join on `UserId`,
> the index is yours to create.

## The index for the primary key is the table

The index that the primary key makes is a special kind. It is not a list
next to the table.

> **Clustered index**: the table itself. Its leaf pages hold the **full
> rows**, and the rows are kept in the order of the key.

In the last lesson, the leaf pages had a name and a pointer to the row.
Here the leaf pages have the row. There is no "go to the table" step,
because this **is** the table.

> [!NOTE]
> To keep this lesson simple, the Ids are 1, 2, 3 … in ascending order.
> A `UNIQUEIDENTIFIER` from an application is usually **not** in order.
> What that does is a separate lesson:
> [Random keys](/learn/indexes/random-keys).

## The first row

```sql
INSERT INTO Orders VALUES ('…0001', 'ORD-001', 10, 100);
```

The table has one page. Call it page 100.

| Step | What the engine does |
|---|---|
| 1 | Finds the page where this key belongs. There is only one. |
| 2 | Writes the row into the free space of the page. |
| 3 | Adds an entry to the row offsets of the page: where the row starts. |

One row, one page changed.

## Rows 2 to 100

Say that a page has room for **10 orders**. (A real page holds more. It
depends on how wide the row is.)

Press play.

```flow
{
  "title": "Animation: 100 inserts with an ascending key",
  "counter": { "label": "Pages of the table", "expected": 10 },
  "actors": [
    { "id": "n", "label": "INSERT", "icon": "user" },
    { "id": "e", "label": "The engine", "icon": "log" },
    { "id": "l", "label": "The last page", "icon": "database" }
  ],
  "steps": [
    { "title": "Order 1 goes into page 100.", "from": "n", "to": "l", "label": "order 1", "count": 1,
      "status": { "l": { "text": "page 100 · 1 of 10", "tone": "info" } } },
    { "title": "Orders 2 to 10 go into the same page.", "text": "Each one is larger than the one before, so it goes after it.", "from": "n", "to": "l", "label": "orders 2–10", "count": 1,
      "status": { "l": { "text": "page 100 · full", "tone": "warn" } } },
    { "title": "Order 11. Page 100 has no room.", "text": "11 is larger than all the keys. Its place is after the last row.", "from": "n", "to": "e", "label": "order 11",
      "status": { "e": { "text": "no room at the end", "tone": "warn" } } },
    { "title": "The engine adds page 101 and links it to page 100.", "text": "No row of page 100 moves. Order 11 is the first row of the new page.", "from": "e", "to": "l", "label": "new page", "count": 2,
      "status": { "l": { "text": "page 101 · 1 of 10", "tone": "ok" }, "e": { "text": "100 ⇄ 101", "tone": "ok" } } },
    { "title": "The same thing, each 10 orders.", "text": "Fill the last page. Add a page. Fill it.", "from": "n", "to": "l", "label": "orders 12–97", "count": 10,
      "status": { "l": { "text": "page 109 · 7 of 10", "tone": "info" } } },
    { "title": "After 97 orders: 10 pages, 9 of them full.", "text": "Only the last page changed with each insert.", "focus": "l",
      "status": { "l": { "text": "page 109 · 7 of 10", "tone": "ok" } } }
  ]
}
```

![Ten pages, 100 to 109. Pages 100 to 108 are full with 10 orders each. Page 109 has orders 91 to 97 and three free places. Order 98 goes there.](insert-1-pages-fill.svg)

Look at what did **not** occur:

- No row moved to a different page.
- No page other than the last one changed.
- The pages are in order: 100, 101, 102 …

This is the best case for a table. Keep it in mind. The lesson on random
keys shows the opposite.

## The tree grows on top

Ten pages. To find order 57, which page? You know the answer from the
last lesson: the engine needs pages **above** the leaf pages.

![Three stages. With 10 orders: one page, which is root and leaf. With 20 orders: a root page above two leaf pages. With many orders: a root, an intermediate level, and the leaf pages.](insert-2-tree-grows.svg)

| The table has | The index is |
|---|---|
| 1 page | That one page. It is the root and the leaf. |
| 2 pages or more | A **root** above the leaf pages, with one entry for each leaf page. |
| So many pages that the root is full | A root, an **intermediate level**, and the leaf pages. |

So an insert that adds a page does one thing more: it adds **one entry**
in the level above, for the new page.

You do none of this. There is no statement to make a page or a level. The
engine adds them when a row has no room.

## Key takeaways

- A `PRIMARY KEY` makes a **clustered index** by default. A **foreign key
  makes no index**.
- The clustered index **is the table**: its leaf pages hold the full
  rows, in key order.
- An insert: find the page for the key, write the row in the free space,
  update the row offsets.
- With an **ascending key**, each new row goes to the **last page**. When
  that page is full, the engine adds a page at the end. No row moves.
- The tree grows from the bottom: one page, then a root, then an
  intermediate level.
- The engine adds pages and levels. You do not.
