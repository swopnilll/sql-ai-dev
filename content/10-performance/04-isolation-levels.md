---
title: "Transaction isolation levels"
lede: Locks keep transactions apart, but locks make sessions wait. The isolation level is the setting that decides how much a transaction that reads is protected, and how much it waits. The exam gives a problem (dirty read, phantom read, blocking) and asks for the level.
quiz:
  - q: "Which read problems are possible with READ COMMITTED?"
    options:
      - "Dirty reads only"
      - "Non-repeatable reads and phantom reads"
      - "None"
    answer: 1
    why: "READ COMMITTED stops dirty reads only."
  - q: "Which level stops dirty and non-repeatable reads, but permits phantom reads?"
    options:
      - "READ COMMITTED"
      - "REPEATABLE READ"
      - "SERIALIZABLE"
    answer: 1
    why: "REPEATABLE READ locks the rows that it read. It does not lock the range, so new rows can come in."
  - q: "Which table hint is the same as READUNCOMMITTED?"
    options:
      - "HOLDLOCK"
      - "NOLOCK"
      - "READCOMMITTEDLOCK"
    answer: 1
    why: "NOLOCK = READUNCOMMITTED: dirty reads. HOLDLOCK = SERIALIZABLE."
  - q: "What is the default behavior of a SELECT in Azure SQL Database, when a different transaction has changed the row and not committed?"
    options:
      - "It waits for the commit"
      - "It reads the new value, not committed"
      - "It does not wait. It reads the last committed version of the row"
    answer: 2
    why: "READ COMMITTED with READ_COMMITTED_SNAPSHOT on, the default in Azure SQL Database, uses row versions."
  - q: "ALLOW_SNAPSHOT_ISOLATION is ON. What more must a session do to use the level SNAPSHOT?"
    options:
      - "Nothing. All queries use it"
      - "Run SET TRANSACTION ISOLATION LEVEL SNAPSHOT"
      - "Add WITH (SNAPSHOT) to each table"
    answer: 1
    why: "The option only permits the level. Each session must ask for it. The hint WITH (SNAPSHOT) is for memory-optimized tables only."
  - q: "Which level stops all three read problems and does not make readers wait?"
    options:
      - "SERIALIZABLE"
      - "SNAPSHOT"
      - "REPEATABLE READ"
    answer: 1
    why: "SNAPSHOT and SERIALIZABLE stop the same problems. SNAPSHOT uses row versions, so there is no blocking for reads."
  - q: "Which command shows the isolation level of your session?"
    options:
      - "DBCC USEROPTIONS"
      - "SELECT * FROM sys.dm_tran_locks"
      - "SELECT * FROM sys.database_scoped_configurations"
    answer: 0
    why: "DBCC USEROPTIONS has a row 'isolation level'. In Azure SQL Database the default shows as 'read committed snapshot'."
---

# Transaction Isolation Levels

In [Locks, blocking and deadlocks](/learn/performance/locks-and-blocking)
an X lock made a second session wait. The **isolation level** decides
how a transaction that **reads** behaves: what it can see, and how
much it waits.

## 1. The three read problems

![Dirty read: T2 changes a row and does not commit, T1 reads the new value, T2 rolls back. Non-repeatable read: T1 reads 100, T2 changes the row to 200 and commits, T1 reads the same row and gets 200. Phantom read: T1 counts 8 rows for Toronto, T2 inserts a new Toronto row and commits, T1 counts 9.](perf-8-read-problems.svg)

```check
{
  "tag": "Exam style",
  "q": "A report runs the same SELECT two times in one transaction: WHERE OrderDate = today. The first result has 40 rows, the second has 43. No row of the first result changed. Which problem is this?",
  "options": ["Dirty read", "Non-repeatable read", "Phantom read"],
  "answer": 2,
  "hints": ["All the rows were committed.", "The rows that it read the first time did not change.", null],
  "why": "New rows came in to the range of the WHERE clause: phantom read. If one of the 40 rows had a different value, it would be a non-repeatable read."
}
```

## 2. The five levels

```check
{
  "tag": "Predict",
  "q": "The lowest level is READ UNCOMMITTED. From the name only: which of the three problems does it permit?",
  "options": [
    "None",
    "Only dirty reads",
    "All three"
  ],
  "answer": 2,
  "hints": ["It reads data that is not committed. That is a problem.", "If it reads uncommitted data, can it be sure that a row stays the same, or that no new row comes in?", null],
  "why": "It takes no shared locks and reads all that is there. So dirty, non-repeatable and phantom reads are all possible."
}
```

![The five levels. READ UNCOMMITTED: all three problems possible. READ COMMITTED, the default: no dirty reads. REPEATABLE READ: no dirty and no non-repeatable reads, phantom reads possible. SNAPSHOT: none of the three, with row versions and no waiting. SERIALIZABLE: none of the three, with locks on the range and the most blocking.](perf-9-isolation-matrix.svg)

```sql
SET TRANSACTION ISOLATION LEVEL REPEATABLE READ;   -- for the session

DBCC USEROPTIONS;                                  -- shows the level
```

```check
{
  "tag": "Exam style",
  "q": "A transaction reads the balance of an account, calculates, and reads the balance again. The two reads must give the same value. New accounts that other sessions add are not a problem. Which is the LOWEST level that does this?",
  "options": ["READ COMMITTED", "REPEATABLE READ", "SERIALIZABLE"],
  "answer": 1,
  "hints": ["READ COMMITTED permits a non-repeatable read.", null, "It works, but it is not the lowest. It also locks the range, and that blocks more."],
  "why": "The same row must not change: no non-repeatable read. Phantom reads are acceptable. That is REPEATABLE READ."
}
```

```check
{
  "tag": "Exam style",
  "q": "A transaction counts the orders of a customer and then inserts a row only if the count is less than 5. No other session must be able to insert an order for that customer between the two steps. The solution must use locks. Which level?",
  "options": ["REPEATABLE READ", "SERIALIZABLE", "READ COMMITTED"],
  "answer": 1,
  "hints": ["It locks the rows that it read. A new row is not one of them.", null, "It keeps no lock after the read."],
  "why": "A new row in the range is a phantom. Only SERIALIZABLE locks the range, so the INSERT of the other session waits."
}
```

## 3. Row versions: read and do not wait

With locks, a reader waits for a writer. With **row versions**, the
engine keeps the last committed copy of a row that changes. The reader
gets that copy and does not wait.

Two database options turn row versions on. Their names are near, and
the exam uses that.

![READ_COMMITTED_SNAPSHOT changes how READ COMMITTED works: each statement sees the data committed when the statement started, with no change to the code. ALLOW_SNAPSHOT_ISOLATION permits the level SNAPSHOT: the transaction sees the data committed when the transaction started, and each session must run SET TRANSACTION ISOLATION LEVEL SNAPSHOT. In Azure SQL Database the two are on by default. In SQL Server the two are off.](perf-10-rcsi-or-snapshot.svg)

```sql
ALTER DATABASE [dp-800] SET READ_COMMITTED_SNAPSHOT ON;
ALTER DATABASE [dp-800] SET ALLOW_SNAPSHOT_ISOLATION ON;
```

```check
{
  "tag": "Exam style",
  "q": "A database moved from SQL Server to Azure SQL Database. On the old server, a SELECT waited when a different session had an open UPDATE on the row. In Azure the same SELECT returns immediately, with the old value. No code changed. Why?",
  "options": [
    "Azure SQL Database uses READ UNCOMMITTED by default",
    "READ_COMMITTED_SNAPSHOT is on by default in Azure SQL Database",
    "The UPDATE was rolled back"
  ],
  "answer": 1,
  "hints": ["Then the SELECT would show the NEW value, not committed. It shows the old one.", null, "The UPDATE is still open."],
  "why": "The level is READ COMMITTED in the two places. In Azure it reads the last committed row version, so it does not wait and gets no dirty read."
}
```

```check
{
  "tag": "Exam style",
  "q": "A long report has 6 SELECT statements in one transaction. All 6 must see the data as it was at the start of the transaction. The report must not block the sessions that write. What do you use?",
  "options": [
    "READ COMMITTED with READ_COMMITTED_SNAPSHOT",
    "SET TRANSACTION ISOLATION LEVEL SNAPSHOT",
    "SET TRANSACTION ISOLATION LEVEL SERIALIZABLE",
    "WITH (NOLOCK) on each table"
  ],
  "answer": 1,
  "hints": ["That gives each STATEMENT its own point in time. Statement 6 can see changes that statement 1 did not.", null, "It gives the same result, but with locks. It blocks the writers.", "That gives dirty reads."],
  "why": "One point in time for the TRANSACTION, and no blocking: SNAPSHOT. It needs ALLOW_SNAPSHOT_ISOLATION ON and the SET statement."
}
```

The cost of SNAPSHOT: if your transaction changes a row that a
different transaction changed after your start, you get an **update
conflict** (error 3960) and your transaction rolls back.

## 4. One query only: table hints

`SET TRANSACTION ISOLATION LEVEL` is for the session. A **table hint**
is for one table in one query.

```sql
SELECT * FROM SalesLT.Address WITH (NOLOCK);
```

| Table hint | Behaves as |
|---|---|
| `NOLOCK` or `READUNCOMMITTED` | READ UNCOMMITTED (dirty reads) |
| `READCOMMITTED` | READ COMMITTED (locks or row versions, as the database is set) |
| `READCOMMITTEDLOCK` | READ COMMITTED **with locks**, also if READ_COMMITTED_SNAPSHOT is on |
| `REPEATABLEREAD` | REPEATABLE READ |
| `HOLDLOCK` or `SERIALIZABLE` | SERIALIZABLE |
| `SNAPSHOT` | **Memory-optimized tables only** |

```check
{
  "tag": "Exam style",
  "q": "A dashboard shows an approximate count of rows. It must never wait, and it is acceptable that it counts rows that are not committed. All other queries must stay the same. What do you add?",
  "options": [
    "WITH (HOLDLOCK) on the table of the dashboard query",
    "WITH (NOLOCK) on the table of the dashboard query",
    "SET TRANSACTION ISOLATION LEVEL SERIALIZABLE"
  ],
  "answer": 1,
  "hints": ["HOLDLOCK = SERIALIZABLE. That is the most blocking.", null, "That is the most blocking, and for all the session."],
  "why": "Key words 'never wait' and 'not committed is acceptable': a dirty read, for one query. NOLOCK."
}
```

```check
{
  "q": "In Azure SQL Database, with the default settings, session 1 has an open UPDATE on a row. Session 2 runs SELECT ... WITH (READCOMMITTEDLOCK) on that row. What happens?",
  "options": [
    "It returns the last committed version",
    "It waits. The hint makes it use a shared lock",
    "It returns the uncommitted value"
  ],
  "answer": 1,
  "hints": ["That is READCOMMITTED with no LOCK in the name.", null, "That is NOLOCK."],
  "why": "READCOMMITTEDLOCK turns the row versions off for this table. The S lock must wait for the X lock: blocking."
}
```

> [!WARNING]
> **Exam traps**
>
> - **Non-repeatable** = a row that you read **changed**. **Phantom** =
>   a **new** row in your range.
> - READ UNCOMMITTED: all three. **READ COMMITTED: no dirty.
>   REPEATABLE READ: also no non-repeatable. SERIALIZABLE and
>   SNAPSHOT: none.**
> - The default level is **READ COMMITTED**, in SQL Server and in
>   Azure. The difference: in Azure **READ_COMMITTED_SNAPSHOT is ON**,
>   so readers do not wait.
> - READ_COMMITTED_SNAPSHOT = **statement**, automatic.
>   SNAPSHOT = **transaction**, needs `ALLOW_SNAPSHOT_ISOLATION ON`
>   **and** `SET TRANSACTION ISOLATION LEVEL SNAPSHOT`.
> - SNAPSHOT can fail with an **update conflict**.
> - `NOLOCK` = `READUNCOMMITTED`. **`HOLDLOCK` = `SERIALIZABLE`**, not
>   repeatable read.
> - `WITH (SNAPSHOT)`: memory-optimized tables only.
> - A higher level with locks = **more blocking**.
> - `DBCC USEROPTIONS` shows the level of the session.

Next: [Query execution plans](/learn/performance/execution-plans),
how to see what the engine does for a query.

## Key takeaways

- Three problems: **dirty**, **non-repeatable**, **phantom**. Each
  level removes one more.
- **READ COMMITTED** is the default. In Azure SQL Database it uses
  **row versions**, so a reader does not wait for a writer.
- **SERIALIZABLE** and **SNAPSHOT** give the same protection. One
  blocks, the other can have an update conflict.
- Session: `SET TRANSACTION ISOLATION LEVEL`. One query: a **table
  hint**.
