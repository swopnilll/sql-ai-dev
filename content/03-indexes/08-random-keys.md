---
title: "Random keys: the UUID problem"
lede: A clustered index keeps the rows in key order. If the key is a random UUID, each new row goes into the middle of the table, into a page that is full. This lesson shows the cost and the three ways out.
quiz:
  - q: "The clustered key is a random UUID. Where does a new row go?"
    options:
      - Into the last page
      - Into the page where its value belongs, which can be anywhere in the table
      - Into a new page each time
    answer: 1
    why: The rows are kept in key order. A random value has a random place in that order.
  - q: "Why does a random clustered key cause page splits?"
    options:
      - UUIDs are too long for a page
      - The new row must go into a page in the middle, and that page is often full
      - The engine sorts the table again after each insert
    answer: 1
    why: An ascending key adds a page at the end. A random key must make room inside a full page, so the page splits.
  - q: "Which function gives UUIDs that go up, so that new rows go to the end?"
    options:
      - NEWID()
      - NEWSEQUENTIALID()
      - UUID()
    answer: 1
    why: NEWID() is random. NEWSEQUENTIALID() gives a value larger than the one before. It can be used only in a DEFAULT constraint.
  - q: "You must keep a random UUID as the primary key. How do you stop it from deciding the order of the rows?"
    options:
      - Make the primary key NONCLUSTERED, and put the clustered index on an ascending column
      - Add a foreign key
      - Use FILLFACTOR = 100
    answer: 0
    why: A primary key does not have to be the clustered index. PRIMARY KEY NONCLUSTERED keeps the rule (no two same values) without sorting the table by it.
  - q: "Why does a wide clustered key make all the nonclustered indexes of the table larger?"
    options:
      - It does not
      - Each nonclustered index entry holds the clustered key as its pointer to the row
      - Nonclustered indexes copy all the columns
    answer: 1
    why: The pointer in a nonclustered index is the clustered key. A 16-byte key is in each entry of each index. An INT is 4 bytes.
  - q: "You cannot change the random key. Which option makes the page splits less frequent?"
    options:
      - A lower fill factor, with regular index maintenance
      - ONLINE = ON
      - DROP_EXISTING = ON
    answer: 0
    why: Free space in each page lets new rows go in without a split, until the space is used. Then you rebuild. It is a mitigation, not a cure.
---

# Random Keys: the UUID Problem

You have the two parts of this lesson already:

- In [Follow the inserts](/learn/indexes/follow-the-inserts), the
  keys went up: 1, 2, 3. Each new row went to the **last page**.
- In [Fragmentation](/learn/indexes/fragmentation-and-fill-factor),
  Angela had to go **into the middle**, into a full page. The page split.

Now put them together. The `Orders` table has this key:

```sql
Id UNIQUEIDENTIFIER PRIMARY KEY
```

What if the application makes a **random** UUID for each order?

## Each insert is an Angela

The clustered index keeps the rows in the order of `Id`. A random `Id`
has a random place in that order.

| Insert | Id starts with | Its place |
|---|---|---|
| 1st | `F820…` | Near the end |
| 2nd | `12AB…` | Near the start |
| 3rd | `A010…` | In the middle |

![Left: with an ascending key, the three new rows all go to the last page. Right: with a random key, the three new rows go to three different pages. Each of those pages is full, so it splits.](guid-1-ascending-or-random.svg)

Press play.

```flow
{
  "title": "Animation: three inserts with a random key",
  "counter": { "label": "Page splits", "expected": 0 },
  "actors": [
    { "id": "n", "label": "INSERT, random Id", "icon": "user" },
    { "id": "a", "label": "Page: Ids 0–2", "icon": "database" },
    { "id": "b", "label": "Page: Ids 9–B", "icon": "database" },
    { "id": "c", "label": "Page: Ids C–F", "icon": "database" }
  ],
  "steps": [
    { "title": "The table has full pages. The rows are in Id order.", "focus": "a", "count": 0,
      "status": { "a": { "text": "full", "tone": "warn" }, "b": { "text": "full", "tone": "warn" }, "c": { "text": "full", "tone": "warn" } } },
    { "title": "Id F820… belongs in the last page.", "text": "The page is full. It splits: half its rows go to a new page.", "from": "n", "to": "c", "label": "F820…", "count": 1,
      "status": { "c": { "text": "split · half full", "tone": "bad" } } },
    { "title": "Id 12AB… belongs in the first page.", "text": "A different page, at the other end of the table. It is full too. It splits.", "from": "n", "to": "a", "label": "12AB…", "count": 2,
      "status": { "a": { "text": "split · half full", "tone": "bad" } } },
    { "title": "Id A010… belongs in the middle.", "text": "A third page. A third split.", "from": "n", "to": "b", "label": "A010…", "count": 3,
      "status": { "b": { "text": "split · half full", "tone": "bad" } } },
    { "title": "Three inserts, three splits, three new pages.", "text": "With an ascending key: no split, and only the last page changed.", "focus": "n",
      "status": { "n": { "text": "3 rows · 3 splits", "tone": "warn" } } }
  ]
}
```

## What it costs

| Cost | Why |
|---|---|
| **Slower inserts** | A split moves about half the rows of a page. One insert becomes many writes. |
| **Fragmentation** | New pages are added out of order. A range read must jump. |
| **Half-empty pages** | After a split, two pages hold the rows of one. The table uses more pages, so each scan reads more. |
| **More pages in memory** | Each insert touches a different page. With an ascending key, it is always the same last page. |

There is one more cost, and it is not about the order.

A `UNIQUEIDENTIFIER` is **16 bytes**. An `INT` is 4. You saw in
[Create an index](/learn/indexes/create-an-index) that the
pointer in a nonclustered index **is the clustered key**. So those 16
bytes are in each entry of each nonclustered index of the table.

## Three ways out

### 1. Use a key that goes up

```sql
Id INT IDENTITY(1, 1) PRIMARY KEY
```

`IDENTITY` gives 1, 2, 3 … The engine makes the number. Small, and always
at the end. Use `BIGINT` if you need more than 2 thousand million rows.

### 2. Keep the UUID, but make it sequential

```sql
Id UNIQUEIDENTIFIER NOT NULL
   DEFAULT NEWSEQUENTIALID() PRIMARY KEY
```

| Function | The values |
|---|---|
| `NEWID()` | Random |
| `NEWSEQUENTIALID()` | Each one larger than the one before |

`NEWSEQUENTIALID()` can be used only as a `DEFAULT`. The database makes
the value, not the application.

### 3. Keep the random UUID, but do not cluster on it

A primary key does not have to be the clustered index.

```sql
CREATE TABLE Orders
(
    Id        UNIQUEIDENTIFIER NOT NULL PRIMARY KEY NONCLUSTERED,
    CreatedAt DATETIME2 NOT NULL,
    OrderCode VARCHAR(100),
    ProductId INT,
    UserId    INT
);

CREATE CLUSTERED INDEX IX_Orders_CreatedAt ON Orders (CreatedAt);
```

Now the rows are in the order of `CreatedAt`, which goes up. The UUID is
still the primary key, in a nonclustered index. That index still gets
random inserts, but its entries are narrow, so the cost is much lower.

The next lesson,
[Two identifiers](/learn/indexes/two-identifiers), shows this as a
full design: a small Id inside the database, and the UUID for the world
outside.

> [!TIP]
> If you can change nothing, a lower
> [fill factor](/learn/indexes/fragmentation-and-fill-factor)
> with regular maintenance makes the splits less frequent. It does not
> remove the cause.

> [!NOTE]
> A UUID that your application makes "in time order" (version 7) is not
> automatically in order for SQL Server. The engine compares the bytes of
> a `UNIQUEIDENTIFIER` in its own sequence, and it starts with the last
> group. Test before you rely on it.

## Key takeaways

- A clustered index keeps the rows in key order. The **key decides where
  each new row goes**.
- An **ascending** key: the last page. A **random** key: a page somewhere
  in the middle, which is often full.
- A random clustered key causes **page splits**, **fragmentation**,
  **half-empty pages** and slower inserts.
- A wide clustered key (16 bytes) is copied into **each nonclustered
  index**, because it is the pointer to the row.
- Way out 1: `INT` or `BIGINT` with **`IDENTITY`**.
- Way out 2: **`NEWSEQUENTIALID()`** as the `DEFAULT`. `NEWID()` is the
  random one.
- Way out 3: **`PRIMARY KEY NONCLUSTERED`**, and the clustered index on a
  column that goes up.
- A lower fill factor only makes the problem smaller.
