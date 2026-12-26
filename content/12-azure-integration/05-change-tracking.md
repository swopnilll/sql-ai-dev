---
title: "Change tracking, and CDC or change tracking"
lede: Change data capture stores each change with its values. Frequently you only need to know which rows changed. Change tracking gives that, with less work for the database. The exam asks for its syntax, and most of all which of the two methods fits a need.
quiz:
  - q: "What does change tracking record for a changed row?"
    options:
      - "The primary key, the type of change and a version number"
      - "The old values and the new values"
      - "The full text of the statement"
    answer: 0
    why: "It records THAT a row changed, not the data."
  - q: "Which statement turns on change tracking for a table?"
    options:
      - "ALTER TABLE dbo.Products ENABLE CHANGE_TRACKING;"
      - "EXEC sys.sp_cdc_enable_table …;"
      - "ALTER TABLE dbo.Products SET CHANGE_TRACKING = ON;"
    answer: 0
    why: "The database uses SET CHANGE_TRACKING = ON. The table uses ENABLE CHANGE_TRACKING."
  - q: "Which function gives the rows that changed after a version?"
    options:
      - "CHANGETABLE(CHANGES dbo.Products, @last_version)"
      - "cdc.fn_cdc_get_all_changes_dbo_Products"
      - "CHANGE_TRACKING_CURRENT_VERSION()"
    answer: 0
    why: "CHANGETABLE with CHANGES, the table, and the last version that you processed."
  - q: "What is the data type of a change tracking version?"
    options:
      - "bigint"
      - "binary(10)"
      - "datetime2"
    answer: 0
    why: "bigint. binary(10) is the LSN of CDC."
  - q: "An audit needs the old value and the new value of each changed column. Which method?"
    options:
      - "Change data capture"
      - "Change tracking"
    answer: 0
    why: "Only CDC stores the data of a change."
  - q: "Which option also records which COLUMNS were updated?"
    options:
      - "WITH (TRACK_COLUMNS_UPDATED = ON)"
      - "AUTO_CLEANUP = ON"
      - "CHANGE_RETENTION = 2 DAYS"
    answer: 0
    why: "It is an option of ENABLE CHANGE_TRACKING on the table."
---

# Change Tracking, and CDC or Change Tracking

## 1. A lighter method

```check
{
  "tag": "Predict",
  "q": "The job that keeps the embeddings up to date needs one thing: the ProductID of each product that changed since the last run. It then reads the current description from the table itself. Does the job need the old value and the new value of each change?",
  "options": [
    "Yes. No method works with less",
    "No. The key of the changed rows is sufficient. To store all the values is work that nobody uses",
    "It needs only the old value"
  ],
  "answer": 1,
  "hints": ["The job reads the current row. What does it do with the old one?", null, "The old description is not used to make a new embedding."],
  "why": "When the fact 'this row changed' is sufficient, use the lighter method: change tracking."
}
```

> **Change tracking (CT)**: records **that** a row changed: its
> primary key, the type of change, and a version number. It does
> **not** store the values. It works **in the transaction**
> (synchronous).

![An animated picture. Step 1: a row of Products changes. Step 2: change tracking records the primary key and a version number in the same transaction. Step 3: a job asks CHANGETABLE with CHANGES for the keys that changed after the last version. Step 4: it joins the keys to the table for the current values and sets the embedding to NULL. Step 5: it saves CHANGE_TRACKING_CURRENT_VERSION for the next run.](chg-3-ct-flow.svg)

## 2. Turn it on: two levels

```sql
-- 1. the database
ALTER DATABASE CURRENT
SET CHANGE_TRACKING = ON
    (CHANGE_RETENTION = 2 DAYS, AUTO_CLEANUP = ON);

-- 2. each table (it must have a primary key)
ALTER TABLE dbo.Products
ENABLE CHANGE_TRACKING
WITH (TRACK_COLUMNS_UPDATED = ON);
```

| Option | Meaning |
|---|---|
| `CHANGE_RETENTION` | The **minimum** time that the information is kept |
| `AUTO_CLEANUP` | `ON`: old information is removed automatically, at the next clean-up **after** the retention time |
| `TRACK_COLUMNS_UPDATED` | Also record **which columns** an update changed |
| `DISABLE CHANGE_TRACKING` | Turn it off for the table |

To verify: `sys.change_tracking_databases` and
`sys.change_tracking_tables`.

```check
{
  "tag": "Exam style",
  "q": "Which pair of statements turns on change tracking for the table dbo.Orders?",
  "options": [
    "ALTER DATABASE … SET CHANGE_TRACKING = ON; then ALTER TABLE dbo.Orders ENABLE CHANGE_TRACKING;",
    "EXEC sys.sp_cdc_enable_db; then EXEC sys.sp_cdc_enable_table …;",
    "ALTER TABLE dbo.Orders ENABLE CHANGE_TRACKING; only"
  ],
  "answer": 0,
  "hints": [null, "Those two are for change data capture.", "The database level must be on first."],
  "why": "Two levels again, but with ALTER statements. CDC uses stored procedures."
}
```

```check
{
  "tag": "Exam style",
  "q": "CHANGE_RETENTION = 2 DAYS with AUTO_CLEANUP = ON. A sync job did not run for 5 days. What is the risk?",
  "options": [
    "No risk. The information is kept until the job reads it",
    "The changes older than the retention time can be removed, so the job cannot know all the rows that changed. It must process all the rows again",
    "The table becomes read-only"
  ],
  "answer": 1,
  "hints": ["Change tracking does not know who read what.", null, "Change tracking does not lock the table."],
  "why": "Set the retention longer than the longest time between two runs. A job that is too late must do a full synchronization."
}
```

## 3. Read the changes

```sql
DECLARE @last_sync bigint = 0;         -- 0 = from the start

SELECT ct.ProductID,
       ct.SYS_CHANGE_OPERATION,        -- I, U or D
       ct.SYS_CHANGE_VERSION
FROM CHANGETABLE(CHANGES dbo.Products, @last_sync) AS ct;

SET @last_sync = CHANGE_TRACKING_CURRENT_VERSION();   -- save for the next run
```

| Column | Content |
|---|---|
| The primary key column(s) | Which row |
| `SYS_CHANGE_OPERATION` | **`I`** insert, **`U`** update, **`D`** delete |
| `SYS_CHANGE_VERSION` | The version of the last change of the row |
| `SYS_CHANGE_COLUMNS` | A binary mask of the updated columns. Only with `TRACK_COLUMNS_UPDATED = ON` |

The result is the **net** change since the version that you give.
An insert and then two updates is still **one** row, with `I`.

```check
{
  "tag": "Exam style",
  "q": "A row is inserted, and then updated two times. You query CHANGETABLE(CHANGES dbo.Products, 0). What do you get for this row?",
  "options": [
    "Three rows: I, U, U",
    "One row with the operation I and the newest version",
    "One row with the operation U"
  ],
  "answer": 1,
  "hints": ["Change tracking keeps no history of the steps.", null, "From version 0, the row did not exist. So for this reader the net result is a new row."],
  "why": "Change tracking gives the net result since the given version, not each step."
}
```

```check
{
  "tag": "Exam style",
  "q": "The job has the keys of the changed products from CHANGETABLE. It also needs the current Description of each product. Where is it?",
  "options": [
    "In the column SYS_CHANGE_COLUMNS",
    "In the table dbo.Products. Join CHANGETABLE to the table on the key",
    "In cdc.dbo_Products_CT"
  ],
  "answer": 1,
  "hints": ["That is a mask that says WHICH columns changed, not their values.", null, "That is a table of change data capture."],
  "why": "Change tracking stores no values. The current values are in the table."
}
```

## 4. CDC or change tracking

![An animation of the same three statements on one row. Change data capture stores five rows: the insert, and the old and new values of each of the two updates. Change tracking keeps one row for the key, with the operation I and a version that goes from 1 to 2 to 3. CDC gives what changed, with the data, and is heavier. Change tracking gives only which rows changed, and is lightweight.](chg-4-cdc-vs-ct.svg)

| | **Change data capture** | **Change tracking** |
|---|---|---|
| Records | The change **and the data**: old and new values | Only **that** a row changed |
| History of each step | **Yes** | **No**: the net result |
| How | Reads the transaction log: **asynchronous** | In the transaction: **synchronous** |
| Weight | Heavier | **Lightweight** |
| Turn on | `sys.sp_cdc_enable_db`, `sys.sp_cdc_enable_table` | `ALTER DATABASE … SET CHANGE_TRACKING = ON`, `ALTER TABLE … ENABLE CHANGE_TRACKING` |
| Read | `cdc.fn_cdc_get_all_changes_…` | `CHANGETABLE(CHANGES …)` |
| Position | LSN, `binary(10)` | Version, `bigint` |
| Azure SQL tiers | Not on Free, Basic, Standard S0 to S2 | All tiers |

The two methods are built in: no change of your table schema, no
triggers to write, a built-in clean-up, and functions to read the
changes.

```check
{
  "tag": "Exam style",
  "q": "A compliance rule says: for each change of a price, store the old price and the new price. Which method?",
  "options": [
    "Change tracking with TRACK_COLUMNS_UPDATED = ON",
    "Change data capture",
    "A full-text index"
  ],
  "answer": 1,
  "hints": ["That tells that the column Price changed, not its values.", null, "That is for searches of words."],
  "why": "'Old and new values' or 'history' = CDC."
}
```

```check
{
  "tag": "Exam style",
  "q": "An application keeps a local copy of a table. Each hour it must get the rows that changed, and then read their current values. The database is on the Basic tier, and the overhead must be the lowest possible. Which method?",
  "options": [
    "Change data capture",
    "Change tracking",
    "A second database"
  ],
  "answer": 1,
  "hints": ["CDC is not available on the Basic tier, and it stores more than is necessary.", null, "That does not tell which rows changed."],
  "why": "Only 'which rows', lightweight, and a low tier: change tracking."
}
```

## 5. In a real application

For the embeddings of the ordering app, change tracking is
sufficient. The job needs only the keys:

```sql
UPDATE p
SET    embedding = NULL
FROM   dbo.Products AS p
JOIN   CHANGETABLE(CHANGES dbo.Products, @last_sync) AS ct
       ON ct.ProductID = p.ProductID
WHERE  ct.SYS_CHANGE_OPERATION IN ('I', 'U');

EXEC dbo.UpdateProductEmbeddings;          -- fills the empty embeddings
```

| Need of the app | Method |
|---|---|
| Keep embeddings up to date after a change of the text | **Change tracking** |
| Show a manager the history of the price of a product | **CDC** |
| Send each change, with its data, to a data warehouse | **CDC** |
| Synchronize a phone app with the rows that changed | **Change tracking** |

```check
{
  "tag": "Exam style",
  "q": "You must select an embedding maintenance method. Requirements: make the embedding again when a product description changes, no history is necessary, and the smallest effect on the speed of the write statements. Which method?",
  "options": [
    "Change tracking, and a job that sets the embedding of changed rows to NULL",
    "Change data capture with all columns",
    "Make all embeddings again each hour"
  ],
  "answer": 0,
  "hints": [null, "It works, but it stores old and new values that the job does not use.", "That calls the model for rows that did not change."],
  "why": "The job needs only the keys of the changed rows. That is exactly what change tracking gives, at the lowest cost."
}
```

> [!WARNING]
> **Exam traps**
>
> - **CT = that a row changed** (key, operation, version). **CDC =
>   what changed, with old and new data**.
> - CT: **`ALTER DATABASE … SET CHANGE_TRACKING = ON
>   (CHANGE_RETENTION = …, AUTO_CLEANUP = ON)`**, then **`ALTER
>   TABLE … ENABLE CHANGE_TRACKING`**.
> - Columns too: **`WITH (TRACK_COLUMNS_UPDATED = ON)`**.
> - Read: **`CHANGETABLE(CHANGES table, @last_version)`**.
>   Operation: **`I`**, **`U`**, **`D`**.
> - **`CHANGE_TRACKING_CURRENT_VERSION()`** → **`bigint`**. (CDC:
>   LSN, `binary(10)`.)
> - CT gives the **net** change. No history.
> - CT has **no values**: **join** to the table.
> - CT = **synchronous**, **lightweight**. CDC = **asynchronous**,
>   from the log.
> - The table needs a **primary key**.
> - Views: `sys.change_tracking_databases`,
>   `sys.change_tracking_tables`.

Next: [Change event streaming (CES)](/learn/azure-integration/change-event-streaming).

## Key takeaways

- Two built-in methods. Select from the output that you need.
- "Which rows changed" → change tracking. "What were the values" →
  CDC.
- Change tracking: a version number in, a list of keys out.
- For embeddings, the keys are sufficient.
