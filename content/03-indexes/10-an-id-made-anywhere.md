---
title: "An identifier made anywhere"
lede: An IDENTITY number is given to you by one database, after the INSERT. A UUID is made by the one who needs it, before the INSERT. In a real ordering app, that difference decides if a lost reply gives you one order or two.
quiz:
  - q: "When does an order get its IDENTITY value?"
    options:
      - When the customer opens the app
      - When the database does the INSERT
      - When the API gets the request
    answer: 1
    why: The counter is in the database. Before the INSERT, the order has no Id.
  - q: "The app sends an order. The INSERT is done, but the reply is lost. The app sends the order again. The only identifier is IDENTITY. What is in the table?"
    options:
      - One order
      - Two orders, with two different Ids
      - No order
    answer: 1
    why: The second request looks like a new order. The database gives it the next number.
  - q: "How does a code made by the app stop the duplicate?"
    options:
      - The retry has the same code, and the UNIQUE constraint does not permit a second row with it
      - The app does not send the order again
      - The database deletes the first order
    answer: 0
    why: The same order has the same code. The API sees that the code exists and sends back the order that is there.
  - q: "Two databases each have an Orders table with IDENTITY. You bring the rows into one table. What is the problem?"
    options:
      - There is none
      - The two have an order 1001. The Ids collide
      - IDENTITY values cannot be copied
    answer: 1
    why: Each database has its own counter, and the two counters give the same numbers. UUIDs made in two places do not collide.
  - q: "An operation is idempotent. What does that mean?"
    options:
      - It is very fast
      - It can be done only one time
      - To do it two times has the same result as to do it one time
    answer: 2
    why: A request with a code that the server has seen before changes nothing. So a retry is safe.
  - q: "What must the Orders table have, so that the code can stop a duplicate?"
    options:
      - A UNIQUE constraint (or a unique index) on the code
      - A clustered index on the code
      - A foreign key on the code
    answer: 0
    why: Without the rule, the second INSERT works and you have two rows with the same code. The constraint is what makes the database refuse.
---

# An Identifier Made Anywhere

[Two identifiers](/learn/indexes/two-identifiers) gave three
reasons for a public code. The second one was one sentence: *it can be
made anywhere*. This lesson is that sentence, slowly.

> [!NOTE]
> This lesson and the next one are about application design. They are
> here because they explain why real tables have a UUID column with a
> unique index. The exam asks about the index, not about the app.

## The app

A food ordering app. Four parts:

| Part | What it does |
|---|---|
| **The mobile app** | The customer picks food and taps *Place order*. |
| **The API** | Gets the request and talks to the database. |
| **The database** | Has the `Orders` table. |
| **A kiosk service** | A screen in the shop that also makes orders. It has its own small database for when the internet is down. |

## Background: where an IDENTITY number comes from

```sql
INSERT INTO Orders (CustomerName) VALUES ('Asha');
```

The database has a counter for the table. At the `INSERT`, it takes the
next number, puts it in the row, and adds 1 to the counter.

So an `IDENTITY` value has two properties:

- It exists **only after the `INSERT`**. Before that, the order has no
  Id.
- It comes from **one counter in one database**.

A UUID is different. It is a random number of 122 bits. A phone, a
server or the database can make one, with no question to anyone. The
chance that two of them are the same is so small that you can ignore it.

![Left: IDENTITY. One counter in the database. The mobile app, the web service and the kiosk service must each ask to get an Id. Right: UUID. Each of the three makes its own value and sends it to the database.](anywhere-1-who-makes-it.svg)

Two problems come from the two properties. One for each.

## Problem 1: the lost reply

The customer is on a train. The connection is bad. They tap *Place
order*.

Press play.

```flow
{
  "title": "Animation: the database makes the Id",
  "counter": { "label": "Orders in the table", "expected": 1 },
  "actors": [
    { "id": "m", "label": "The mobile app", "icon": "user" },
    { "id": "a", "label": "The API", "icon": "log" },
    { "id": "d", "label": "The database", "icon": "database" }
  ],
  "steps": [
    { "title": "The customer taps Place order.", "text": "The app sends: 1 burger, 1 juice, for Asha.", "from": "m", "to": "a", "label": "new order", "count": 0 },
    { "title": "The API does the INSERT.", "text": "The database gives the order Id 1001.", "from": "a", "to": "d", "label": "INSERT", "count": 1,
      "status": { "d": { "text": "order 1001", "tone": "ok" } } },
    { "title": "The reply does not get to the phone.", "text": "The train is in a tunnel. The app waits, and then it gives up.", "from": "a", "to": "m", "label": "reply lost",
      "status": { "m": { "text": "no reply · failed?", "tone": "bad" } } },
    { "title": "The app does not know. It sends the order again.", "text": "From the phone, a lost request and a lost reply look the same.", "from": "m", "to": "a", "label": "new order (again)" },
    { "title": "The API does the INSERT again.", "text": "This request has nothing that says: I am order 1001. The database gives it Id 1002.", "from": "a", "to": "d", "label": "INSERT", "count": 2,
      "status": { "d": { "text": "orders 1001 and 1002", "tone": "bad" } } },
    { "title": "Two orders. Two burgers. Possibly two payments.", "focus": "d",
      "status": { "m": { "text": "sees one order", "tone": "warn" } } }
  ]
}
```

The problem is not the network. Networks lose replies. The problem is
that the order had **no name before the `INSERT`**. The second request
could not say "it is me again".

Now the app makes the code. It does this **one time**, when the customer
taps, and it keeps the code for each retry.

```flow
{
  "title": "Animation: the app makes the code",
  "counter": { "label": "Orders in the table", "expected": 1 },
  "actors": [
    { "id": "m", "label": "The mobile app", "icon": "user" },
    { "id": "a", "label": "The API", "icon": "log" },
    { "id": "d", "label": "The database", "icon": "database" }
  ],
  "steps": [
    { "title": "The customer taps. The app makes a code.", "text": "550e8400-… The order has a name before the request leaves the phone.", "focus": "m", "count": 0,
      "status": { "m": { "text": "code 550e8400-…", "tone": "info" } } },
    { "title": "The app sends the order with the code.", "from": "m", "to": "a", "label": "order 550e8400-…" },
    { "title": "The API does the INSERT.", "text": "The row gets Id 1001 from the database, and the code from the app.", "from": "a", "to": "d", "label": "INSERT", "count": 1,
      "status": { "d": { "text": "1001 · 550e8400-…", "tone": "ok" } } },
    { "title": "The reply is lost.", "from": "a", "to": "m", "label": "reply lost",
      "status": { "m": { "text": "no reply · failed?", "tone": "warn" } } },
    { "title": "The app sends again. The same code.", "from": "m", "to": "a", "label": "order 550e8400-…" },
    { "title": "The INSERT fails. The code exists.", "text": "The UNIQUE constraint on OrderCode does not permit a second row.", "from": "a", "to": "d", "label": "INSERT", "count": 1,
      "status": { "d": { "text": "refused: duplicate", "tone": "ok" } } },
    { "title": "The API reads the order that exists and sends it back.", "text": "The phone gets its answer. One order.", "from": "a", "to": "m", "label": "order 550e8400-… OK",
      "status": { "m": { "text": "order placed", "tone": "ok" } } }
  ]
}
```

![Top: the database makes the Id, the reply is lost, the app sends again, and a second order with Id 1002 is made. Bottom: the app makes the code first, sends again with the same code, and the unique constraint stops the second row.](anywhere-2-lost-reply.svg)

> **Idempotent**: an operation is idempotent when to do it two times has
> the same result as to do it one time.

*Place order with code 550e8400* is idempotent. *Place order* is not.

### What the database does

The work is done by the constraint from the last lesson:

```sql
OrderCode UNIQUEIDENTIFIER NOT NULL
          CONSTRAINT UQ_Orders_OrderCode UNIQUE
```

The API sends the code that it got from the app:

```sql
INSERT INTO Orders (OrderCode, CustomerName)
VALUES (@OrderCode, @CustomerName);
```

| Attempt | What the engine does | Result |
|---|---|---|
| First | Seeks `@OrderCode` in the unique index. Not there. Inserts. | 1 row |
| Retry | Seeks `@OrderCode` in the unique index. **It is there.** | Error 2627: violation of UNIQUE KEY constraint |

The API catches error 2627. It is not a failure. It means "you have this
order already". So the API reads the row and sends it back:

```sql
SELECT Id, OrderCode, Status
FROM Orders
WHERE OrderCode = @OrderCode;
```

Look at what the index does here. It is not only for speed. The unique
index is **the thing that makes the duplicate impossible**, and the seek
makes the check fast with millions of orders.

> [!IMPORTANT]
> The code must be made **one time for each order**, not one time for
> each request. If the app makes a new code for the retry, you are back
> to two orders.

## Problem 2: two counters

The kiosk in the shop has its own small database, so that it works when
the internet is down. Each night it sends its orders to the main
database.

| Main database | Kiosk database |
|---|---|
| Order **1001**: Asha, burger | Order **1001**: Ben, salad |
| Order **1002**: Chen, pizza | Order **1002**: Dina, soup |

Two counters. Each one started at 1. Now two different orders have the
Id 1001.

| What you want to do | With the Id | With the code |
|---|---|---|
| Copy the kiosk orders into the main table | Collision. You must give the rows new Ids, and repair each row that points to them. | No collision. Each row gets a new `Id` from the main counter, and keeps its code. |
| Send the same batch two times by accident | The orders are inserted two times. | The unique constraint refuses the second batch. |
| Talk about "the order of Ben" in the two systems | 1001 here, a different number there. | The same code in the two. |

Each maker has its own UUIDs, and they do not collide. There is no
counter to share.

## A smaller benefit: the name before the row

With `IDENTITY`, to put an order and its items in the database, the API
must insert the order, **read the new Id back**, and then insert the
items with it.

With a code, the API knows the name of the order before the first
`INSERT`. It can write a log line, put a message on a queue for the
kitchen, and tell the app which order to show, all with the same code,
before the database gave an answer.

## What does not change

- The row still has its `Id BIGINT IDENTITY`. The database makes it at
  the `INSERT`, and it is the clustered index. The app does not need it.
- The other tables still use the `Id` in their foreign keys.
- The code is still random. It still goes into its own small index, as
  you saw in [Two identifiers](/learn/indexes/two-identifiers).

## Key takeaways

- An `IDENTITY` value exists only **after the `INSERT`**, and it comes
  from **one counter in one database**.
- A UUID can be made by the **app, a service or the database**, before
  the `INSERT`, and the values do not collide.
- A lost reply plus a retry gives **two orders** when the order has no
  name before the `INSERT`.
- If the app makes the code one time and sends it with each retry, the
  **`UNIQUE` constraint** refuses the second row. The request is
  **idempotent**.
- Error **2627** on the retry means "this order exists". The API reads
  it and sends it back.
- Two databases with `IDENTITY` give the same numbers. Their rows
  collide when you bring them together. Codes do not.
- The unique index does two jobs: it makes the duplicate impossible, and
  it makes the check a seek.
