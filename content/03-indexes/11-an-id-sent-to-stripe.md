---
title: "An identifier sent to another system: a Stripe payment"
lede: When the customer pays, your app must tell the payment provider which order the money is for, and the provider must tell you later that it was paid. Something must go out and come back. This lesson follows one payment through Stripe to see what that something must be.
quiz:
  - q: "Why must your app send an order reference to Stripe?"
    options:
      - Stripe needs it to calculate the price
      - So that when Stripe tells you later that a payment is complete, you know which order it is for
      - It is required by the database
    answer: 1
    why: The payment is done on the Stripe page. The only link between that payment and your row is the reference that you sent.
  - q: "You send the internal Id as the reference. Monday it is 1001, Tuesday 1450. What does someone who sees the two learn?"
    options:
      - Nothing
      - That you had about 450 orders in one day
      - The names of your customers
    answer: 1
    why: A number that goes up can be counted. Two references and their dates give your order volume.
  - q: "Your test database and your production database each have an order 1001. You send the Id to the payment provider. What is the problem?"
    options:
      - There is none
      - The reference 1001 means two different orders. It is not unique outside one database
      - Stripe refuses numbers
    answer: 1
    why: An IDENTITY value is unique in one table of one database. A UUID is unique in all of them.
  - q: "Stripe calls your webhook with the order code. Which statement finds the order with a seek?"
    options:
      - "UPDATE Orders SET Status = 'paid' WHERE OrderCode = @code"
      - "UPDATE Orders SET Status = 'paid' WHERE CAST(OrderCode AS VARCHAR(36)) = @code"
      - "UPDATE Orders SET Status = 'paid' WHERE CustomerName = @name"
    answer: 0
    why: OrderCode has a unique index, and the column is alone on its side, so the condition is SARGable. The CAST on the column makes the engine convert each row.
  - q: "Stripe can send the same webhook event more than one time. How do you make the update safe?"
    options:
      - Ignore all the webhooks
      - "Add AND Status = 'pending' so that the second delivery changes no row"
      - Delete the order and insert it again
    answer: 1
    why: The first delivery changes pending to paid. For the second one, no row passes the WHERE. The update is idempotent.
  - q: "What is the Idempotency-Key that you send with the Stripe request for?"
    options:
      - It encrypts the request
      - If your request is sent two times, Stripe does the work one time and gives the same answer
      - It is the password of your Stripe account
    answer: 1
    why: It is the lost reply of the last lesson, now between your API and Stripe. The same key means the same operation.
---

# An Identifier Sent to Another System: a Stripe Payment

[An identifier made anywhere](/learn/indexes/an-id-made-anywhere)
was about values that come **into** your database from many places. This
lesson is the other direction: a value that goes **out**.

## The problem to solve

The order is in the table. Now the customer must pay.

Your app does not take the card. It sends the customer to a page that
**Stripe** hosts, and Stripe takes the card there. Some seconds or
minutes later, Stripe calls your API: *a payment is complete*.

Which order? Stripe has no access to your database. It knows only what
you told it when you started the payment.

> You must give Stripe a **reference** to the order. Stripe keeps it and
> sends it back.

So the question of this lesson: **which value do you send?**

## Choice 1: send the Id

It is easy. The row has `Id = 1001`. Send 1001.

But the reference now lives outside your system. It is in the Stripe
dashboard, in the exports that your accountant gets, in the emails and
receipts that mention it, and in the logs of each system that touches the
payment.

![Left: you send the Id. Monday the reference is order 1001, Tuesday it is order 1450. It can be counted, it can be guessed, and it is not unique outside one database. Right: you send the code. Two random values with no relation.](stripe-1-what-it-tells.svg)

| The Id tells them | How |
|---|---|
| **How many orders you have** | Order 1001 on Monday, order 1450 on Tuesday: 449 orders in a day. A competitor who places one order each week can draw the growth of your business. |
| **Which order is next** | 1451. If some page or API answers to a number, they know which numbers to try. |
| **Nothing certain about which order** | Your test database has an order 1001 too. So does the old database from before the migration. Outside one database, "1001" is not one order. |

There is a fourth problem, and it is yours, not theirs. When you move to
a new database, bring two shops together, or restore a backup, the Ids
can change. Each system outside that has the old number now points to the
wrong order, or to none.

> An `Id` is a **storage detail**. It says where a row is in one table of
> one database. It is not a name for the order.

## Choice 2: send the code

`OrderCode = 550e8400-e29b-…`

| | The Id | The code |
|---|---|---|
| Can be counted | Yes | No |
| Can be guessed | Yes | No |
| Unique outside one database | No | Yes |
| Changes when you move the data | Possibly | No. It is a column that you copy. |

## One payment, step by step

The table gets two more columns: the state of the order, and the name
that **Stripe** gives to its side.

```sql
CREATE TABLE Orders
(
    Id              BIGINT IDENTITY(1, 1) NOT NULL
                    CONSTRAINT PK_Orders PRIMARY KEY,
    OrderCode       UNIQUEIDENTIFIER NOT NULL
                    CONSTRAINT UQ_Orders_OrderCode UNIQUE,
    CustomerName    VARCHAR(100),
    TotalCents      INT NOT NULL,
    Status          VARCHAR(20) NOT NULL
                    CONSTRAINT DF_Orders_Status DEFAULT 'pending',
    StripeSessionId VARCHAR(255) NULL
);
```

![The round trip. Step 1: the API creates a Checkout Session with the order code as client_reference_id. Step 2: Stripe sends back the session id and the payment page. The customer pays. Step 3: Stripe calls the webhook with the same code. Step 4: the API finds the order by the code and marks it paid.](stripe-2-round-trip.svg)

Press play.

```flow
{
  "title": "Animation: one payment",
  "actors": [
    { "id": "c", "label": "The customer", "icon": "user" },
    { "id": "a", "label": "Your API", "icon": "log" },
    { "id": "d", "label": "Your database", "icon": "database" },
    { "id": "s", "label": "Stripe", "icon": "log" }
  ],
  "steps": [
    { "title": "The order is in the table.", "text": "Id 1001, code 550e8400-…, 24.50, pending.", "focus": "d",
      "status": { "d": { "text": "1001 · pending", "tone": "info" } } },
    { "title": "1. The API asks Stripe for a payment page.", "text": "It sends the amount, and the order code as client_reference_id. Not the Id.", "from": "a", "to": "s", "label": "code 550e8400-…",
      "status": { "s": { "text": "session cs_test_a1B2…", "tone": "info" } } },
    { "title": "2. Stripe sends back its own name and a page address.", "from": "s", "to": "a", "label": "cs_test_a1B2… + url" },
    { "title": "The API saves the Stripe name in the order row.", "text": "Now each side has the name that the other side uses.", "from": "a", "to": "d", "label": "StripeSessionId",
      "status": { "d": { "text": "1001 · pending · cs_test_a1B2…", "tone": "info" } } },
    { "title": "The customer goes to the Stripe page and pays.", "text": "Your API is not part of this step. It can take seconds or minutes.", "from": "c", "to": "s", "label": "card",
      "status": { "s": { "text": "paid", "tone": "ok" } } },
    { "title": "3. Stripe calls your webhook.", "text": "Event checkout.session.completed. In it: client_reference_id = 550e8400-…", "from": "s", "to": "a", "label": "code 550e8400-…" },
    { "title": "4. The API finds the order by the code.", "text": "A seek in the unique index on OrderCode. Then it marks the order paid.", "from": "a", "to": "d", "label": "UPDATE … WHERE OrderCode",
      "status": { "d": { "text": "1001 · paid", "tone": "ok" } } },
    { "title": "The Id 1001 was in none of the messages.", "focus": "d" }
  ]
}
```

### Step 1 and 2: start the payment

The API code, in TypeScript:

```ts
import Stripe from 'stripe';

const stripe = new Stripe(process.env.STRIPE_SECRET_KEY!);

const session = await stripe.checkout.sessions.create(
  {
    mode: 'payment',
    client_reference_id: order.orderCode,          // your name for the order
    metadata: { order_code: order.orderCode },
    line_items: [
      {
        quantity: 1,
        price_data: {
          currency: 'aud',
          unit_amount: order.totalCents,            // 2450 = 24.50
          product_data: { name: 'Food order' },
        },
      },
    ],
    success_url: `https://example.com/orders/${order.orderCode}`,
  },
  { idempotencyKey: `checkout-${order.orderCode}` } // safe to retry
);
```

Three places use the code. Each one for a reason.

| Where | Why |
|---|---|
| `client_reference_id` | The field that Stripe gives you for **your** reference. It comes back in the webhook. |
| `success_url` | The address the customer goes to after they pay. It is in the address bar of the browser, so it must not have the Id. |
| `idempotencyKey` | The lost reply of the last lesson, between your API and Stripe. If this request is sent two times with the same key, Stripe makes **one** session and gives the same answer. Stripe keeps a key for at least 24 hours. |

Then the API keeps the name that Stripe gave:

```sql
UPDATE Orders
SET StripeSessionId = @SessionId     -- 'cs_test_a1B2…'
WHERE OrderCode = @OrderCode;
```

Now there are two names, and each side stores the name of the other:

| | Stripe has | You have |
|---|---|---|
| Your name for the order | `client_reference_id` | `OrderCode` |
| The name Stripe uses for the payment | `id` (`cs_test_…`) | `StripeSessionId` |

### Step 3 and 4: the payment comes back

```ts
app.post('/webhooks/stripe', async (req, res) => {
  // 1. Make sure the call is from Stripe.
  const event = stripe.webhooks.constructEvent(
    req.body,                               // the raw body, not parsed
    req.headers['stripe-signature'] as string,
    process.env.STRIPE_WEBHOOK_SECRET!
  );

  // 2. Read your code out of the event.
  if (event.type === 'checkout.session.completed') {
    const session = event.data.object;
    if (session.payment_status === 'paid') {
      await markOrderPaid(session.client_reference_id!);
    }
  }

  res.sendStatus(200);
});
```

And the statement that `markOrderPaid` runs:

```sql
UPDATE Orders
SET Status = 'paid'
WHERE OrderCode = @OrderCode
  AND Status = 'pending';
```

Read this statement with all that you know from this section.

| Part | What you know about it |
|---|---|
| `WHERE OrderCode = @OrderCode` | `OrderCode` has a unique nonclustered index. The column is alone on its side. The condition is [SARGable](/learn/indexes/sargable): a **seek**. |
| The seek gives one entry | The entry holds the code and the `Id`. With the `Id`, the engine seeks in the clustered index and has the row. Two seeks, a small number of pages, with 100 rows or 100 million. |
| `AND Status = 'pending'` | Stripe can send the same event **more than one time**. The first delivery changes the row. For the second one, no row passes. The update is **idempotent**. |

> [!WARNING]
> Without the index on `OrderCode`, this update is a scan of the full
> `Orders` table for **each payment**. The table grows with each order,
> so each payment is slower than the one before.

> [!IMPORTANT]
> The first step of the webhook is the signature check. Anyone can send a
> POST to your webhook address. The code is hard to guess, but it is not
> a secret: it is in the address bar of the customer. The signature is
> what proves that the event is from Stripe.

## Do you need an index on StripeSessionId?

The rule of this section: an index for the queries that you run often,
and no more.

| Query | How often | Index? |
|---|---|---|
| Find the order for a webhook, by `OrderCode` | Each payment | Yes. You have it, from the `UNIQUE` constraint. |
| Find the order for a Stripe session id, by `StripeSessionId` | When someone from support has a Stripe page open and wants the order | Only if this becomes a daily job. Until then, no. |

Each index is a write on each insert. `StripeSessionId` is there so that
a person can go from one system to the other. That does not need a seek.

## What the customer sees

The customer wants something to say on the phone: "my order is …". A UUID
of 36 characters is not that, and the Id must not be shown.

Many apps add a third value for people: a short code like `FB-7K2M9`. It
is a display value. It can have a unique index if support searches by it.
It does not replace the other two:

| Value | For | Example |
|---|---|---|
| `Id` | The database | 1001 |
| `OrderCode` | Systems: your API, Stripe, partners | 550e8400-e29b-… |
| A short display code | People | FB-7K2M9 |

Add it when you need it. Not before.

## Key takeaways

- A payment is done on the page of the provider. The **reference that
  you send** is the only link back to your row.
- A reference that leaves your system is **public**. An `Id` that goes up
  can be **counted** and **guessed**, and it is **not unique** outside
  one database.
- Send the **code**: `client_reference_id` in a Stripe Checkout Session.
  Keep the name that Stripe gives (`cs_…`) in your row.
- The webhook brings the code back. `UPDATE … WHERE OrderCode = @code`
  is a **seek** in the unique index, then a seek in the clustered index.
- Without that index, each payment scans the table.
- Stripe can deliver an event more than one time. `AND Status =
  'pending'` makes the update **idempotent**.
- The **idempotency key** makes your request to Stripe safe to send
  again.
- Check the **signature** of each webhook. A code is not a secret.
- Do not index `StripeSessionId` until a frequent query needs it.
