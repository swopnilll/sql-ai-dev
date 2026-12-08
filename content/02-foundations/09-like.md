---
title: "LIKE: search inside text, and why the first character decides the speed"
lede: The equals sign wants the full text. LIKE wants a pattern. Where you put the percent sign decides if the engine goes straight to the rows or reads the full table.
quiz:
  - q: "WHERE Name = 'LL Mountain Frame%' returns no rows. Why?"
    options:
      - The percent sign is not a wildcard in T-SQL
      - With =, the percent sign is a normal character. Wildcards work only with LIKE
      - The pattern needs an asterisk
    answer: 1
    why: The equals sign looks for a product with a percent sign in its name. Change = to LIKE and the percent sign becomes a wildcard.
  - q: What is the difference between % and _?
    options:
      - "% is any number of characters, also none. _ is one character exactly"
      - "% is one character. _ is any number of characters"
      - There is no difference
    answer: 0
    why: "'_L%' needs one character, then L, then anything. '%L%' needs only an L somewhere."
  - q: The Name column has an index. Which pattern lets the engine seek?
    options:
      - "LIKE '%Mountain Frame%'"
      - "LIKE '%Frame'"
      - "LIKE 'LL Mountain Frame%'"
    answer: 2
    why: An index is sorted from the first character. A pattern with a fixed start is a range in that order. A pattern that starts with % can be anywhere, so each row must be tested.
  - q: "Which colours does WHERE Color LIKE '[^b-m]%' return?"
    options:
      - Black, Blue, Grey, Multi
      - Red, Silver, White, Yellow and the others that do not start with a letter from b to m
      - All colours
    answer: 1
    why: The brackets are one character from a set. The caret at the start turns the set around. Not b to m.
  - q: "LIKE 'b%' finds Black and Blue on your database and nothing on a different one. What is the most likely cause?"
    options:
      - The other database has a case-sensitive collation
      - LIKE is switched off there
      - The other database has no index
    answer: 0
    why: The collation of the column decides if b and B are the same. It is spelled collation, not correlation.
  - q: "A file is named no_image_available.gif. Which pattern looks for a real underscore?"
    options:
      - "LIKE '%image_available%'"
      - "LIKE '%image[_]available%'"
      - "LIKE '%image%available%'"
    answer: 1
    why: A bare underscore is a wildcard for one character, so it also matches imageXavailable. In brackets, it is the character itself.
---

# LIKE: Search Inside Text

The table has many mountain frames: *LL Mountain Frame - Black, 40*, *HL
Mountain Frame - Silver, 38*, and more. You want all of them.

```sql
WHERE Name = 'LL Mountain Frame'       -- 0 rows
```

`=` wants the **full** text, from the first character to the last. No product
has exactly that name.

## A pattern, not a value

`LIKE` takes the place of `=`. It compares the text with a **pattern**. A
pattern has normal characters and **wildcards**: signs that stand for
characters you do not know.

```sql
WHERE Name LIKE 'LL Mountain Frame%'   -- 10 rows
```

| Wildcard | Stands for | Not this |
|---|---|---|
| `%` | Any number of characters. Also none | Not `*` as in a file search |
| `_` | One character, exactly | Not `?` |

> [!WARNING]
> The wildcards work **only with `LIKE`**. In `Name = 'LL Mountain Frame%'`,
> the percent sign is a normal character, and the engine looks for a name that
> ends with a percent sign. No error, no rows.

![The pattern _L Mountain Frame%38 put above a product name. Each part of the pattern matches one part of the name.](like-1-pattern.svg)

```sql
WHERE Name LIKE '_L Mountain Frame%38'   -- HL, LL or ML, any colour, size 38
```

## Where the percent sign is

Three patterns do nearly all the work.

![Starts with, ends with, and contains. Only the first one has a fixed start.](like-2-three-shapes.svg)

| You want | Pattern | Example |
|---|---|---|
| **Starts with** | `'text%'` | `LIKE 'LL Mountain Frame%'` |
| **Ends with** | `'%text'` | `LIKE '%38'` |
| **Contains** | `'%text%'` | `LIKE '%Mountain Frame%'` |

A common mistake: `LIKE '%Black'` finds names that **end** with *Black*. A name
such as *…Frame - Black, 38* has it in the middle. That needs `'%Black%'`.

## How the engine does it: the first character decides

`Name` has an index. An index is a sorted list, like the names in a phone
book. Think about two jobs with a phone book:

- Find all names that **start with** *Sm*. You open the book at *Sm* and read
  until the names stop. Seconds.
- Find all names that **contain** *mit*. The book gives no help. You read
  every name. Hours.

The engine has the same two jobs. Press play on the first.

```flow
{
  "title": "LIKE 'LL Mountain Frame%': a fixed start",
  "counter": { "label": "Rows read", "expected": 10 },
  "actors": [
    { "id": "q", "label": "The pattern", "icon": "user" },
    { "id": "o", "label": "Optimizer", "icon": "server" },
    { "id": "i", "label": "Index on Name (sorted)", "icon": "database" }
  ],
  "steps": [
    { "title": "The pattern starts with fixed text.", "from": "q", "to": "o", "label": "'LL Mountain Frame%'", "count": 0,
      "status": { "i": { "text": "… HL Touring … LL Fork · LL Mountain … · LL Road …", "tone": "info" } } },
    { "title": "The engine changes the pattern into a range.", "text": "All names from 'LL Mountain Frame' up to, but not including, 'LL Mountain FramF'. In a sorted list, that is one block.", "focus": "o",
      "status": { "o": { "text": ">= 'LL Mountain Frame' AND < 'LL Mountain FramF'", "tone": "ok" } } },
    { "title": "It seeks to the start of the range.", "text": "The same seek as for ProductID = 710. It goes down the index to one place.", "from": "o", "to": "i", "label": "seek",
      "status": { "i": { "text": "At: LL Mountain Frame - Black, 40", "tone": "ok" } } },
    { "title": "It reads forward, row by row.", "text": "The matching names are next to each other, because the index is sorted.", "focus": "i", "count": 10,
      "status": { "i": { "text": "10 names read", "tone": "ok" } } },
    { "title": "The next name is LL Mountain Front Wheel. The range is over.", "text": "The engine stops. 285 rows were never read.", "from": "i", "to": "q", "label": "10 rows",
      "status": { "q": { "text": "10 rows", "tone": "ok" } } }
  ]
}
```

Now the second job.

```flow
{
  "title": "LIKE '%Mountain Frame%': no fixed start",
  "counter": { "label": "Rows read", "expected": 295 },
  "actors": [
    { "id": "q", "label": "The pattern", "icon": "user" },
    { "id": "i", "label": "All names", "icon": "database" },
    { "id": "m", "label": "Pattern test", "icon": "server" }
  ],
  "steps": [
    { "title": "The pattern starts with a percent sign.", "text": "The name can start with H, L, M or anything. There is no place in the sorted list to go to.", "focus": "q", "count": 0,
      "status": { "q": { "text": "'%Mountain Frame%'", "tone": "warn" } } },
    { "title": "The engine takes the first name.", "from": "i", "to": "m", "label": "All-Purpose Bike Stand", "count": 1 },
    { "title": "It looks for the text at each position of the name.", "text": "At character 1? No. At character 2? No. To the end of the name. No match.", "focus": "m",
      "status": { "m": { "text": "No match", "tone": "info" } } },
    { "title": "The next name. And the next.", "text": "Each one is tested, character by character.", "from": "i", "to": "m", "label": "AWC Logo Cap, …", "count": 120 },
    { "title": "HL Mountain Frame - Black, 38.", "text": "Found at character 4. The row goes to the result. The engine continues.", "from": "i", "to": "m", "label": "HL Mountain Frame …", "count": 121,
      "status": { "m": { "text": "Match", "tone": "ok" } } },
    { "title": "To the last name.", "text": "A match could be anywhere, so the engine cannot stop early.", "from": "i", "to": "m", "label": "… Women's Tights, S", "count": 295,
      "status": { "i": { "text": "All read", "tone": "warn" } } },
    { "title": "Done. The cost is the size of the table.", "from": "m", "to": "q", "label": "the matching rows",
      "status": { "q": { "text": "Correct, but a scan", "tone": "warn" } } }
  ]
}
```

| Pattern | Engine | Cost grows with |
|---|---|---|
| `'text%'` | **Seek** a range | The number of matches |
| `'%text'` | **Scan** | The size of the table |
| `'%text%'` | **Scan** | The size of the table |
| `'_ext%'` | **Scan** | The size of the table. `_` at the start is unknown too |

> [!IMPORTANT]
> A pattern can seek only if it **starts with fixed text**. On 295 rows, you
> will not see a difference. On 20 million rows, `'text%'` takes milliseconds
> and `'%text%'` reads all 20 million.

## One character from a set: the brackets

Square brackets in a pattern mean **one character, and it must be one of
these**.

![Nine colours tested with three patterns: the set b or m, the range b to m, and not b to m.](like-3-brackets.svg)

| Pattern | Means | Colours found |
|---|---|---|
| `'b%'` | Starts with b | Black, Blue |
| `'[bm]%'` | Starts with b **or** m | Black, Blue, Multi |
| `'[b-m]%'` | Starts with a letter **from b to m** | Black, Blue, Grey, Multi |
| `'[^b-m]%'` | Starts with a letter **not** from b to m | Red, Silver, Silver/Black, White, Yellow |

For the opposite of a full pattern, use `NOT LIKE`:

```sql
WHERE Color NOT LIKE '[b-m]%'      -- the same rows as '[^b-m]%'
```

## When you want the real sign

`_` and `%` are wildcards. Sometimes the text has a real one.

```sql
WHERE ThumbnailPhotoFileName LIKE '%image_available%'
-- finds image_available, and also imageXavailable

WHERE ThumbnailPhotoFileName LIKE '%image[_]available%'
-- finds only a real underscore
```

In brackets, a wildcard is the character itself: `[_]` and `[%]`.

So square brackets have two jobs in T-SQL. Around a **name**, as in
`[Order Details]`, they hold an identifier together. Inside a **`LIKE`
pattern**, they are a set of characters. The place tells you which one it is.

## Upper case and lower case: the collation

```sql
WHERE Color LIKE 'b%'              -- finds Black and Blue
```

A small `b` finds a capital `B`. Why? Each text column has a **collation**: the
rules for comparing and sorting its text.

> [!NOTE]
> The word is **collation**. It is easy to hear it as *correlation*, which is
> a different word with a different meaning.

The name of a collation has its rules in it:

| In the name | Means | Then |
|---|---|---|
| `CI` | Case insensitive | `b` = `B` |
| `CS` | Case sensitive | `b` ≠ `B` |
| `AI` | Accent insensitive | `si` = `sí` |
| `AS` | Accent sensitive | `si` ≠ `sí` |

The sample database is `CI_AS`: case does not matter, accents do. You can ask
for a different rule in one query:

```sql
WHERE Color LIKE 'b%' COLLATE Latin1_General_CS_AS    -- 0 rows: no colour starts with a small b
```

If your `LIKE` finds nothing on a database of somebody else, look at the
collation before you look at the pattern.

## In an app with an ORM

The business case is the **search box**. Each one is a `LIKE`.

```ts
// Autocomplete: the user typed "LL Mo"
this.productRepo.findBy({ name: Like(`${term}%`) });

// "Find anywhere"
this.productRepo.findBy({ name: Like(`%${term}%`) });
```

The database gets `WHERE "Name" LIKE @0`. The pattern is a parameter, so there
is no SQL injection. Two things are still yours to decide.

**1. Starts with, or contains?** They look the same in the code. For the
engine, they are the seek and the scan from above. An autocomplete with
`term%` stays fast when the table grows. A "contains" search does not.

**2. The user can type wildcards.** A user who types `50%` or `_` sends you a
wildcard. The search still runs, but it finds the wrong rows. Put the special
characters in brackets before you build the pattern:

```ts
const safe = term.replace(/[[%_]/g, (c) => `[${c}]`);
this.productRepo.findBy({ name: Like(`${safe}%`) });
```

> [!TIP]
> When "contains" on a large table gets slow, `LIKE '%text%'` is the wrong
> tool. The right ones are **full-text search**, which has an index of words,
> and **vector search**, which searches by meaning. They are in the
> *Intelligent search* section, and the exam asks when to use which.

## Key takeaways

- `=` compares the full text. **`LIKE`** compares with a pattern.
- **`%`** is any number of characters, also none. **`_`** is one character.
  Not `*` and `?`.
- Wildcards work only with `LIKE`.
- `'text%'` starts with. `'%text'` ends with. `'%text%'` contains.
- A pattern with a **fixed start** becomes a range, and the engine can
  **seek**. A pattern that starts with a wildcard is a **scan**.
- `[bm]` is one character from a set. `[b-m]` is a range. `[^b-m]` is not in
  the range.
- `[_]` and `[%]` are the real characters.
- The **collation** of the column decides if `b` finds `B`. `CI` is case
  insensitive. `CS` is case sensitive.
- In an app, choose between *starts with* and *contains* on purpose, and
  escape the wildcards that a user types.
