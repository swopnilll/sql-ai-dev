---
title: "Fragmentation and fill factor"
lede: An index is stored in pages. When a full page gets a new row, it splits, and the pages go out of order. This lesson shows the problem, the free space that prevents it, and the two commands that repair it.
quiz:
  - q: "What is a page split?"
    options:
      - The engine deletes a page that is empty
      - A new row must go into a full page, so the engine moves some of its rows to a new page
      - The engine makes a copy of the index
    answer: 1
    why: The new row has a fixed place in the sort order. If that page is full, the engine makes room by moving rows to a new page.
  - q: "What is fragmentation?"
    options:
      - The order of the pages on disk is not the order of the index
      - The index has too many columns
      - The table has no clustered index
    answer: 0
    why: After page splits, to read the index in order the engine must jump between pages. Page 1, then page 3, then page 2.
  - q: "What does FILLFACTOR = 70 do?"
    options:
      - It deletes 30% of the rows
      - It fills each leaf page to 70% and leaves 30% free for new rows
      - It lets the index use 70% of the disk
    answer: 1
    why: Fill factor is the percentage of each page that is filled when the index is created or rebuilt.
  - q: "What is the cost of a low fill factor?"
    options:
      - The index has more pages, so it is larger and reads touch more pages
      - Inserts become slower
      - The index cannot be rebuilt
    answer: 0
    why: Half-full pages need two times the pages for the same rows. Free space helps inserts and costs reads.
  - q: "Which is always an online operation?"
    options:
      - ALTER INDEX ... REBUILD
      - ALTER INDEX ... REORGANIZE
      - CREATE INDEX ... WITH (DROP_EXISTING = ON)
    answer: 1
    why: REORGANIZE is always online. REBUILD is offline unless you add WITH (ONLINE = ON).
  - q: "An index is a little fragmented. Which command does Microsoft recommend first?"
    options:
      - DROP INDEX, then CREATE INDEX
      - ALTER INDEX ... REBUILD
      - ALTER INDEX ... REORGANIZE
    answer: 2
    why: REORGANIZE uses fewer resources and is always online. Use REBUILD when you have a reason, for example heavy fragmentation.
  - q: "You want to change the fill factor of an index and keep its name. Which option?"
    options:
      - "CREATE INDEX ... WITH (DROP_EXISTING = ON, FILLFACTOR = 50)"
      - "ALTER INDEX ... REORGANIZE WITH (FILLFACTOR = 50)"
      - "CREATE INDEX ... WITH (PAD_INDEX = ON)"
    answer: 0
    why: DROP_EXISTING = ON replaces the index with a new definition under the same name. REORGANIZE cannot set a fill factor.
---

# Fragmentation and Fill Factor

In [Create an index](/learn/indexes/create-an-index) you made an
index with one statement. The index was in good order on that day.

Then people insert rows. This lesson is about what the inserts do to the
index.

## What you know already

From [the pages lesson](/learn/indexes/pages) and
[Inside an index](/learn/indexes/inside-an-index):

- The entries of an index are on **leaf pages**, in sorted order.
- Each leaf page has a link to the next page and to the page before.
- A page has a fixed size. When it has no free space, it is **full**.

The engine built those pages in good order on the day of the
`CREATE INDEX`. As before, a page here has room for **4 names**.

## The problem: a page split

The index is sorted. So a new row cannot go where there is room. It must
go **in its place**. Angela goes between Alice and Bob.

![Before: page 1 and page 2 are full. After Angela is inserted, page 1 splits. Charlie and Daisy move to a new page 3. The read order is now page 1, page 3, page 2.](frag-1-page-split.svg)

Press play.

```flow
{
  "title": "Animation: one insert, one page split",
  "actors": [
    { "id": "n", "label": "New row: Angela", "icon": "user" },
    { "id": "p1", "label": "Page 1", "icon": "log" },
    { "id": "p3", "label": "Page 3 (new)", "icon": "log" },
    { "id": "p2", "label": "Page 2", "icon": "log" }
  ],
  "steps": [
    { "title": "The index has two pages. The two of them are full.", "text": "Page 1: Alice, Bob, Charlie, Daisy. Page 2: Ethan, Fiona, Gita, Hugo.", "focus": "p1",
      "status": { "p1": { "text": "4 of 4 · full", "tone": "warn" }, "p2": { "text": "4 of 4 · full", "tone": "warn" } } },
    { "title": "Angela must go between Alice and Bob.", "text": "That place is in page 1. Page 1 has no room.", "from": "n", "to": "p1", "label": "insert",
      "status": { "p1": { "text": "no room", "tone": "bad" } } },
    { "title": "The engine makes a new page and moves half the rows.", "text": "Charlie and Daisy go to page 3. This is the page split.", "from": "p1", "to": "p3", "label": "Charlie, Daisy",
      "status": { "p1": { "text": "2 of 4", "tone": "info" }, "p3": { "text": "2 of 4", "tone": "info" } } },
    { "title": "Now Angela goes into page 1.", "from": "n", "to": "p1", "label": "Angela",
      "status": { "p1": { "text": "3 of 4", "tone": "ok" } } },
    { "title": "The read order is page 1, page 3, page 2.", "text": "The pages are not in order on disk. The index is fragmented.", "from": "p3", "to": "p2", "label": "next page",
      "status": { "p3": { "text": "read 2nd", "tone": "warn" }, "p2": { "text": "read 3rd", "tone": "warn" } } }
  ]
}
```

> **Page split**: a new row must go into a full page, so the engine moves
> some of the rows to a new page.
>
> **Fragmentation**: the order of the pages on disk is not the order of
> the index.

Two things are bad here:

- The **insert was slow**. One new row made the engine move two other
  rows.
- **Reads become slower**. To read the names in order, the engine must
  jump: page 1, page 3, page 2.

One split is nothing. After a million inserts, the index is in pieces.

## Prevent it: the fill factor

The split occurred because page 1 was full. So do not fill the pages.

![Left: FILLFACTOR = 100, two full pages, no room for Angela. Right: FILLFACTOR = 50, four half-full pages, Angela goes into the free space of page 1.](frag-2-fill-factor.svg)

> **Fill factor**: the percentage of each page that the engine fills when
> it creates or rebuilds the index. The remainder stays free for new
> rows.

```sql
CREATE INDEX IX_Pupils_Name
ON school.Pupils (Name)
WITH (FILLFACTOR = 50, PAD_INDEX = ON);
```

| Option | What it does |
|---|---|
| `FILLFACTOR = 50` | Fill each page of the index to 50%. The default is 100 (you can also see it written as 0, which has the same effect). |
| `PAD_INDEX = ON` | Use the same percentage for the upper levels too: the intermediate pages. Without it, the fill factor is for the leaf pages only. |

The options go in `WITH ( ... )`, with a comma between them.

It is a trade, the same as the index itself:

| | High fill factor (100) | Low fill factor (50) |
|---|---|---|
| Pages | Few | Many |
| Reads | Faster | Slower: more pages to read |
| Inserts in the middle | Page splits | No split while there is room |

> [!IMPORTANT]
> The fill factor is applied **only when the index is created or
> rebuilt**. The engine does not keep the pages at 50% after that. As rows
> come in, the pages fill, and then they split again.

> [!TIP]
> If the new rows always go at the **end** of the index, there is nothing
> to prevent. An index on a number that only goes up, or on the date of
> today, gets new rows on the last page. Keep the default of 100.

## Change an index that exists

You cannot run `CREATE INDEX` two times with the same name. To change the
definition and keep the name, add `DROP_EXISTING`:

```sql
CREATE INDEX IX_Pupils_Name
ON school.Pupils (Name)
WITH (DROP_EXISTING = ON, FILLFACTOR = 50, PAD_INDEX = ON);
```

It replaces the old index with the new one in one step.

## Repair it: REBUILD and REORGANIZE

When an index is fragmented, there are two commands. The two of them start
with `ALTER INDEX`.

```sql
ALTER INDEX IX_Pupils_Name ON school.Pupils REBUILD;

ALTER INDEX IX_Pupils_Name ON school.Pupils REORGANIZE;
```

| | `REBUILD` | `REORGANIZE` |
|---|---|---|
| What it does | Makes the index again from the start | Puts the pages that exist back in order |
| Resources | Many | Few |
| Online? | **Offline by default.** Add `WITH (ONLINE = ON)` | **Always online** |
| Can set options | Yes: `FILLFACTOR`, `PAD_INDEX` | No fill factor option |
| Use it for | Heavy fragmentation, or a new fill factor | The usual choice |

**Offline** means: while the command runs, queries cannot use the index.
On a large table, that can be a long time. So for a rebuild on a busy
database:

```sql
ALTER INDEX IX_Pupils_Name ON school.Pupils
REBUILD WITH (ONLINE = ON, FILLFACTOR = 70);
```

> [!IMPORTANT]
> Microsoft recommends **`REORGANIZE` first**. It uses fewer resources and
> it is always online. Use `REBUILD` when you have a reason: the index is
> heavily fragmented, or you must change an option.

## What makes it worse

Angela was one row. Some tables get an Angela with **each** insert,
because of the key they use. That is the next lesson:
[Random keys](/learn/indexes/random-keys).

## Key takeaways

- An index is stored in **pages**. A new row must go in its place in the
  sort order.
- **Page split**: the page is full, so the engine moves rows to a new
  page.
- **Fragmentation**: the order of the pages on disk is not the order of
  the index. Reads must jump.
- **`FILLFACTOR`** leaves free space in each page. Default 100. A lower
  value gives fewer splits and a larger index.
- **`PAD_INDEX = ON`** applies the fill factor to the intermediate pages
  too. Without it, only the leaf pages get free space.
- The fill factor is applied only at **create** and **rebuild**.
- **`DROP_EXISTING = ON`** replaces an index with a new definition under
  the same name.
- **`ALTER INDEX ... REBUILD`**: makes the index again. Offline unless
  `WITH (ONLINE = ON)`. Can set the fill factor.
- **`ALTER INDEX ... REORGANIZE`**: fewer resources, always online. The
  first choice.
