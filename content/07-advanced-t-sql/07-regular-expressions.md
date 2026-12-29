---
title: "Regular expressions"
lede: LIKE has two wildcards. A regular expression is a full language for the shape of a text. SQL Server 2025 has seven REGEXP functions. The exam gives the result that is wanted and asks for the function, or gives a pattern and asks what it matches.
quiz:
  - q: "Which function do you use in a WHERE clause or a CHECK constraint to test if a text fits a pattern?"
    options:
      - "REGEXP_LIKE"
      - "REGEXP_SUBSTR"
      - "REGEXP_MATCHES"
    answer: 0
    why: "REGEXP_LIKE answers true or false. The others return a text, a number or rows."
  - q: "Which function returns the position where the first match starts?"
    options:
      - "REGEXP_COUNT"
      - "REGEXP_INSTR"
      - "REGEXP_SUBSTR"
    answer: 1
    why: "INSTR = in string: a position. SUBSTR returns the text of the match. COUNT returns how many."
  - q: "The database has a case-insensitive collation. Does REGEXP_LIKE(Name, 'frame') find the product 'HL Road Frame'?"
    options:
      - "Yes, the collation decides"
      - "No. The regex functions are case sensitive by default. Add the flag 'i'"
      - "Yes, regex is never case sensitive"
    answer: 1
    why: "The regex functions do not use the collation. The default flag is 'c', case sensitive."
  - q: "Which two functions are table-valued, so they go in FROM?"
    options:
      - "REGEXP_MATCHES and REGEXP_SPLIT_TO_TABLE"
      - "REGEXP_SUBSTR and REGEXP_INSTR"
      - "REGEXP_LIKE and REGEXP_COUNT"
    answer: 0
    why: "They return rows: one for each match, or one for each piece between the delimiters."
  - q: "What does the quantifier + mean?"
    options:
      - "Zero or more of the item before it"
      - "One or more of the item before it"
      - "Zero or one of the item before it"
    answer: 1
    why: "* is zero or more, + is one or more, ? is zero or one."
  - q: "On which version are the REGEXP functions available?"
    options:
      - "SQL Server 2019 and later"
      - "SQL Server 2022 and later"
      - "SQL Server 2025, and SQL database in Fabric"
    answer: 2
    why: "Before SQL Server 2025 you need a CLR function or the application code."
---

# Regular Expressions

## 1. The problem: LIKE is too weak

The ordering app has order codes such as `ORD-12345`. At sign-up it must
refuse an email address that is not an email address. The chat bot gets the
message *"Where is my order ORD-12345?"* and must find the code in it.

```check
{
  "tag": "Predict",
  "q": "You must accept only: 3 capital letters, a hyphen, then exactly 5 digits. Which LIKE pattern does that?",
  "options": [
    "LIKE '___-_____'",
    "LIKE '[A-Z][A-Z][A-Z]-[0-9][0-9][0-9][0-9][0-9]'",
    "LIKE '%-%'"
  ],
  "answer": 1,
  "hints": ["_ is any character, so '12!-ab cd' passes.", null, "That accepts any text with a hyphen in it."],
  "why": "It is possible, but you repeat each character. 'One or more', 'between 2 and 4', 'this word or that word' are not possible with LIKE at all. A regular expression has a short form for each of them."
}
```

## 2. Read a pattern

![The pattern ^[A-Z]{3}-\d{5}$ in five pieces: start of the text, three capital letters, a hyphen, five digits, end of the text. Four tests show one match and three texts that do not match.](regex-1-read-a-pattern.svg)

| Piece | Meaning | Example |
|---|---|---|
| `.` | One character, any | `a.c` → abc, a1c |
| `\d` | One digit | `\d{4}` → 2026 |
| `\w` | One word character: letter, digit, `_` | `\w+` → a word |
| `\s` | One space character | `\s+` → spaces |
| `[abc]` | One of these | `[aeiou]` → a vowel |
| `[^abc]` | One that is **not** one of these | `[^0-9]` → not a digit |
| `^` | The **start** of the text | `^Hello` |
| `$` | The **end** of the text | `world$` |
| `\.` | A real dot (the `\` removes the special meaning) | `\.com$` |

How many times (the item **before** it):

| Quantifier | Times | Example |
|---|---|---|
| `*` | 0 or more | `ab*c` → ac, abc, abbc |
| `+` | **1** or more | `ab+c` → abc, abbc. Not ac |
| `?` | 0 or 1 | `colou?r` → color, colour |
| `{n}` | Exactly `n` | `\d{4}` |
| `{n,m}` | From `n` to `m` | `\d{2,4}` |

Two more pieces: `( )` makes a **group**, and the bar means **or**:
`@(contoso|fabrikam)\.com$`.

```check
{
  "tag": "Exam style",
  "q": "Which text matches the pattern ^[A-Z]{2}-[A-Z0-9]{4,6}$ ?",
  "options": [
    "FR-R92B",
    "fr-R92B",
    "FR-R9",
    "XFR-R92B58"
  ],
  "answer": 0,
  "hints": [null, "The match is case sensitive by default, and [A-Z] is capital letters only.", "After the hyphen there must be 4 to 6 characters. R9 is 2.", "^ wants exactly 2 letters at the start, then the hyphen."],
  "why": "Two capital letters, a hyphen, then 4 to 6 capital letters or digits, and nothing before or after."
}
```

## 3. Seven functions

![One text, Order 12345 has 3 items, and the pattern backslash d plus. REGEXP_LIKE returns true, REGEXP_COUNT 2, REGEXP_INSTR 7, REGEXP_SUBSTR 12345, REGEXP_REPLACE Order # has # items. REGEXP_MATCHES returns the two matches as rows and REGEXP_SPLIT_TO_TABLE returns the three pieces as rows.](regex-2-seven-functions.svg)

| Function | Question | Returns |
|---|---|---|
| `REGEXP_LIKE` | Does it match? | true / false |
| `REGEXP_COUNT` | How many matches? | A number |
| `REGEXP_INSTR` | Where is the match? | A position. **0** = no match |
| `REGEXP_SUBSTR` | What is the text of the match? | A text. **`NULL`** = no match |
| `REGEXP_REPLACE` | Change the matches | The new text |
| `REGEXP_MATCHES` | All matches | **Rows** |
| `REGEXP_SPLIT_TO_TABLE` | Cut the text at the matches | **Rows** |

```check
{
  "tag": "Exam style",
  "q": "The chat bot gets 'Where is my order ORD-12345?'. It needs the code ORD-12345 as a text, to look up the order. Which expression?",
  "options": [
    "REGEXP_LIKE(@msg, 'ORD-\\d{5}')",
    "REGEXP_INSTR(@msg, 'ORD-\\d{5}')",
    "REGEXP_SUBSTR(@msg, 'ORD-\\d{5}')"
  ],
  "answer": 2,
  "hints": ["That says only that a code is in the message.", "That returns 19, the position of the code.", null],
  "why": "The text of the match: REGEXP_SUBSTR. The pattern has no ^ and no $, so it can match in the middle of the message."
}
```

## 4. REGEXP_LIKE: test and validate

```sql
-- customers with an email address of one of three companies
SELECT CustomerID, EmailAddress
FROM dbo.Customers
WHERE REGEXP_LIKE(EmailAddress, '@(contoso|adventure-works|fabrikam)\.com$');

-- the flag 'i': not case sensitive
SELECT Name FROM dbo.Products
WHERE REGEXP_LIKE(Name, 'frame', 'i');
```

It also works in a `CHECK` constraint, so a bad value cannot be inserted:

```sql
ALTER TABLE dbo.Customers
ADD CONSTRAINT CK_Customers_Email
CHECK (REGEXP_LIKE(EmailAddress, '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'));
```

| Flag | Meaning |
|---|---|
| `'c'` | Case sensitive. **The default** |
| `'i'` | Not case sensitive |
| `'m'` | `^` and `$` match at each line, not only at the start and end of the text |
| `'s'` | `.` also matches a line break |

> [!IMPORTANT]
> The REGEXP functions **do not use the collation**. In a database with a
> case-insensitive collation, `LIKE 'frame%'` finds *Frame*, and
> `REGEXP_LIKE(Name, '^frame')` does not. You need the flag `'i'`.

> [!NOTE]
> In the reference, `REGEXP_LIKE` is a predicate: `WHERE REGEXP_LIKE(…)`.
> The Microsoft Learn training module writes `WHERE REGEXP_LIKE(…) = 1`. If
> an answer option has `= 1`, it is the same function with the same job.

```check
{
  "tag": "Exam style",
  "q": "New rows in dbo.Orders must have a Code of the form ORD-12345. A wrong code must be refused by the database, for all applications. What do you use?",
  "options": [
    "A CHECK constraint with REGEXP_LIKE(Code, '^ORD-\\d{5}$')",
    "A CHECK constraint with REGEXP_SUBSTR(Code, 'ORD-\\d{5}')",
    "REGEXP_REPLACE in each INSERT statement"
  ],
  "answer": 0,
  "hints": [null, "A CHECK needs a condition that is true or false. SUBSTR returns a text.", "That depends on each application. The database must refuse the row itself."],
  "why": "A CHECK constraint with REGEXP_LIKE. The ^ and the $ are necessary: with no anchors, 'XORD-123456' also passes."
}
```

### REGEXP_LIKE and an index

![Two filters on an indexed column. With the pattern ^ORD-2026 the engine seeks in the sorted index. With the pattern 2026 it tests all rows.](regex-4-anchor-seek.svg)

`REGEXP_LIKE` is **sargable only when the pattern starts with `^`**. It is
the rule that you know from [`LIKE`](/learn/indexes/sargable): a fixed start
is a range in the sorted index.

## 5. REGEXP_REPLACE and groups

`REGEXP_REPLACE(text, pattern, replacement)` changes **all** matches. With
no replacement, it **removes** them.

```sql
SELECT REGEXP_REPLACE(Phone, '[^\d]', '');              -- keep only the digits
SELECT REGEXP_REPLACE(Description, '\s+', ' ');         -- many spaces → one
SELECT REGEXP_REPLACE(HtmlContent, '<[^>]+>', '');      -- remove HTML tags
SELECT REGEXP_REPLACE('4532-1234-5678-9012', '\d{4}-', '****-');
                                                        -- ****-****-****-9012
```

Parentheses in the pattern make **groups**. The replacement can use them by
number.

![On the left, REGEXP_REPLACE on Smith, John: Smith is group 1 and John is group 2, and the replacement \2 \1 gives John Smith. On the right, REGEXP_SUBSTR on an email address: group 0 is the full match and group 1 is the domain.](regex-3-groups.svg)

```sql
SELECT REGEXP_REPLACE('Smith, John', '^(\w+),\s*(\w+)$', '\2 \1');   -- John Smith

SELECT REGEXP_REPLACE('1234567890', '^(\d{3})(\d{3})(\d{4})$', '(\1) \2-\3');
                                                                     -- (123) 456-7890
```

> [!NOTE]
> The reference writes a group in the replacement as **`\1`**. The Microsoft
> Learn training module writes **`$1`**. The idea is the same: group 1, group
> 2, in the order of the opening parentheses.

```check
{
  "tag": "Exam style",
  "q": "Dates are stored as text in the form 2026-12-29. A report must show them as 29/12/2026. Which expression?",
  "options": [
    "REGEXP_REPLACE(D, '^(\\d{4})-(\\d{2})-(\\d{2})$', '\\3/\\2/\\1')",
    "REGEXP_SUBSTR(D, '^(\\d{4})-(\\d{2})-(\\d{2})$', 1, 1, '', 3)",
    "REGEXP_SPLIT_TO_TABLE(D, '-')"
  ],
  "answer": 0,
  "hints": [null, "That returns only group 3, the day: 29.", "That returns three rows, not one text."],
  "why": "Three groups: year, month, day. The replacement writes them in the order 3, 2, 1."
}
```

## 6. REGEXP_SUBSTR, REGEXP_INSTR, REGEXP_COUNT

```sql
REGEXP_SUBSTR(text, pattern, start, occurrence, flags, group)
REGEXP_INSTR (text, pattern, start, occurrence, return_option, flags, group)
REGEXP_COUNT (text, pattern, start, flags)
```

| Argument | Meaning | Default |
|---|---|---|
| `start` | The position where the search starts | 1 |
| `occurrence` | Which match: the 1st, the 2nd, … | 1 |
| `flags` | `'c'`, `'i'`, `'m'`, `'s'` | `'c'` |
| `group` | Which group of the match to return | 0 = the full match |
| `return_option` (`INSTR` only) | 0 = position of the start, 1 = of the end | 0 |

```sql
SELECT REGEXP_SUBSTR(EmailAddress, '@(.+)$', 1, 1, '', 1) AS Domain,     -- contoso.com
       REGEXP_INSTR (EmailAddress, '@')                   AS AtPosition,
       REGEXP_COUNT (Name, '\w+')                         AS Words,
       REGEXP_COUNT (Name, '[aeiou]', 1, 'i')             AS Vowels
FROM dbo.Customers;
```

```check
{
  "tag": "Exam style",
  "q": "REGEXP_SUBSTR(ProductNumber, '\\d+') on the value 'BK-ROAD'. What is the result?",
  "options": [
    "An empty string",
    "NULL",
    "0"
  ],
  "answer": 1,
  "hints": ["No match is not an empty text.", null, "0 is what REGEXP_INSTR returns for no match."],
  "why": "No digit, no match. REGEXP_SUBSTR returns NULL, REGEXP_INSTR returns 0, REGEXP_COUNT returns 0."
}
```

## 7. Rows: REGEXP_MATCHES and REGEXP_SPLIT_TO_TABLE

The two are **table-valued functions**. They go in `FROM`, or after
`CROSS APPLY` for a column.

```sql
-- all numbers in a text: 12345, 3, 99.99
SELECT match_id, match_value
FROM REGEXP_MATCHES('Order 12345 contains 3 items totaling $99.99', '\d+\.?\d*');

-- split at a comma, a semicolon or a bar
SELECT value, ordinal
FROM REGEXP_SPLIT_TO_TABLE('apple,banana;cherry|date', '[,;|]');

-- the tags of each product
SELECT p.ProductID, t.value AS Tag
FROM dbo.Products AS p
CROSS APPLY REGEXP_SPLIT_TO_TABLE(p.Tags, ',\s*') AS t;
```

| | `REGEXP_MATCHES` | `REGEXP_SPLIT_TO_TABLE` |
|---|---|---|
| A row is | One **match** | One **piece between** the matches |
| Columns | `match_id`, `start_position`, `end_position`, `match_value`, `substring_matches` | `value`, `ordinal` |
| No match | No rows | One row: the full text |

```check
{
  "tag": "Exam style",
  "q": "A customer writes '#gym #indoor shoes #sale' to the bot. You need one row for each hashtag: #gym, #indoor, #sale. Which one?",
  "options": [
    "FROM REGEXP_MATCHES(@msg, '#\\w+')",
    "FROM REGEXP_SPLIT_TO_TABLE(@msg, '#\\w+')",
    "SELECT REGEXP_SUBSTR(@msg, '#\\w+')"
  ],
  "answer": 0,
  "hints": [null, "That returns the text between the hashtags: the hashtags are the delimiters and are removed.", "That returns one value: the first hashtag only."],
  "why": "The matches as rows: REGEXP_MATCHES. SPLIT_TO_TABLE returns what is NOT matched."
}
```

## 8. Where it works

| | |
|---|---|
| Available | **SQL Server 2025**, Azure SQL Database, SQL database in Microsoft Fabric |
| Before 2025 | A CLR function, or the application code |
| Compatibility level **170** | Necessary for `REGEXP_LIKE`, `REGEXP_MATCHES`, `REGEXP_SPLIT_TO_TABLE` |
| All levels | `REGEXP_REPLACE`, `REGEXP_SUBSTR`, `REGEXP_INSTR`, `REGEXP_COUNT` |

```check
{
  "tag": "Exam style",
  "q": "A database was moved from SQL Server 2019 to SQL Server 2025. REGEXP_REPLACE works, but REGEXP_LIKE is 'not a recognized built-in function name'. What is the cause?",
  "options": [
    "REGEXP_LIKE is only in Azure SQL Database",
    "The database compatibility level is below 170",
    "A CLR assembly must be installed"
  ],
  "answer": 1,
  "hints": ["It is also in SQL Server 2025.", null, "CLR is the method for versions before 2025."],
  "why": "A moved database keeps its old compatibility level. REGEXP_LIKE and the two table-valued functions need level 170. The other four work at all levels."
}
```

> [!WARNING]
> **Exam traps**
>
> - `REGEXP_LIKE` = true/false. `SUBSTR` = the text. `INSTR` = the position.
>   `COUNT` = how many.
> - No match: `SUBSTR` → **`NULL`**, `INSTR` → **0**, `REPLACE` → the
>   original text.
> - **Case sensitive by default**, the collation is not used. Flag **`'i'`**.
> - `*` = 0 or more. **`+` = 1 or more.** `?` = 0 or 1.
> - No `^` and `$` → the pattern matches **anywhere**. A validation needs
>   the two.
> - A real dot is **`\.`**. A `.` alone is any character.
> - `REGEXP_MATCHES` = the matches. `REGEXP_SPLIT_TO_TABLE` = the pieces
>   **between** them.
> - **SQL Server 2025**, and compatibility level **170** for `REGEXP_LIKE`
>   and the two table-valued functions.
> - Sargable only when the pattern starts with **`^`**.

Next: [the same facts on one page](08-regular-expressions-exam-summary.md).
