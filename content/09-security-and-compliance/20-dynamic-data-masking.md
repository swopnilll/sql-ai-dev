---
title: "Dynamic data masking: the five masks"
lede: A user can read a table, but some values are too sensitive to show in full. Dynamic data masking hides a part of a value in the result of a query. The data in the table does not change. This lesson shows the idea, the syntax, and the five masking functions.
quiz:
  - q: "What does dynamic data masking change?"
    options:
      - "The data that is stored in the table"
      - "What is shown in the result of a query"
      - "The permissions of the user"
    answer: 1
    why: "The stored data stays the same. The mask is put on the result."
  - q: "Which statement adds a mask to a column of a table that exists?"
    options:
      - "ALTER TABLE t ALTER COLUMN c ADD MASKED WITH (FUNCTION = 'email()');"
      - "ALTER TABLE t ALTER COLUMN c ADD MASK email();"
      - "GRANT MASK ON t (c) TO PUBLIC;"
    answer: 0
    why: "ADD MASKED WITH, and the function in single quotation marks. MASKED, not MASK."
  - q: "A column of the type int has the mask default(). What is shown?"
    options:
      - "XXXX"
      - "0"
      - "NULL"
    answer: 1
    why: "default() shows XXXX for text, 0 for a number and 1900-01-01 for a date."
  - q: "A support agent must see only the last four digits of a card number. Which function?"
    options:
      - "default()"
      - "random(1, 4)"
      - "partial(0, \"XXXX-XXXX-XXXX-\", 4)"
    answer: 2
    why: "partial keeps a number of characters at the start and at the end. Here: none at the start, four at the end."
  - q: "On which columns can you use random()?"
    options:
      - "Number columns only"
      - "Text columns only"
      - "All columns"
    answer: 0
    why: "random shows a random number in a range. It is for number types."
  - q: "Which masking function is new in SQL Server 2022?"
    options:
      - "email()"
      - "partial()"
      - "datetime()"
    answer: 2
    why: "datetime masks one part of a date or a time, for example the year."
  - q: "What does email() show for orlando0@adventure-works.com?"
    options:
      - "XXXX"
      - "oXXX@XXXX.com"
      - "orlando0@XXXX.com"
    answer: 1
    why: "The first letter stays. The rest is XXX@XXXX.com."
---

# Dynamic Data Masking: the Five Masks

`SalesReader` has `SELECT` on `SalesLT.Customer`. It sees all of each
row: the full email address, the full phone number.

```check
{
  "tag": "Predict",
  "q": "SalesReader must see that a customer has a phone number, and only its last four digits. Column permissions are all or nothing for a column. What do you need?",
  "options": [
    "A DENY on the column Phone",
    "Something that shows a part of the value",
    "A different table with shorter phone numbers"
  ],
  "answer": 1,
  "hints": ["Then SalesReader sees nothing of the column.", null, "Then you have two copies of the data to keep the same."],
  "why": "A permission opens or closes a column. A mask is between the two: the column is open, and a part of each value is hidden."
}
```

## One table, two results

![You and SalesReader run the same query. You see A Bike Store, the full email address and the full phone number. SalesReader sees XXXX, oXXX@XXXX.com and XXX-XXX-0173. The data in the table does not change.](sec-44-two-people-one-query.svg)

> **Dynamic data masking**: a rule on a column that hides all or a
> part of each value in the **result** of a query. The stored data
> stays the same.

```check
{
  "q": "The column Phone has a mask. What is stored in the table for customer 1?",
  "options": ["XXX-XXX-0173", "245-555-0173", "The two values"],
  "answer": 1,
  "hints": ["Then the owner could not see the real number. But the owner does.", null, "There is one stored value. The mask is made at the time of the query."],
  "why": "The real value is stored. 'Dynamic' means that the mask is made when a query reads the value."
}
```

## Add a mask, remove a mask

```sql
-- On a table that exists
ALTER TABLE SalesLT.Customer
    ALTER COLUMN EmailAddress ADD MASKED WITH (FUNCTION = 'email()');

-- Remove it
ALTER TABLE SalesLT.Customer
    ALTER COLUMN EmailAddress DROP MASKED;

-- In a new table: after the data type
CREATE TABLE dbo.Contact (
    ContactID int NOT NULL,
    Email varchar(100) MASKED WITH (FUNCTION = 'email()') NULL
);
```

```check
{
  "tag": "Exam style",
  "q": "Which statement is correct?",
  "options": [
    "ALTER COLUMN Phone ADD MASK WITH (FUNCTION = 'default()')",
    "ALTER COLUMN Phone ADD MASKED WITH (FUNCTION = 'default()')",
    "ALTER COLUMN Phone ADD MASKED WITH (FUNCTION = default)"
  ],
  "answer": 1,
  "hints": ["Look at the word after ADD. It is not MASK.", null, "The function is in single quotation marks, with its parentheses."],
  "why": "MASKED, with -ED. The function is text in single quotation marks, and the parentheses of the function are necessary."
}
```

## The five functions

![The five masking functions. default: XXXX for text, 0 for a number, 1900-01-01 for a date. email: the first letter stays. partial: you select the part that stays. random: a random number, for number columns only. datetime: one part of a date, SQL Server 2022 and later.](sec-45-five-masks.svg)

```check
{
  "q": "The column ModifiedDate has the mask default(). What does SalesReader see?",
  "options": ["XXXX", "0", "1900-01-01"],
  "answer": 2,
  "hints": ["That is default() for text.", "That is default() for a number.", null],
  "why": "default() depends on the data type: XXXX for text, 0 for a number, 1900-01-01 for a date. For binary data it is one byte with the value 0."
}
```

```check
{
  "tag": "Exam style",
  "q": "You run: ALTER COLUMN CompanyName ADD MASKED WITH (FUNCTION = 'random(1, 10)'); CompanyName is nvarchar. What happens?",
  "options": ["Each name becomes a number from 1 to 10", "An error. random is for number columns only"],
  "answer": 1,
  "hints": ["Look at the note below random in the picture.", null],
  "why": "random shows a random number in the range, so the column must be a number type."
}
```

## partial

![partial(0, "XXX-XXX-", 4). The first number is how many characters stay at the start. The text in the middle is shown for the hidden part. The last number is how many characters stay at the end. 245-555-0173 becomes XXX-XXX-0173.](sec-46-partial.svg)

```check
{
  "q": "The value is Orlando. The mask is partial(1, \"***\", 2). What is shown?",
  "options": ["O***do", "***Orlando", "Or***o"],
  "answer": 0,
  "hints": [null, "The text is shown in place of the hidden part, between the start and the end.", "The first number is for the start: one character. The last number is for the end: two."],
  "why": "One character at the start: O. The text: ***. Two characters at the end: do."
}
```

```check
{
  "tag": "Exam style",
  "q": "The birth date of a customer must show the correct month and day, and not the year. SQL Server 2022. Which function?",
  "options": ["default()", "datetime(\"Y\")", "random(1900, 2000)"],
  "answer": 1,
  "hints": ["default() hides all of the date: 1900-01-01.", null, "random is for number columns."],
  "why": "datetime masks the part that you name. Y, M, D are the year, the month and the day. h, m, s are the hour, the minute and the second, in lower case."
}
```

> [!WARNING]
> **Exam traps**
>
> - The mask is on the **result**. The stored data is **not** changed
>   and is **not** encrypted.
> - `ADD MASKED WITH (FUNCTION = '…')`. **MASKED**, not MASK.
> - `default()`: **XXXX**, **0**, **1900-01-01**, by data type.
> - `email()`: the first letter, then `XXX@XXXX.com`.
> - `random()`: **number columns only**.
> - `datetime()`: **SQL Server 2022** and later.
> - "The last four digits": **`partial`**.

Next: [Who sees through a mask](/learn/security-and-compliance/who-sees-through-a-mask).

## Key takeaways

- Dynamic data masking hides values in the **result**, not in the
  table.
- `ALTER COLUMN … ADD MASKED WITH (FUNCTION = '…')` and
  `DROP MASKED`.
- Five functions: **default**, **email**, **partial**, **random**,
  **datetime**.
