---
title: "Two identifiers: an internal Id and a public code"
lede: A row can have two identifiers. A small number that goes up, for the database. A random code, for the people and the systems outside. This lesson shows the design, why you would use it, and why you would not.
quiz:
  - q: "In the two-identifier design, which column is the clustered index?"
    options:
      - The random public code
      - The internal Id that goes up
      - The two columns together
    answer: 1
    why: The clustered key decides where each new row goes. An Id that goes up puts each new row on the last page.
  - q: "OrderCode has a UNIQUE constraint. You also run CREATE UNIQUE INDEX on OrderCode. What is the result?"
    options:
      - The lookups are two times faster
      - Two indexes that do the same job. Each insert writes to the two of them
      - An error. It is not permitted
    answer: 1
    why: The constraint made a unique index already. A second one gives no benefit and makes each write slower.
  - q: "The API gets a request with an OrderCode. How does the engine find the row?"
    options:
      - It scans the table
      - It seeks in the index on OrderCode, gets the Id, then seeks in the clustered index
      - It seeks in the clustered index directly
    answer: 1
    why: The nonclustered index on OrderCode holds the code and the clustered key. That key takes the engine to the row.
  - q: "Your API uses a random code and not the number 1001. Is the authorization check still necessary?"
    options:
      - No. A random code cannot be guessed
      - Yes. A code that is hard to guess is not a permission
      - Only for administrators
    answer: 1
    why: A code can leak in a log, a link or an email. The API must always make sure that the user owns the order.
  - q: "When is BIGINT IDENTITY alone the better design?"
    options:
      - When there is no real need for a public, hard-to-guess or made-anywhere identifier
      - Never
      - Only for tables with less than 100 rows
    answer: 0
    why: A second identifier is one more column and one more index on each insert. Add it when you have a reason.
---

# Two Identifiers: an Internal Id and a Public Code

[Random keys](/learn/indexes/random-keys) ended with three ways
out. The third one was: keep the random UUID, but do not cluster on it.

This lesson is that idea as a full design. You see it in many
applications.

## The idea

The database and the world outside want different things from an
identifier.

| | The database wants | The world outside wants |
|---|---|---|
| Size | Small | Not important |
| Order | Goes up | Random, so that it cannot be guessed |
| Who makes it | The database | Possibly an app or a different service |

One column cannot be the two things. So use two columns.

![One order row with two identifiers. Left: the Id, a BIGINT IDENTITY that goes up and is the clustered index, used inside the database. Right: the OrderCode, a random UNIQUEIDENTIFIER with a unique nonclustered index, used by the API and the customer.](twoids-1-inside-and-outside.svg)

## The table

```sql
CREATE TABLE Orders
(
    Id           BIGINT IDENTITY(1, 1) NOT NULL
                 CONSTRAINT PK_Orders PRIMARY KEY,
    OrderCode    UNIQUEIDENTIFIER NOT NULL
                 CONSTRAINT DF_Orders_OrderCode DEFAULT NEWID()
                 CONSTRAINT UQ_Orders_OrderCode UNIQUE,
    CustomerName VARCHAR(100)
);
```

You created no index. The table has two:

| Column | The constraint | The index it makes |
|---|---|---|
| `Id` | `PRIMARY KEY` | Unique **clustered**. The table is stored in the order of `Id`. |
| `OrderCode` | `UNIQUE` | Unique **nonclustered**. A narrow list: code → `Id`. |

`DEFAULT NEWID()` lets the database make the code. Your application can
also make it and send it in the `INSERT`. The two ways are correct.

> [!WARNING]
> Do not add `CREATE UNIQUE INDEX … ON Orders (OrderCode)` to this table.
> The `UNIQUE` constraint made that index already. A second one does the
> same job, and each insert must write to the two of them.

## What each insert does

| Structure | Where the new entry goes |
|---|---|
| The clustered index on `Id` | The **last page**. The Id goes up. No split. |
| The nonclustered index on `OrderCode` | A **random** page of that index. |

So the random inserts did not go away. They moved to a small index: an
entry there is 16 bytes of code and 8 bytes of Id, not the full row. A
split moves much less data, and the table itself stays in order.

## How the API finds an order

The customer sends the code. The engine does the seek and the lookup that
you know from [Inside an index](/learn/indexes/inside-an-index).

```flow
{
  "title": "Animation: GET /orders/550e8400-…",
  "actors": [
    { "id": "a", "label": "The API", "icon": "user" },
    { "id": "n", "label": "Index on OrderCode", "icon": "log" },
    { "id": "c", "label": "Clustered index on Id (the table)", "icon": "database" }
  ],
  "steps": [
    { "title": "The API has the code from the request.", "text": "WHERE OrderCode = '550e8400-…'", "focus": "a" },
    { "title": "The engine seeks in the index on OrderCode.", "text": "A few pages. The entry says: this code is Id 1001.", "from": "a", "to": "n", "label": "seek the code",
      "status": { "n": { "text": "550e8400-… → Id 1001", "tone": "ok" } } },
    { "title": "With the Id, it seeks in the clustered index.", "text": "A few pages more. The leaf page has the full row.", "from": "n", "to": "c", "label": "Id 1001",
      "status": { "c": { "text": "the row", "tone": "ok" } } },
    { "title": "The row goes back to the API.", "text": "Two seeks. No scan.", "from": "c", "to": "a", "label": "the order" },
    { "title": "The API makes sure that this user owns the order.", "text": "Only then does it send the order to the customer.", "focus": "a",
      "status": { "a": { "text": "authorization check", "tone": "warn" } } }
  ]
}
```

Inside the database, the other tables use the `Id`. An `OrderItems` table
has a foreign key `OrderId BIGINT`, 8 bytes, not the 16-byte code.

## Why a public code

### 1. The number can be guessed

An API that shows `orderId: 1001` tells the user that `1002` and `1003`
exist. The user can ask for them. A random code gives no such hint.

> [!IMPORTANT]
> A code that is hard to guess is **not a permission**. A code can leak in
> a link, a log or an email. The API must always make sure that the user
> owns the order.

### 2. It can be made anywhere

`IDENTITY` comes from one counter in one database, and only at the
`INSERT`. A UUID can be made by a phone, a service or the database,
before the `INSERT`, and the values do not collide.

This is what lets an app send an order two times and get one order. It
has its own lesson:
[An identifier made anywhere](/learn/indexes/an-id-made-anywhere).

### 3. It can go to other systems

When you send an order reference to a payment provider or a partner, the
code tells them nothing about your numbering: not how many orders you
have, and not which one is next.

The lesson
[An identifier sent to another system](/learn/indexes/an-id-sent-to-stripe)
follows one payment through Stripe and back.

## The trade

| | `BIGINT IDENTITY` | `UNIQUEIDENTIFIER` |
|---|---|---|
| Size | 8 bytes | 16 bytes |
| Order | Goes up | Usually random |
| Can be guessed | Yes | No |
| Made by | The database | The database or the app |
| Indexes | Smaller | Larger |

## When not to do it

A second identifier is not free:

- One more column in each row.
- One more index, so one more write for each insert.
- Code that must convert between the two.

If nothing outside the database sees the identifier, or if a number that
can be guessed is not a problem, use `BIGINT IDENTITY` alone. Add the
public code when you have one of the three reasons above.

> [!NOTE]
> You can also write the design the other way: `PRIMARY KEY NONCLUSTERED`
> on `OrderCode`, and `CREATE UNIQUE CLUSTERED INDEX` on `Id`. The storage
> is the same. The difference is which column the foreign keys of other
> tables point to. With `Id` as the primary key, they point to the small
> one.

## Key takeaways

- One row can have **two identifiers**: an internal `Id` and a public
  code.
- The `Id` is `BIGINT IDENTITY` and is the **clustered** index. New rows
  go to the last page.
- The code is a `UNIQUEIDENTIFIER` with a **unique nonclustered** index.
  The random inserts go into that small index, not into the table.
- A `PRIMARY KEY` or `UNIQUE` constraint makes its index. Do not create a
  second index on the same column.
- A request by code is **two seeks**: the code index gives the Id, the
  clustered index gives the row.
- Foreign keys of other tables use the small `Id`.
- A random code is not a permission. **Always check authorization.**
- Do not add the second identifier by default. It costs a column, an
  index and a write.
