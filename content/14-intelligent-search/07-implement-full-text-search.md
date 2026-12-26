---
title: "Implement full-text search"
lede: Before a full-text query can run, the database needs two objects. A catalog, and an index in it. This lesson is about those two statements and the option that keeps the index up to date. The exam asks for the correct order, the rules of the key index, and the change tracking setting for a need.
quiz:
  - q: "Which object do you make first?"
    options:
      - "A full-text catalog"
      - "A full-text index"
      - "A vector index"
    answer: 0
    why: "The catalog is the container. The index goes in it."
  - q: "How many full-text indexes can one table have?"
    options:
      - "One"
      - "One for each text column"
      - "No limit"
    answer: 0
    why: "One for each table. It can cover many columns."
  - q: "Which index can be the KEY INDEX?"
    options:
      - "A unique index on one column that is NOT NULL"
      - "A unique index on two columns"
      - "A nonunique index on a text column"
    answer: 0
    why: "Unique, single-column, not nullable. An integer key is recommended."
  - q: "What is the default of CHANGE_TRACKING?"
    options:
      - "AUTO"
      - "MANUAL"
      - "OFF"
    answer: 0
    why: "Changes of the data go in to the index automatically."
  - q: "What does LANGUAGE 1033 on a column select?"
    options:
      - "The word breaker and the stemmer for English"
      - "The collation of the column"
      - "The data type"
    answer: 0
    why: "The LCID tells full-text search how to divide the text in to words and how to find word forms."
  - q: "With CHANGE_TRACKING = MANUAL, which statement puts the tracked changes in the index?"
    options:
      - "ALTER FULLTEXT INDEX ON dbo.Reviews START UPDATE POPULATION;"
      - "ALTER FULLTEXT CATALOG catReviews REBUILD;"
      - "UPDATE STATISTICS dbo.Reviews;"
    answer: 0
    why: "START UPDATE POPULATION processes the changes that were tracked."
---

# Implement Full-Text Search

## 1. Two objects

On **Azure SQL Database**, full-text search is there. On SQL Server
(on-premises or in a virtual machine), the **Full-Text Search
component** must be installed first.

```check
{
  "tag": "Predict",
  "q": "The table dbo.Reviews has 100,000 reviews. A full-text index stores, for each word, the rows that have that word. When a customer writes a new review, what must happen for the search to find it?",
  "options": [
    "Nothing. An index is fixed after it is made",
    "The words of the new row must go in to the index. Automatically, or when someone runs a command",
    "The table must be made again"
  ],
  "answer": 1,
  "hints": ["Then the search gets older each day.", null, "That is not necessary for one new row."],
  "why": "An index of words is a copy of the data in a different form. It must follow the data. How and when is a setting: change tracking."
}
```

![An animated picture. Step 1: a full-text catalog is the container. Step 2: a full-text index in the catalog, on the text column of the table, one for each table. Step 3: a word breaker and a stemmer for the language divide the text in to words, and the index stores the rows for each word. Step 4: the key index, a unique single-column index, tells which row each word comes from.](search-10-fulltext-parts.svg)

## 2. The catalog

```sql
CREATE FULLTEXT CATALOG catReviews
WITH ACCENT_SENSITIVITY = ON
AS DEFAULT;
```

| Part | Meaning |
|---|---|
| `FULLTEXT` | **One word**, in all these statements |
| `ACCENT_SENSITIVITY` | `ON`: "café" and "cafe" are different words. `OFF`: they are the same |
| `AS DEFAULT` | A new full-text index uses this catalog when you name no catalog |
| `AUTHORIZATION owner` | Optional: the owner of the catalog |

To manage it:

| Statement | Effect |
|---|---|
| `ALTER FULLTEXT CATALOG c REBUILD` | Deletes the catalog and makes it again. Use it to change `ACCENT_SENSITIVITY` |
| `ALTER FULLTEXT CATALOG c REORGANIZE` | Optimizes the catalog. Useful when the data changes frequently |
| `ALTER FULLTEXT CATALOG c AS DEFAULT` | Makes it the default |
| `DROP FULLTEXT CATALOG c` | Removes it |
| `SELECT * FROM sys.fulltext_catalogs` | Lists the catalogs |

```check
{
  "tag": "Exam style",
  "q": "A catalog was made with ACCENT_SENSITIVITY = ON. The users want a search for 'resume' to find 'résumé' too. Which statement?",
  "options": [
    "ALTER FULLTEXT CATALOG catDocs REBUILD WITH ACCENT_SENSITIVITY = OFF;",
    "ALTER FULLTEXT CATALOG catDocs REORGANIZE;",
    "ALTER FULLTEXT CATALOG catDocs AS DEFAULT;"
  ],
  "answer": 0,
  "hints": [null, "That optimizes the catalog. It does not change a setting.", "That only makes it the default catalog."],
  "why": "A change of accent sensitivity needs all the words to be indexed again: REBUILD."
}
```

## 3. The index

```sql
CREATE FULLTEXT INDEX ON dbo.Reviews (review LANGUAGE 1033)
KEY INDEX PK_Reviews
ON catReviews                        -- not necessary with a default catalog
WITH CHANGE_TRACKING = AUTO;         -- the default
```

| Part | Rule |
|---|---|
| `ON table (columns)` | The index has **no name of its own**. It belongs to the table. **One** for each table, on one or more columns |
| Column types | `char`, `varchar`, `nchar`, `nvarchar`, `text`, `ntext`, `xml`, and `image` or `varbinary(max)` for files |
| `LANGUAGE` | An LCID. `1033` = US English. It selects the **word breaker** (where a word stops) and the **stemmer** (swim, swims, swam) |
| `KEY INDEX` | A **unique**, **single-column**, **NOT NULL** index. Usually the primary key. An **integer** is recommended |
| `SELECT * FROM sys.fulltext_indexes` | Lists the full-text indexes |

```check
{
  "tag": "Exam style",
  "q": "The table dbo.OrderLines has a primary key on (OrderID, LineNo). CREATE FULLTEXT INDEX … KEY INDEX PK_OrderLines fails. Why, and what is a solution?",
  "options": [
    "The key index must be on ONE column. Add a unique single-column index, for example on an identity column, and use that",
    "The key index must be a clustered index. Make the primary key clustered",
    "A full-text index needs a vector column"
  ],
  "answer": 0,
  "hints": [null, "Clustered or not is not the rule. Count the columns of the key.", "Full-text search does not use vectors."],
  "why": "A compound key cannot be the key index. Unique + single column + NOT NULL."
}
```

```check
{
  "tag": "Exam style",
  "q": "The table dbo.Products has the text columns Name and Description. The two must be searchable with full-text search. What do you make?",
  "options": [
    "Two full-text indexes, one for each column",
    "One full-text index on the two columns: ON dbo.Products (Name, Description)",
    "Two catalogs"
  ],
  "answer": 1,
  "hints": ["A table can have only one full-text index.", null, "A catalog is a container. More containers do not add an index."],
  "why": "One full-text index for each table, and it can include many columns."
}
```

```check
{
  "tag": "Exam style",
  "q": "Put the steps in the correct order for a SQL Server in a virtual machine. A: CREATE FULLTEXT INDEX. B: Install the Full-Text Search component. C: CREATE FULLTEXT CATALOG. D: Run a full-text query.",
  "options": [
    "B, C, A, D",
    "C, B, A, D",
    "B, A, C, D",
    "A, C, B, D"
  ],
  "answer": 0,
  "hints": [null, "The statements do not exist before the component is installed.", "The index goes in a catalog, so the catalog comes first.", "The index is not the first step."],
  "why": "Component → catalog → index → query. On Azure SQL Database the first step is not necessary."
}
```

## 4. Change tracking

![The four settings. AUTO, the default: the change is tracked and goes in to the index automatically. MANUAL: tracked, but it waits until you run START UPDATE POPULATION. OFF: not tracked, the index was filled one time at CREATE, and you run START FULL or START INCREMENTAL POPULATION. OFF, NO POPULATION: not tracked and the index is empty at CREATE.](search-11-change-tracking.svg)

The commands, on the **table**:

```sql
ALTER FULLTEXT INDEX ON dbo.Reviews START UPDATE POPULATION;        -- MANUAL
ALTER FULLTEXT INDEX ON dbo.Reviews START FULL POPULATION;          -- all rows
ALTER FULLTEXT INDEX ON dbo.Reviews START INCREMENTAL POPULATION;   -- only changed rows
ALTER FULLTEXT INDEX ON dbo.Reviews SET CHANGE_TRACKING AUTO;       -- change the setting
```

An **incremental** population needs a column of the type
**`timestamp`** (`rowversion`) in the table. With no such column, it
does a full population.

```check
{
  "tag": "Exam style",
  "q": "A table gets 2 million new rows during a nightly load. The index must not be updated during the load, because that makes the load slow. It must be updated one time, after the load, with only the changes. Which setting?",
  "options": [
    "CHANGE_TRACKING = AUTO",
    "CHANGE_TRACKING = MANUAL, and START UPDATE POPULATION after the load",
    "CHANGE_TRACKING = OFF, NO POPULATION"
  ],
  "answer": 1,
  "hints": ["That updates the index during the load.", null, "Then the changes are not tracked, and the index starts empty."],
  "why": "MANUAL tracks the changes but applies them only when you say."
}
```

```check
{
  "tag": "Exam style",
  "q": "A full-text index was made WITH CHANGE_TRACKING = OFF, NO POPULATION. A full-text query on the table returns 0 rows, but the table has data. What do you run?",
  "options": [
    "ALTER FULLTEXT INDEX ON dbo.Docs START FULL POPULATION;",
    "ALTER FULLTEXT CATALOG catDocs REORGANIZE;",
    "ALTER FULLTEXT INDEX ON dbo.Docs START UPDATE POPULATION;"
  ],
  "answer": 0,
  "hints": [null, "The catalog has an empty index. To optimize it gives no words.", "UPDATE processes tracked changes. Nothing was tracked."],
  "why": "NO POPULATION = the index is empty. Fill it with a full population."
}
```

## 5. In a real application

For the ordering app, the team makes these choices:

| Object | Choice | Reason |
|---|---|---|
| Catalog | One, `AS DEFAULT`, accent sensitivity `OFF` | Customers do not type accents |
| Index | On `dbo.Products (Name, Description)` | The two columns that customers search |
| Key index | The primary key on `ProductID` (int) | Unique, one column, integer |
| Change tracking | `AUTO` | A new product must be searchable immediately |

```check
{
  "tag": "Exam style",
  "q": "A manager adds a product at 10:00. At 10:05 a customer searches for its name with full-text search and finds nothing. The full-text index has CHANGE_TRACKING = MANUAL, and a job runs START UPDATE POPULATION at midnight. What is the smallest change that makes new products searchable immediately?",
  "options": [
    "ALTER FULLTEXT INDEX ON dbo.Products SET CHANGE_TRACKING AUTO;",
    "Drop the catalog and create it again each hour",
    "Add a vector index"
  ],
  "answer": 0,
  "hints": [null, "That is slow, and the search is empty during the rebuild.", "A vector index is for a different type of search."],
  "why": "AUTO applies each change of the data to the index with no command."
}
```

> [!WARNING]
> **Exam traps**
>
> - **`FULLTEXT`** is one word. Order: **catalog → index**.
> - SQL Server on-premises or in a VM: install the **Full-Text
>   Search component** first.
> - **One** full-text index for each **table**, on one or more
>   columns. The statement is `… INDEX ON table`, with no index name.
> - **KEY INDEX**: **unique**, **single column**, **NOT NULL**.
>   Integer recommended. Not a compound key.
> - **`LANGUAGE`** (LCID, `1033` = English) → **word breaker** and
>   **stemmer**.
> - **`CHANGE_TRACKING`**: **`AUTO`** (default), **`MANUAL`** (+
>   `START UPDATE POPULATION`), **`OFF`** (+ `START FULL` or
>   `INCREMENTAL POPULATION`), **`OFF, NO POPULATION`** (empty).
> - **Incremental** population needs a **`timestamp`** column.
> - Catalog: **`REBUILD`** (new, for example a different accent
>   sensitivity) or **`REORGANIZE`** (optimize).
> - Views: `sys.fulltext_catalogs`, `sys.fulltext_indexes`.

Next: [Full-text queries: CONTAINS and FREETEXT](/learn/intelligent-search/full-text-queries).

## Key takeaways

- A catalog is the container. The index is in it.
- The key index connects each word to its row.
- The language decides how the text becomes words.
- Change tracking decides when the index follows the data.
