---
title: "Change data capture (CDC)"
lede: A row changes. Some other thing must react, for example the embedding of that row is now old. First you must know which rows changed, and how. Change data capture records that. It is the first of the methods to handle changes, and the exam asks how to turn it on, what it stores, and how to read it.
quiz:
  - q: "Which statement turns on CDC for the database?"
    options:
      - "EXEC sys.sp_cdc_enable_db;"
      - "ALTER DATABASE … SET CHANGE_TRACKING = ON;"
      - "EXEC sys.sp_cdc_enable_table;"
    answer: 0
    why: "The database first, then each table."
  - q: "After sp_cdc_enable_db, are the changes of your tables recorded?"
    options:
      - "Yes, for all tables"
      - "No. You must also run sys.sp_cdc_enable_table for each table"
    answer: 1
    why: "Two levels: the database, then the table."
  - q: "What does __$operation = 2 mean in a change table?"
    options:
      - "Insert"
      - "Delete"
      - "Update, new values"
    answer: 0
    why: "1 = delete, 2 = insert, 3 = update old values, 4 = update new values."
  - q: "How many rows does one UPDATE of one row give in the change table?"
    options:
      - "One"
      - "Two: the old values and the new values"
      - "None"
    answer: 1
    why: "Operation 3 (before) and operation 4 (after)."
  - q: "Which is the recommended way to read the changes?"
    options:
      - "The function cdc.fn_cdc_get_all_changes_<capture instance>"
      - "SELECT directly from the _CT table"
      - "The transaction log file"
    answer: 0
    why: "Microsoft recommends the functions, not the change table."
  - q: "On which Azure SQL Database can you NOT use CDC?"
    options:
      - "A Basic tier single database"
      - "A General Purpose database"
      - "A Business Critical database"
    answer: 0
    why: "Not on Free, Basic, or Standard S0 to S2 in the DTU model."
---

# Change Data Capture (CDC)

## 1. Why capture changes

```check
{
  "tag": "Predict",
  "q": "In the ordering app, 300,000 products have an embedding of their description. Each day, staff change the description of approximately 200 products, from many screens and import jobs. How do you find which embeddings are now old?",
  "options": [
    "Make all 300,000 embeddings again each night",
    "Let the database record which rows changed, and process only those",
    "Ask the staff for a list"
  ],
  "answer": 1,
  "hints": ["That is 1,500 times more calls to the model than necessary.", null, "Import jobs do not write lists, and people forget."],
  "why": "The database sees each change. A method that records the changes gives the exact list of rows, with no change in the application. Change data capture is one such method."
}
```

> **Change data capture (CDC)**: records each insert, update and
> delete of a table, **with the values**, in a change table. It
> reads them from the **transaction log**, so it is
> **asynchronous**.

![An animated picture. Step 1: a row of Products changes, and the change is in the transaction log. Step 2: the CDC capture process reads the log after the commit. Step 3: it writes the change in the change table cdc.dbo_Products_CT. Step 4: a job reads the changes with the CDC function between two log sequence numbers. Step 5: the job sets the embedding of each changed product to NULL, and the procedure that fills empty embeddings makes it again.](chg-1-cdc-flow.svg)

## 2. Turn it on: two levels

```sql
-- 1. the database
EXEC sys.sp_cdc_enable_db;

SELECT name, is_cdc_enabled FROM sys.databases;      -- 1 = on

-- 2. each table
EXEC sys.sp_cdc_enable_table
     @source_schema = N'dbo',
     @source_name   = N'Products',
     @role_name     = NULL;                          -- NULL = no role is necessary to read
```

| Step | What it makes |
|---|---|
| `sp_cdc_enable_db` | The schema `cdc` and the system tables. It records **nothing** yet |
| `sp_cdc_enable_table` | One **change table**: `cdc.<schema>_<table>_CT`, for example `cdc.dbo_Products_CT` |

The optional argument `@supports_net_changes = 1` adds a function
that gives **one row for each changed row** (the final result), not
each step.

The system tables: `cdc.change_tables` (one row for each tracked
table), `cdc.captured_columns`, `cdc.index_columns`,
`cdc.ddl_history` (changes of the table structure),
`cdc.lsn_time_mapping` (LSN to time), and `dbo.systranschemas`.

**Where CDC is not available** in Azure SQL Database:

| Not available on |
|---|
| A single database in the **Free**, **Basic** or **Standard S0, S1, S2** tier (DTU model) |
| A database in an **elastic pool** with a maximum below **100 eDTU** or below **1 vCore** |

```check
{
  "tag": "Exam style",
  "q": "A developer runs EXEC sys.sp_cdc_enable_db, then changes 50 rows of dbo.Orders. No change table has rows. In fact, there is no change table. Why?",
  "options": [
    "CDC must also be enabled for the table: sys.sp_cdc_enable_table",
    "CDC needs 24 hours to start",
    "CDC records only deletes"
  ],
  "answer": 0,
  "hints": [null, "There is a small delay, not a day. And the change table does not exist at all.", "It records inserts, updates and deletes."],
  "why": "Database level first, then table level. The change table is made by sp_cdc_enable_table."
}
```

```check
{
  "tag": "Exam style",
  "q": "EXEC sys.sp_cdc_enable_db fails on an Azure SQL database of the Standard S1 tier. What is a correct solution?",
  "options": [
    "Move the database to a tier that supports CDC, for example Standard S3 or General Purpose",
    "Run the command in the master database",
    "Enable a full-text catalog first"
  ],
  "answer": 0,
  "hints": [null, "CDC is enabled in the user database.", "Full-text search is not related to CDC."],
  "why": "CDC is not available on Free, Basic, and Standard S0 to S2."
}
```

## 3. What the change table has

![An animation. An INSERT gives one row with operation 2. An UPDATE gives two rows: operation 3 with the old values, and operation 4 with the new values. A DELETE gives one row with operation 1. An update that changes the primary key is stored as a delete and an insert.](chg-2-cdc-operations.svg)

| Column | Content |
|---|---|
| `__$operation` | **1** delete, **2** insert, **3** update (old values), **4** update (new values) |
| `__$start_lsn` | The **log sequence number** of the transaction. The same for all changes of one transaction |
| `__$seqval` | The order of the changes inside one transaction |
| `__$update_mask` | Bits that show which columns changed |
| Your columns | The captured values of the row |

```check
{
  "tag": "Exam style",
  "q": "One transaction inserts 100 rows in a tracked table. Which statement about the change table is correct?",
  "options": [
    "100 rows with operation 2, all with the same __$start_lsn",
    "1 row with operation 2 and a count of 100",
    "200 rows: operation 3 and operation 4 for each row"
  ],
  "answer": 0,
  "hints": [null, "CDC stores each row, with its values.", "Operations 3 and 4 are for an update."],
  "why": "One change row for each inserted row. The LSN is of the transaction, so the 100 rows share it."
}
```

```check
{
  "tag": "Exam style",
  "q": "An audit must show the OLD description and the NEW description of each product that was changed. Does CDC have this data?",
  "options": [
    "Yes. An update gives a row with the old values (operation 3) and a row with the new values (operation 4)",
    "No. CDC stores only the key of a changed row",
    "Only the new values"
  ],
  "answer": 0,
  "hints": [null, "That describes a lighter method. CDC stores the values.", "It stores the two."],
  "why": "CDC is the method to use when you need the data of a change, not only the fact that a row changed."
}
```

## 4. Read the changes

Do not query the `_CT` table directly. Use the function that CDC
makes for the table. It needs a start LSN and an end LSN, of the
type `binary(10)`, and they cannot be `NULL`.

```sql
DECLARE @from_lsn binary(10) = sys.fn_cdc_get_min_lsn('dbo_Products');  -- the oldest
DECLARE @to_lsn   binary(10) = sys.fn_cdc_get_max_lsn();                -- the newest

SELECT *
FROM cdc.fn_cdc_get_all_changes_dbo_Products(@from_lsn, @to_lsn, N'all');
```

| Third argument | Rows for an update |
|---|---|
| `N'all'` | Only the **new** values (operation 4) |
| `N'all update old'` | The **old** values (3) and the **new** values (4) |

```check
{
  "tag": "Exam style",
  "q": "Complete the query that reads all the changes of dbo.Products: SELECT * FROM ____(@from_lsn, @to_lsn, N'all');",
  "options": [
    "cdc.fn_cdc_get_all_changes_dbo_Products",
    "cdc.dbo_Products_CT",
    "sys.sp_cdc_enable_table"
  ],
  "answer": 0,
  "hints": [null, "That is the change table. It takes no arguments, and it is not the recommended way.", "That is the procedure that turns CDC on for a table."],
  "why": "The function name ends with the capture instance: schema, underscore, table."
}
```

## 5. In a real application

The ordering app uses CDC to keep the embeddings correct:

```sql
-- products with a changed description since the last run
UPDATE p
SET    embedding = NULL
FROM   dbo.Products AS p
WHERE  p.ProductID IN (
         SELECT ProductID
         FROM cdc.fn_cdc_get_all_changes_dbo_Products(@last_lsn, @to_lsn, N'all')
         WHERE __$operation IN (2, 4)          -- new rows and changed rows
       );

EXEC dbo.UpdateProductEmbeddings;              -- fills the empty embeddings
```

The job saves `@to_lsn` and uses it as the start of the next run.
So each change is processed one time.

```check
{
  "tag": "Exam style",
  "q": "A team must keep product embeddings up to date. The products are changed by an old application that the team cannot modify, and by import jobs. Which approach needs no change in those programs?",
  "options": [
    "Change data capture on the table, and a job that reads the changes",
    "A new parameter in each stored procedure of the old application",
    "A nightly rebuild of all embeddings by hand"
  ],
  "answer": 0,
  "hints": [null, "That is a change in the application.", "That works, but it costs a call for each product each night."],
  "why": "CDC reads the transaction log. All changes are in the log, from all programs, so no program must change."
}
```

> [!WARNING]
> **Exam traps**
>
> - Two levels: **`sys.sp_cdc_enable_db`**, then
>   **`sys.sp_cdc_enable_table`** (`@source_schema`,
>   `@source_name`, `@role_name`).
> - Verify: **`sys.databases.is_cdc_enabled`**.
> - Change table: **`cdc.<schema>_<table>_CT`**.
> - **`__$operation`**: **1** delete, **2** insert, **3** update
>   old, **4** update new. Update = **2 rows**.
> - A change of the **primary key** = delete + insert.
> - Same transaction = same **`__$start_lsn`**.
> - Read with **`cdc.fn_cdc_get_all_changes_<instance>`**, from
>   **`sys.fn_cdc_get_min_lsn`** to **`sys.fn_cdc_get_max_lsn`**.
>   LSN = **`binary(10)`**, not NULL.
> - CDC reads the **transaction log**: **asynchronous**.
> - **Not** on Free, Basic, Standard **S0 to S2**, or a pool below
>   **100 eDTU** / **1 vCore**.
> - CDC stores the **values** of each change.

Next: [Change tracking, and CDC or change tracking](/learn/azure-integration/change-tracking).

## Key takeaways

- CDC answers: which rows changed, how, and with which values.
- Enable the database, then each table.
- Each tracked table gets a change table. Read it with its function.
- For embeddings: a changed text means an empty embedding, and the
  normal procedure makes it again.
