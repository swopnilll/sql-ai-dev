---
title: "Locks, blocking and deadlocks"
lede: Two sessions want to change the same row at the same time. The engine must make one of them wait. This lesson shows the rule behind that (ACID), the tool (locks), and the two problems that locks cause, blocking and deadlocks.
quiz:
  - q: "A transfer takes 100 from account A and adds 100 to account B. The server stops after the first UPDATE. After the restart, neither change is there. Which ACID property is this?"
    options:
      - "Atomicity"
      - "Isolation"
      - "Durability"
    answer: 0
    why: "Atomicity: all the statements of the transaction, or none."
  - q: "Which lock mode does an UPDATE have on a row while it changes it?"
    options:
      - "S"
      - "X"
      - "IS"
    answer: 1
    why: "X = exclusive. No other session can get a lock on the row at the same time."
  - q: "Two sessions run SELECT on the same row, each with a shared lock. Does one block the other?"
    options:
      - "Yes"
      - "No. Many sessions can have S locks together"
    answer: 1
    why: "S is compatible with S. Readers do not block readers."
  - q: "Session 2 waits for a lock of session 1. Session 1 waits for nothing. What is this?"
    options:
      - "A deadlock"
      - "Blocking"
      - "A rollback"
    answer: 1
    why: "One session waits: blocking. In a deadlock, each of the two waits for the other."
  - q: "How does a deadlock end?"
    options:
      - "The two sessions wait until one commits"
      - "The engine selects a victim and rolls it back with error 1205"
      - "The engine rolls back the two sessions"
    answer: 1
    why: "No session can commit, so the engine must end one. The other continues."
  - q: "Which view shows the locks and their modes?"
    options:
      - "sys.dm_tran_locks"
      - "sys.databases"
      - "sys.database_scoped_configurations"
    answer: 0
    why: "sys.dm_tran_locks has one row for each lock: the session, the resource, the mode and the status."
  - q: "You run BEGIN TRANSACTION and an UPDATE, and no COMMIT. Until when does the transaction keep its X locks?"
    options:
      - "Until the UPDATE ends"
      - "Until COMMIT or ROLLBACK"
      - "For 30 seconds"
    answer: 1
    why: "Locks for a change stay until the transaction ends. An open transaction blocks others."
---

# Locks, Blocking and Deadlocks

## 1. The rule: ACID

A **transaction** is a group of statements that the engine does as one
unit. Each transaction must have four properties.

| Letter | Property | Meaning |
|---|---|---|
| **A** | Atomicity | All the statements are done, or none. `COMMIT` or `ROLLBACK` |
| **C** | Consistency | The data obeys all the rules (data types, constraints) before and after |
| **I** | Isolation | A transaction does not see the half-done work of a different transaction |
| **D** | Durability | After `COMMIT`, the change stays, also if the server stops |

```check
{
  "tag": "Exam style",
  "q": "You get the message that COMMIT is complete. One second later the server loses power. After the restart, the change is there. Which property is this?",
  "options": ["Atomicity", "Consistency", "Isolation", "Durability"],
  "answer": 3,
  "hints": ["Atomicity is about all or none of the statements.", "Consistency is about the rules of the data.", "Isolation is about two transactions at the same time.", null],
  "why": "Durability: a committed change is permanent. Work that was not committed is rolled back at the restart, and that part is atomicity."
}
```

This lesson is about the **I**. The engine isolates transactions with
**locks**.

## 2. When does a transaction end?

There are three modes. The names are easy to mix up.

| Mode | Start | End |
|---|---|---|
| **Autocommit** (the default) | Each statement is its own transaction | Automatic, when the statement ends |
| **Explicit** | You write `BEGIN TRANSACTION` | You write `COMMIT` or `ROLLBACK` |
| **Implicit** (`SET IMPLICIT_TRANSACTIONS ON`) | Automatic, with the first statement | You write `COMMIT` or `ROLLBACK` |

```check
{
  "tag": "Predict",
  "q": "You run these two lines and stop: BEGIN TRANSACTION; UPDATE SalesLT.Address SET City = 'Toronto ON' WHERE City = 'Toronto'; The message says '8 rows affected'. Is the transaction complete?",
  "options": [
    "Yes. The UPDATE is done",
    "No. The statement is done, but the transaction is open until COMMIT or ROLLBACK",
    "Yes. It commits automatically after some seconds"
  ],
  "answer": 1,
  "hints": ["The statement ended. Look at the table: who ends an explicit transaction?", null, "There is no automatic commit for an explicit transaction."],
  "why": "An explicit transaction stays open until you end it. All that time, it keeps its locks on the rows that it changed."
}
```

## 3. Locks

A **lock** is a mark on a resource that says: a transaction uses this.
The resource can be a **row**, a **page** (8 KB of rows) or a
**table**.

![Four lock modes. S, shared: a read, many sessions together. U, update: a session prepares to change a row, one session at a time. X, exclusive: INSERT, UPDATE and DELETE, one session only and no other lock with it. I, intent: on the page and the table, it says that there is a lock lower down. S with S yes, S with U yes, U with U no, X with all others no.](perf-6-lock-modes.svg)

```check
{
  "q": "Session 1 has an X lock on a row. Session 2 wants an S lock on the same row, to read it. What happens?",
  "options": [
    "Session 2 gets the S lock. A read is always permitted",
    "Session 2 must wait. No lock is compatible with X",
    "Session 1 loses its lock"
  ],
  "answer": 1,
  "hints": ["Look at the last line of the picture: X + all others.", null, "A lock stays until its transaction releases it."],
  "why": "X is exclusive. With locks, a writer blocks a reader. (The next lesson shows how Azure SQL Database lets the reader continue with a row version.)"
}
```

```check
{
  "tag": "Exam style",
  "q": "sys.dm_tran_locks shows these rows for one session: an X lock on a KEY (a row), an IX lock on a PAGE, an IX lock on an OBJECT (the table). What is the session doing?",
  "options": [
    "It reads all the table",
    "It changes one row. The IX locks say that there is an X lock lower down",
    "It has locked all the table for itself"
  ],
  "answer": 1,
  "hints": ["A read uses S and IS.", null, "That is an X lock on the OBJECT, not IX."],
  "why": "Intent locks go on the levels above the real lock. Because of the IX on the table, a different session cannot lock all the table."
}
```

## 4. Blocking

![Session 1 runs BEGIN TRANSACTION and an UPDATE, and gets an X lock on the rows. It does not commit. Session 2 runs an UPDATE on the same rows and waits: it is blocked. When session 1 commits, the locks are released and session 2 continues.](perf-5-blocking.svg)

> **Blocking**: one session waits for a lock that a different session
> has. It ends when the first transaction commits or rolls back.

By default the blocked session waits **with no time limit**.

To find the locks, and the session that blocks:

```sql
SELECT request_session_id, resource_type, request_mode, request_status
FROM sys.dm_tran_locks;                    -- request_status: GRANT or WAIT

SELECT session_id, blocking_session_id, wait_type
FROM sys.dm_exec_requests
WHERE blocking_session_id <> 0;
```

```check
{
  "tag": "Exam style",
  "q": "Users say that an UPDATE on the Address table never completes. sys.dm_exec_requests shows blocking_session_id = 82 for it. Session 82 ran an UPDATE one hour ago and has an open transaction. What is the cause, and the fix?",
  "options": [
    "A deadlock. The engine will end one session",
    "Blocking. Session 82 must commit or roll back, and the transaction must be made short",
    "MAXDOP is too low"
  ],
  "answer": 1,
  "hints": ["Session 82 waits for nothing. In a deadlock, each session waits for the other.", null, "Parallelism does not release a lock."],
  "why": "One session waits for the other: blocking. The usual causes are a long transaction or a transaction that was not ended."
}
```

## 5. Deadlock

![Session 1 has the X lock on row A and waits for row B. Session 2 has the X lock on row B and waits for row A. The engine selects one session as the victim and rolls it back with error 1205. The other continues.](perf-7-deadlock.svg)

```check
{
  "tag": "Predict",
  "q": "In the picture, can the deadlock end if you only wait?",
  "options": [
    "Yes. One of them commits in the end",
    "No. Each one needs the lock of the other to continue, so no one can commit",
    "Yes. Locks have a time limit"
  ],
  "answer": 1,
  "hints": ["To commit, a session must first complete its second UPDATE. Can it?", null, "By default a lock has no time limit."],
  "why": "It is a circle. So the engine looks for deadlocks, selects a victim, and rolls it back."
}
```

| | Blocking | Deadlock |
|---|---|---|
| Who waits | One session waits for the other | Each of the two waits for the other |
| Ends when | The first transaction ends | The engine rolls back a **victim** |
| Error | None (the session only waits) | **1205** for the victim |
| What you do | Make transactions short | Get the tables in the **same order** in all transactions. Try the victim again |

```check
{
  "tag": "Exam style",
  "q": "An application gets error 1205 some times each day. Procedure P1 updates Orders and then Stock. Procedure P2 updates Stock and then Orders. Which change removes the cause?",
  "options": [
    "Increase MAXDOP",
    "Change P2 so that it updates Orders and then Stock, the same order as P1",
    "Put each procedure in a longer transaction"
  ],
  "answer": 1,
  "hints": ["That is not related to locks.", null, "A longer transaction keeps its locks longer. That makes deadlocks more frequent."],
  "why": "1205 = deadlock victim. With the same order, the second session waits at the first table (blocking), and no circle can start."
}
```

> [!WARNING]
> **Exam traps**
>
> - **Atomicity** = all or none. **Durability** = a committed change
>   stays. Do not mix the two.
> - The default mode is **autocommit**. An **implicit** transaction
>   starts automatically but **you** must commit it.
> - `BEGIN TRANSACTION` with no `COMMIT`: the locks stay, and others
>   are blocked.
> - **S** read, **U** prepare to change, **X** change, **I** intent
>   (on the page and the table).
> - S + S is permitted. **X is compatible with nothing.**
> - **Blocking**: one waits, no error, no time limit by default.
>   **Deadlock**: a circle, the engine rolls back a victim, **error
>   1205**.
> - Locks: `sys.dm_tran_locks`. The session that blocks:
>   `blocking_session_id` in `sys.dm_exec_requests`.

Next: [Transaction isolation levels](/learn/performance/isolation-levels),
how much a reader sees and how much it waits.

## Key takeaways

- **ACID**: atomicity, consistency, isolation, durability. Locks give
  the isolation.
- A lock is on a **row**, a **page** or a **table**, with a mode:
  **S**, **U**, **X**, and intent locks above.
- **Blocking** ends when the first transaction ends. Keep transactions
  short.
- A **deadlock** is a circle. The engine ends it with a victim and
  error **1205**.
- How much a reader must wait for a writer depends on the **isolation
  level**. That is the next topic.
