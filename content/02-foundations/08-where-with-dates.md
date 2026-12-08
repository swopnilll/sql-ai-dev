---
title: "WHERE with dates: a date is a number, and the text is your problem"
lede: Inside the database, a date has no format. It is a number. The format exists only in the text you type, and the same text can mean two different days.
quiz:
  - q: "WHERE SellStartDate = '07/01/2005'. Which day is this?"
    options:
      - 1 July 2005, always
      - 7 January 2005, always
      - It depends on the language and date format settings of the session
    answer: 2
    why: The text has no year-first order, so the session settings decide. With mdy it is 1 July. With dmy it is 7 January.
  - q: Which date literal means the same day for each data type and each session setting?
    options:
      - "'2005-07-01'"
      - "'20050701'"
      - "'07/01/2005'"
    answer: 1
    why: Eight digits with no separators are always read as year, month, day. The form with hyphens is safe for the newer types, but the older datetime type can read it as year, day, month.
  - q: How does the engine store a datetime value?
    options:
      - As the text that you typed
      - As numbers. A count of days and a count of time units after midnight
      - As text in the format of the server
    answer: 1
    why: No format is stored. The text is converted to numbers one time, and the comparison is between numbers.
  - q: An order was saved at 14:30 on 1 July 2005, in a datetime column. Does WHERE OrderDate = '20050701' find it?
    options:
      - Yes
      - No. The literal means midnight exactly, and 14:30 is not midnight
      - Only with a British session
    answer: 1
    why: A date with no time is 00:00:00. To get the full day, ask for a range. From the day, up to but not including the next day.
  - q: With the default setting, which year is the date '01/07/55'?
    options:
      - 1955
      - 2055
      - An error
    answer: 0
    why: The two digit year cutoff is 2049. The years 50 to 99 are read as 1950 to 1999, and 00 to 49 as 2000 to 2049. Write four digits and the question does not exist.
---

# WHERE with Dates

The column `SellStartDate` says when a product went on sale. You want the
products from 1 July 2005.

A date is not typed as a number, and there is no special sign for it. You
write it as a **string literal**, in single quotation marks, and the engine
converts it.

```sql
SELECT ProductID, Name, SellStartDate
FROM SalesLT.Product
WHERE SellStartDate = '20050701';
```

That conversion is where the problems are.

## The same text, two different days

![The text 07/01/2005 is read as 1 July in a session with month-day-year order, and as 7 January in a session with day-month-year order.](date-1-same-text-two-days.svg)

Each connection to the database is a **session**, and each session has a date
order: `mdy`, `dmy` or `ymd`. It comes from the language of the login, and a
statement can change it:

```sql
SET DATEFORMAT dmy;
```

Press play. One query, two sessions.

```flow
{
  "title": "WHERE SellStartDate = '07/01/2005'",
  "actors": [
    { "id": "us", "label": "Session: mdy", "icon": "server" },
    { "id": "q", "label": "The same query", "icon": "user" },
    { "id": "uk", "label": "Session: dmy", "icon": "server" }
  ],
  "steps": [
    { "title": "The text has three numbers.", "text": "07, 01 and 2005. The year is clear. Which of the other two is the month?", "focus": "q",
      "status": { "q": { "text": "'07/01/2005'", "tone": "info" } } },
    { "title": "A session with mdy reads month, then day.", "from": "q", "to": "us", "label": "'07/01/2005'",
      "status": { "us": { "text": "Month 07, day 01", "tone": "info" } } },
    { "title": "It looks for 1 July 2005.", "text": "The products are there.", "from": "us", "to": "q", "label": "rows",
      "status": { "us": { "text": "1 July 2005: rows found", "tone": "ok" } } },
    { "title": "A session with dmy reads day, then month.", "text": "The same text. A developer in a different country, or a server with a different language.", "from": "q", "to": "uk", "label": "'07/01/2005'",
      "status": { "uk": { "text": "Day 07, month 01", "tone": "warn" } } },
    { "title": "It looks for 7 January 2005.", "text": "No product started on that day. No rows. And no error.", "from": "uk", "to": "q", "label": "0 rows",
      "status": { "uk": { "text": "7 January 2005: 0 rows", "tone": "bad" } } },
    { "title": "The query is not wrong in one place and correct in the other.", "text": "It is ambiguous in the two places. It only happens to work in one.", "focus": "q",
      "status": { "q": { "text": "Works on my machine", "tone": "bad" } } }
  ]
}
```

No error is the dangerous part. A wrong date gives an empty result or, worse,
the rows of a different day.

## Write the date so that it has one meaning

Put the largest unit first: **year, month, day**.

| You write | `date`, `datetime2` | `datetime` (the older type) |
|---|---|---|
| `'20050701'` | **Safe** | **Safe** |
| `'2005-07-01T14:30:00'` | **Safe** | **Safe** |
| `'2005-07-01'` | Safe | **Not safe.** With `dmy` it is read as year, day, month: 7 January |
| `'07/01/2005'`, `'07-01-2005'` | Not safe | Not safe |
| `'July 01 2005'` | Depends on the language | Depends on the language |

> [!WARNING]
> `'2005-07-01'` looks like the safe international form, and for the newer
> types it is. But `SellStartDate` in the sample database is a `datetime`
> column, and for that older type the hyphen form follows the session setting.
> The form with **no separators**, `'20050701'`, is safe for all types. Use it
> as your habit.

For a date with a time, put a `T` between them: `'2005-07-01T14:30:00'`. This
is the ISO 8601 format, and it is safe for all types.

## Never write a year with two digits

```sql
WHERE BirthDate = '01/07/55'       -- 1955 or 2055?
```

The server has a setting for this, the **two digit year cutoff**. The default
is 2049:

| Two digits | Read as |
|---|---|
| `00` to `49` | 2000 to 2049 |
| `50` to `99` | 1950 to 1999 |

```sql
SELECT name, value
FROM sys.configurations
WHERE name = 'two digit year cutoff';
```

So `55` is 1955 today. A mortgage that ends in 2055 is already a real date,
and the setting can be changed. Then the same text means a different century.
Write four digits, and the setting has nothing to decide.

## What the engine stores: numbers

Here is the part that makes all of this clear. Inside the database, a date
has **no format**. There are no slashes and no hyphens, and no month names.

![A datetime value is stored as two numbers: the days after 1 January 1900, and the time after midnight. The text exists only on the way in and on the way out.](date-2-stored-as-numbers.svg)

A `datetime` value is 8 bytes: two whole numbers.

| Part | What it counts | For 1 July 2005, 00:00 |
|---|---|---|
| First 4 bytes | Days after 1 January 1900 | `38532` |
| Last 4 bytes | Time units after midnight (300 in a second) | `0` |

So the format is never a property of the data. It exists in two places only:
in the text **you type**, and in the text your **tool shows**. Press play.

```flow
{
  "title": "From the text to the rows",
  "counter": { "label": "Text conversions", "expected": 1 },
  "actors": [
    { "id": "q", "label": "Your query", "icon": "user" },
    { "id": "c", "label": "Convert the literal", "icon": "server" },
    { "id": "t", "label": "Column: numbers", "icon": "database" }
  ],
  "steps": [
    { "title": "You send a string literal.", "from": "q", "to": "c", "label": "'20050701'", "count": 0,
      "status": { "t": { "text": "38532 · 38532 · 38897 · 39262 …", "tone": "info" } } },
    { "title": "The engine converts the text, one time.", "text": "Before it reads any row. This is the only moment where the format matters.", "focus": "c", "count": 1,
      "status": { "c": { "text": "day 38532, time 0", "tone": "ok" } } },
    { "title": "Now it compares numbers with numbers.", "text": "The column is not converted. So an index on the column can be used: a seek.", "from": "c", "to": "t", "label": "= 38532 · 0",
      "status": { "t": { "text": "Match on 38532", "tone": "ok" } } },
    { "title": "The rows come back, as numbers.", "from": "t", "to": "q", "label": "rows" },
    { "title": "Your tool turns the numbers into text again.", "text": "TablePlus shows 2005-07-01 00:00:00. A different tool can show 01/07/2005. The data is the same.", "focus": "q",
      "status": { "q": { "text": "2005-07-01 00:00:00.000", "tone": "ok" } } }
  ]
}
```

## The time trap

A date with no time means **midnight exactly**: `00:00:00`.

In the sample table, each `SellStartDate` is at midnight, so `=` works. Real
tables are different. An order has the time when the customer pressed *Pay*.

![An equals test matches one instant, midnight. An order at 14:30 is on the same day but is not equal. A range from the day to the next day gets the full day.](date-3-the-full-day.svg)

To get a full day, ask for a range: from the day, up to **but not including**
the next day.

```sql
-- All orders of 1 July 2005, at any time.
WHERE OrderDate >= '20050701'
  AND OrderDate <  '20050702'
```

`AND` joins two predicates. It has its own lesson. The pattern is worth
knowing now, because it is the most used date filter in real code.

> [!IMPORTANT]
> Do not put the column inside a function to remove the time:
> `WHERE YEAR(OrderDate) = 2005` must calculate the year of each row, and the
> index on the column cannot help. You saw the rule in
> [the last lesson](07-where.md): keep the column alone on its side. The range
> does the same job and can seek.

## In an app with an ORM

The business cases are everywhere: *orders of today*, *the report for July*,
*members who joined this year*.

In NestJS you do not send text. You send a JavaScript `Date`:

```ts
const from = new Date('2005-07-01T00:00:00Z');
const to   = new Date('2005-07-02T00:00:00Z');

this.orderRepo.findBy({
  orderDate: And(MoreThanOrEqual(from), LessThan(to)),
});
```

The driver sends the two values as **typed date parameters**, not as text.
There is no format, so there is nothing to read wrongly. All of the first
half of this lesson cannot happen.

What stays is the time zone. Two things to know:

- A JavaScript `Date` is an instant in UTC. A `datetime` column has no time
  zone at all. Decide one rule for the app, usually *store UTC*, and keep to
  it.
- `new Date(2005, 6, 1)` is **1 July**. Months start at 0 in JavaScript. This
  causes more wrong reports than any database setting.

The date format problem comes back where people write SQL by hand: scripts,
reports, migrations, and a query typed into TablePlus at 2 AM. There, use
`'20050701'`.

## Key takeaways

- You write a date as a **string literal**. The engine converts it.
- Text such as `'07/01/2005'` has two meanings. The session setting
  (`SET DATEFORMAT`, the language) decides, and no error is shown.
- **`'20050701'`** is safe for all types and all settings.
  `'2005-07-01T14:30:00'` is safe when you need a time.
- `'2005-07-01'` is safe for `date` and `datetime2`, but not for the older
  `datetime`.
- Always write **four digits** for the year.
- Inside the database, a date is **numbers**, with no format. The format
  exists only in the text that goes in and the text that your tool shows.
- A date with no time is **midnight**. For a full day, use `>=` the day and
  `<` the next day.
- In an app, send dates as typed parameters. Then only the time zone is left
  to get right.
