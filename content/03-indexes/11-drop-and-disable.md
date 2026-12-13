---
title: "Drop and disable an index"
lede: An index that no query uses still costs a write on each insert. You can remove it, or you can switch it off for some hours and build it again. This lesson shows the two, and the one trap in each.
quiz:
  - q: "What does DROP INDEX remove?"
    options:
      - The table and the index
      - The index, its definition and its pages. The table stays
      - Only the pages. The definition stays
    answer: 1
    why: After a drop, the database has no record of the index. To get it back, you write the CREATE INDEX statement again.
  - q: "What stays when you disable a nonclustered index?"
    options:
      - The definition. The pages are removed
      - The pages. The definition is removed
      - The two of them
    answer: 0
    why: The engine keeps the name, the columns and the options, so that a rebuild can make the index again.
  - q: "How do you make a disabled index active again?"
    options:
      - ALTER INDEX … ENABLE
      - ALTER INDEX … REBUILD
      - ALTER INDEX … REORGANIZE
    answer: 1
    why: There is no ENABLE. The pages are gone, so the engine must build the index again. REORGANIZE needs pages to work on.
  - q: "You disable the clustered index of a table. What is the effect?"
    options:
      - Queries become slower
      - Nothing. Only nonclustered indexes can be disabled
      - The table cannot be read or written until you rebuild the index
    answer: 2
    why: The clustered index is the table. Disable it and there is no access to the data.
  - q: "Why disable the nonclustered indexes before a very large load of rows?"
    options:
      - The load is not written to the log
      - The engine does not update the indexes for each row. You rebuild them one time at the end
      - It makes the rows smaller
    answer: 1
    why: One build of a sorted index at the end is cheaper than millions of single inserts into it, and the index has no fragmentation.
  - q: "An index was made by a PRIMARY KEY constraint. How do you remove it?"
    options:
      - DROP INDEX
      - ALTER INDEX … DISABLE
      - ALTER TABLE … DROP CONSTRAINT
    answer: 2
    why: The index belongs to the constraint. DROP INDEX fails for it. You drop the constraint, and the index goes with it.
---

# Drop and Disable an Index

You know how to make an index and how to
[repair one](/learn/indexes/fragmentation-and-fill-factor). The last two
operations take an index away: for all time, or for some hours.

Why would you? [Lesson 1](/learn/indexes/why-an-index) gave the reason:
each index makes each `INSERT`, `UPDATE` and `DELETE` slower. An index
that no query uses is only cost.

## Three states

![Three states of a nonclustered index. Active: definition and pages exist, queries use it, writes update it. Disabled: the definition is kept, the pages are removed. Dropped: all is gone. DISABLE goes from active to disabled, REBUILD goes back, DROP removes the index.](drop-1-three-states.svg)

| | Active | Disabled | Dropped |
|---|---|---|---|
| The definition (name, columns, options) | Kept | **Kept** | Gone |
| The pages | There | Removed | Removed |
| Queries use it | Yes | No | No |
| Writes update it | Yes | No | No |

## Drop

```sql
DROP INDEX IX_Scores_PupilID ON school.Scores;
```

The name of the index, then `ON`, then the table. Index names are unique
for each table, not for the database, so the engine needs the two.

After this, the index does not exist. To get it back, you must have the
`CREATE INDEX` statement.

To make a script safe to run two times:

```sql
DROP INDEX IF EXISTS IX_Scores_PupilID ON school.Scores;
```

> [!WARNING]
> `DROP INDEX` does not work for an index that a `PRIMARY KEY` or `UNIQUE`
> constraint made. That index belongs to the constraint. Remove the
> constraint, and the index goes with it:
>
> ```sql
> ALTER TABLE school.Pupils DROP CONSTRAINT UQ_Pupils_Email;
> ```

## Disable

```sql
ALTER INDEX IX_Scores_PupilID ON school.Scores DISABLE;
```

The engine removes the pages of the index and keeps its definition.
Queries do not use it. Writes do not update it.

To make it active again:

```sql
ALTER INDEX IX_Scores_PupilID ON school.Scores REBUILD;
```

> [!IMPORTANT]
> There is no `ENABLE`. The pages are gone, so the engine must build the
> index again from the table: the four steps of
> [Inside an index](/learn/indexes/inside-an-index). That is a
> **`REBUILD`**. `REORGANIZE` does not work here. It puts pages in order,
> and there are no pages.

### What it is for: a very large load

You must put 500 million rows into a table with five nonclustered
indexes.

```flow
{
  "title": "Animation: a large load with the indexes disabled",
  "actors": [
    { "id": "y", "label": "You", "icon": "user" },
    { "id": "t", "label": "The table", "icon": "database" },
    { "id": "i", "label": "5 nonclustered indexes", "icon": "log" }
  ],
  "steps": [
    { "title": "With active indexes, each row is 6 writes.", "text": "The table and the five indexes. And the inserts go into the middle of each index: page splits.", "focus": "i",
      "status": { "i": { "text": "active", "tone": "warn" } } },
    { "title": "1. Disable the nonclustered indexes.", "from": "y", "to": "i", "label": "ALTER INDEX … DISABLE",
      "status": { "i": { "text": "disabled · no pages", "tone": "info" } } },
    { "title": "2. Load the rows.", "text": "Each row is 1 write. The indexes are not touched.", "from": "y", "to": "t", "label": "500 million rows",
      "status": { "t": { "text": "loaded", "tone": "ok" } } },
    { "title": "3. Rebuild the indexes.", "text": "The engine reads the table, sorts, and writes each index one time.", "from": "t", "to": "i", "label": "ALTER INDEX … REBUILD",
      "status": { "i": { "text": "active · no fragmentation", "tone": "ok" } } },
    { "title": "The indexes are new: full pages, in order.", "text": "One sorted build is cheaper than 500 million single inserts.", "focus": "i" }
  ]
}
```

To do all the indexes of a table in one statement, use `ALL`:

```sql
ALTER INDEX ALL ON school.Scores REBUILD;
```

### The trap: the clustered index

> [!WARNING]
> Do not disable the **clustered** index. The clustered index is the
> table. If you disable it, no query can read or write the table until
> you rebuild it, and the nonclustered indexes of the table are disabled
> too.

`ALTER INDEX ALL … DISABLE` includes the clustered index. For a load,
disable the nonclustered indexes by name.

A disabled index also stops its rule. A disabled **unique** index does
not check for duplicates. If duplicates come in during the load, the
rebuild fails.

## Drop or disable?

| You want to | Use |
|---|---|
| Remove an index that no query uses | `DROP INDEX` |
| Switch the index off for a load, and have it back after | `DISABLE`, then `REBUILD` |
| See if the application is slower without an index, before you remove it | `DISABLE`. The definition stays, so the way back is one statement. |

## Key takeaways

- **`DROP INDEX name ON table`** removes the index: definition and
  pages.
- An index from a `PRIMARY KEY` or `UNIQUE` constraint is removed with
  **`ALTER TABLE … DROP CONSTRAINT`**.
- **`ALTER INDEX name ON table DISABLE`** removes the pages and keeps
  the definition. Queries do not use the index and writes do not update
  it.
- There is **no `ENABLE`**. A disabled index becomes active with
  **`REBUILD`**.
- Disable the nonclustered indexes before a very large load and rebuild
  them after: one build, no fragmentation.
- **Do not disable the clustered index.** The table cannot be used until
  it is rebuilt.
- A disabled unique index does not check for duplicates.
