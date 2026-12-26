---
title: "Change event streaming (CES)"
lede: Change tracking and change data capture keep the changes inside the database, and a job must come and read them. Change event streaming is different. The database sends each change out, to Azure Event Hubs, when it occurs. The exam asks where the data goes, what is and is not captured, and the limits.
quiz:
  - q: "Where does change event streaming send the changes?"
    options:
      - "Azure Event Hubs"
      - "A change table in the cdc schema"
      - "Azure Blob Storage"
    answer: 0
    why: "It streams directly to an event hub."
  - q: "Which changes does CES stream?"
    options:
      - "Inserts, updates and deletes, with the schema and the old and new values"
      - "Only the keys of changed rows"
      - "ALTER TABLE statements"
    answer: 0
    why: "DML changes with data. DDL is not captured."
  - q: "Which recovery model does the database need?"
    options:
      - "Full"
      - "Simple"
      - "Bulk-logged"
    answer: 0
    why: "CES needs the full recovery model."
  - q: "Can a database have change data capture and change event streaming on at the same time?"
    options:
      - "No. Disable CDC first"
      - "Yes"
    answer: 0
    why: "sys.sp_cdc_disable_db, then sys.sp_enable_event_stream."
  - q: "A table has a vector column. What does CES do with it?"
    options:
      - "It skips that column"
      - "It streams it as text"
      - "It refuses the table"
    answer: 0
    why: "vector is one of the column types that are not streamed. Others: json, xml, geography."
  - q: "In which version was CES introduced?"
    options:
      - "SQL Server 2025"
      - "SQL Server 2016"
      - "SQL Server 2019"
    answer: 0
    why: "It is new in SQL Server 2025."
---

# Change Event Streaming (CES)

## 1. Pull or push

```check
{
  "tag": "Predict",
  "q": "In the ordering app, three systems must know about each change of a product: the embedding job, a real-time sales dashboard, and the audit system. With change tracking, each system runs its own query on the database each minute. What is the problem when ten more systems arrive?",
  "options": [
    "No problem",
    "Each new system adds load on the database, and each one is as late as its last query",
    "The table gets more columns"
  ],
  "answer": 1,
  "hints": ["Thirteen jobs that query the same database each minute?", null, "The methods do not change your table."],
  "why": "The alternative: the database sends each change one time to a streaming service, and all the systems read from there. That is change event streaming."
}
```

> **Change event streaming (CES)**: the database **streams** each
> data change **directly to Azure Event Hubs**, in near real time.
> New in **SQL Server 2025**.
> **Azure Event Hubs**: a high throughput data streaming service.

![An animated picture. Step 1: a change of the table Products becomes an event in the CloudEvents format, as JSON or Avro. Step 2: the database pushes it to an event hub in near real time. Step 3: the event hub, outside the database, keeps the stream. Step 4: many consumers read the same stream with no load on the database: a function app that makes the embedding again, real-time analytics, and other systems.](chg-5-ces-flow.svg)

| | |
|---|---|
| **Streamed** | **Inserts, updates, deletes**. With the **schema**, the **old values** and the **new values** |
| **Not streamed** | **DDL** (for example `ALTER TABLE`). Changes made **before** CES was enabled |
| **Format** | A **CloudEvent**, as **JSON** or **Avro** binary |
| **Why use it** | Minimal overhead. Real-time analytics. Synchronize systems. Audit. **Decoupled**: many consumers, no load on the database. Scalable |

```check
{
  "tag": "Exam style",
  "q": "A company wants each change of the Orders table to arrive in a real-time analytics system and in two other applications, in seconds, with no polling queries on the database. Which feature?",
  "options": [
    "Change event streaming to Azure Event Hubs",
    "Change tracking with a job each minute",
    "A nightly export to a file"
  ],
  "answer": 0,
  "hints": [null, "That is polling, and each consumer adds queries.", "That is one day late."],
  "why": "Key words: real time, many consumers, no polling, decoupled. The database pushes, and the consumers read the stream."
}
```

```check
{
  "tag": "Exam style",
  "q": "CES was enabled on Monday. On Tuesday a new consumer connects and expects all the rows that were inserted last week. What does it get?",
  "options": [
    "All the history of the table",
    "Only changes made after CES was enabled",
    "Nothing, until the table is truncated"
  ],
  "answer": 1,
  "hints": ["CES is not a copy of the table.", null, "TRUNCATE TABLE fails on a table that is streamed."],
  "why": "CES streams changes from the moment it is enabled. For the existing rows, load them one time by a different way."
}
```

## 2. Set it up

In Azure: an **Event Hubs namespace**, an **event hub** in it, and
access: a **shared access policy** or a **Microsoft Entra managed
identity**.

In the database, four steps:

```sql
-- 1. a credential for the event hub (the master key exists)
CREATE DATABASE SCOPED CREDENTIAL CesCredential
WITH IDENTITY = 'SHARED ACCESS SIGNATURE', SECRET = '<the key or token>';

-- 2. enable streaming for the database
EXEC sys.sp_enable_event_stream;

-- 3. a stream group: where the events go
EXEC sys.sp_create_event_stream_group
     @stream_group_name      = N'ProductChanges',
     @destination_type       = N'AzureEventHubsAmqp',
     @destination_location   = N'dp800-hub.servicebus.windows.net/dp800-eventhub',
     @destination_credential = CesCredential,
     @max_message_size_kb    = 256,
     @partition_key_scheme   = N'None';       -- None, StreamGroup, Table, Column

-- 4. add each table
EXEC sys.sp_add_object_to_event_stream_group
     @stream_group_name = N'ProductChanges',
     @object_name       = N'dbo.Products';

SELECT name, is_event_stream_enabled FROM sys.databases;   -- 1 = on
```

```check
{
  "tag": "Exam style",
  "q": "Put the steps in the correct order. A: sys.sp_add_object_to_event_stream_group. B: sys.sp_enable_event_stream. C: sys.sp_create_event_stream_group. D: CREATE DATABASE SCOPED CREDENTIAL.",
  "options": [
    "D, B, C, A",
    "B, A, C, D",
    "A, B, C, D",
    "D, C, A, B"
  ],
  "answer": 0,
  "hints": [null, "A table is added to a group, so the group must exist. And the group needs the credential.", "The table is the last thing, not the first.", "Streaming must be enabled before you make a group."],
  "why": "Credential → enable → stream group (it uses the credential) → add the tables."
}
```

```check
{
  "tag": "Exam style",
  "q": "EXEC sys.sp_enable_event_stream fails. The database has change data capture enabled for an older project that is finished. What do you run first?",
  "options": [
    "EXEC sys.sp_cdc_disable_db;",
    "ALTER DATABASE … SET CHANGE_TRACKING = OFF;",
    "DROP MASTER KEY;"
  ],
  "answer": 0,
  "hints": [null, "The conflict is with change data capture, not with change tracking.", "The credential needs the master key."],
  "why": "CDC and CES cannot be on in the same database. Disable CDC, then enable the event stream."
}
```

## 3. The limits

| Limit | Detail |
|---|---|
| Recovery model | **Full** |
| With CDC | **Not** in the same database |
| Platform | Not on SQL Server 2025 on **Linux** (at this time) |
| One destination | A table can be in **one** stream group only |
| While it is on | **No** rename of a table or a column. **`TRUNCATE TABLE` fails**. **No** add or remove of a **primary key** |
| DDL | Other schema changes are permitted, but **not captured** |
| Tables | User tables only. **Not**: clustered columnstore, temporal or ledger **history** tables, Always Encrypted, memory-optimized, graph, external |
| Columns that are skipped | `geography`, `geometry`, `image`, `json`, `rowversion`/`timestamp`, `sql_variant`, `text`, `ntext`, **`vector`**, `xml`, user-defined types |

```check
{
  "tag": "Exam style",
  "q": "The table dbo.Products is in an event stream group. A nightly job runs TRUNCATE TABLE dbo.Products and loads it again. What happens after CES is enabled?",
  "options": [
    "The truncate fails. Use DELETE, or change the load",
    "The truncate works, and each row is streamed as a delete",
    "The stream group is removed"
  ],
  "answer": 0,
  "hints": [null, "TRUNCATE does not log each row, so there is nothing to stream.", "The group stays."],
  "why": "TRUNCATE TABLE is not permitted on a table that is streamed. DELETE is a logged, row-by-row operation, so it is streamed."
}
```

```check
{
  "tag": "Exam style",
  "q": "dbo.Products has the columns ProductID, Name, Description and embedding vector(1536). A consumer of the stream wants the new embedding of each changed product. Does the event have it?",
  "options": [
    "Yes, as an array of numbers",
    "No. CES skips vector columns. The consumer gets the other columns",
    "No. The table cannot be streamed"
  ],
  "answer": 1,
  "hints": ["Look at the list of skipped types.", null, "The table is streamed. Only that column is left out."],
  "why": "vector is a skipped type. The consumer gets Name and Description, and can make an embedding from the text if it needs one."
}
```

## 4. Three methods

![Three lanes. Change tracking: a job asks the database and gets the keys of the changed rows. Pull. Change data capture: a job reads the change table and gets each change with old and new values. Pull. Change event streaming: the database pushes each change to Azure Event Hubs, and many consumers read it. Push. Which rows: change tracking. History with old and new values: CDC. Real time, to other systems: change event streaming.](chg-6-three-methods.svg)

| | Change tracking | CDC | CES |
|---|---|---|---|
| Gives | **That** a row changed | The change **with data**, as history | The change **with data**, as an **event** |
| The result is | In the database | In the database | **Outside**: Azure Event Hubs |
| Who starts | A job **pulls** | A job **pulls** | The database **pushes** |
| Speed | When the job runs | When the job runs | **Near real time** |
| Best for | A light synchronization | Audit and history in SQL | Real-time integration, many consumers |

## 5. In a real application

The ordering app grows: a dashboard, a warehouse, a fraud check
and the embedding service all need the product and order changes.

| Situation | Method |
|---|---|
| Only the embedding job, each 10 minutes | **Change tracking** is sufficient |
| Many systems, in seconds, with no load on the database | **CES** |
| A manager must see the old and new price in a SQL report | **CDC** |

```check
{
  "tag": "Exam style",
  "q": "You must select an embedding maintenance method. Requirements: when a product description changes, a function outside the database must make the new embedding in seconds. A second team will use the same changes for analytics. The database must not be polled. Which method?",
  "options": [
    "Change event streaming to Azure Event Hubs, with the function and the analytics as consumers",
    "Change tracking with a job each second",
    "Change data capture, and two jobs that read the change table"
  ],
  "answer": 0,
  "hints": [null, "A job each second is polling.", "Two jobs that read a table are polling too."],
  "why": "Outside the database, in seconds, more than one consumer, no polling: an event stream. The event has the new Description, which is the text that the function needs."
}
```

> [!WARNING]
> **Exam traps**
>
> - **CES** → **Azure Event Hubs**. **Push**, near real time.
>   **SQL Server 2025**.
> - Streams **DML** (insert, update, delete) with **schema, old and
>   new values**. **Not DDL**. **Not history** from before.
> - Format: **CloudEvents**, **JSON** or **Avro**.
> - Procedures: **`sys.sp_enable_event_stream`**,
>   **`sys.sp_create_event_stream_group`**,
>   **`sys.sp_add_object_to_event_stream_group`**.
> - Verify: **`sys.databases.is_event_stream_enabled`**.
> - **Full** recovery model. **Not with CDC** in the same database.
> - A table: **one** stream group.
> - No rename, no **`TRUNCATE`**, no add or drop of a primary key.
> - Skipped column types include **`vector`**, **`json`**, **`xml`**.
> - Access to the event hub: a **shared access policy** or a
>   **managed identity**.

Next: [React with Azure Functions or Logic Apps](/learn/azure-integration/azure-functions-and-logic-apps).

## Key takeaways

- Change tracking and CDC keep changes in the database. CES sends
  them out.
- One stream, many consumers, no load on the database.
- It starts from now: no DDL and no history.
- Know the limits: full recovery, no CDC, no truncate, skipped
  types.
