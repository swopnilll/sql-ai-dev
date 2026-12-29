---
title: "Fuzzy string matching"
lede: "People type shoos for shoes and Jon for John. An exact comparison finds nothing. A fuzzy function returns a number that says how near two texts are. The exam asks which function fits, which direction the number goes, and how to keep the query fast."
quiz:
  - q: "EDIT_DISTANCE('color', 'colour') returns:"
    options:
      - "1"
      - "83"
      - "0"
    answer: 0
    why: "One insert makes the two texts equal. 0 is for identical texts."
  - q: "Which value of EDIT_DISTANCE_SIMILARITY means that the two texts are identical?"
    options:
      - "0"
      - "1"
      - "100"
    answer: 2
    why: "A similarity goes from 0 (no match) to 100 (full match)."
  - q: "Which algorithm is made for names and short texts, and prefers texts that start the same?"
    options:
      - "Edit distance"
      - "Jaro-Winkler"
      - "LIKE"
    answer: 1
    why: "Jaro-Winkler gives a better score when the first characters are equal."
  - q: "A fuzzy search on 1,000,000 customers is slow. What is the first thing to do?"
    options:
      - "Create an index on the result of the fuzzy function"
      - "Filter the rows first with a condition that an index can do, then run the fuzzy function"
      - "Use a higher threshold"
    answer: 1
    why: "The function must be calculated for each row that reaches it. Make that set small first."
  - q: "One of the two inputs is NULL. What does EDIT_DISTANCE return?"
    options:
      - "0"
      - "NULL"
      - "The length of the other text"
    answer: 1
    why: "NULL in, NULL out."
---

# Fuzzy String Matching

## 1. The problem: equal or not equal is not enough

A customer writes to the chat bot of the ordering app: *"gym shoos"*. A new
customer signs up as *Jon Smith*, and *John Smyth* is already in the table.

```check
{
  "tag": "Predict",
  "q": "SELECT * FROM dbo.Products WHERE Name = 'gym shoos'. The table has the product 'gym shoes'. What comes back?",
  "options": [
    "The product 'gym shoes'",
    "No rows",
    "An error"
  ],
  "answer": 1,
  "hints": ["= wants each character to be equal.", null, "The statement is correct. It only finds nothing."],
  "why": "One wrong character, no rows. LIKE and a regular expression do not help: you do not know which character is wrong. You need a function that says HOW different two texts are."
}
```

## 2. Four functions

![A grid of the four fuzzy functions: two algorithms, edit distance and Jaro-Winkler, and two directions, distance and similarity. For Colour and Color: EDIT_DISTANCE 1, EDIT_DISTANCE_SIMILARITY 83, JARO_WINKLER_DISTANCE 0.033, JARO_WINKLER_SIMILARITY 97.](fuzzy-1-four-functions.svg)

| Function | Returns | Identical texts | Use in `WHERE` |
|---|---|---|---|
| `EDIT_DISTANCE(a, b)` | `int`, the number of edits | **0** | `<= 2` |
| `EDIT_DISTANCE_SIMILARITY(a, b)` | `int`, 0 to 100 | **100** | `>= 70` |
| `JARO_WINKLER_DISTANCE(a, b)` | `float` | **0** | `<= 0.1` |
| `JARO_WINKLER_SIMILARITY(a, b)` | `int`, 0 to 100 | **100** | `>= 90` |

```check
{
  "tag": "Exam style",
  "q": "A query must keep the product names that are NEAR the search text. Which TWO conditions are written in the correct direction?",
  "options": [
    "EDIT_DISTANCE(@q, Name) <= 2",
    "EDIT_DISTANCE(@q, Name) >= 90",
    "EDIT_DISTANCE_SIMILARITY(@q, Name) >= 70",
    "EDIT_DISTANCE_SIMILARITY(@q, Name) <= 5"
  ],
  "answer": [0, 2],
  "hints": [null, "A distance of 90 edits or more keeps the texts that are very different.", null, "A similarity of 5 or less keeps the texts with nearly nothing in common."],
  "why": "A distance is small for near texts: use <=. A similarity is large for near texts: use >=."
}
```

## 3. Edit distance

![Edit distance counts single-character edits. Insert, delete and substitute are each one edit. Jon Smith to John Smyth is two edits. The similarity is 1 minus the distance divided by the longer length, times 100.](fuzzy-2-edit-distance.svg)

```sql
SELECT EDIT_DISTANCE('color', 'colour');             -- 1
SELECT EDIT_DISTANCE('SQL Server', 'SQL Server');    -- 0
SELECT EDIT_DISTANCE('hello', 'world');              -- 4
SELECT EDIT_DISTANCE_SIMILARITY('Colour', 'Color');  -- 83
```

The distance alone does not say much: 2 edits in *Jon* is a different name,
and 2 edits in a long product description is nearly nothing. The
**similarity** puts the distance against the length, so one threshold works
for short and long texts.

| | Rule of thumb |
|---|---|
| `EDIT_DISTANCE` on a short text (5 to 10 characters) | 1 or 2 = similar |
| `EDIT_DISTANCE_SIMILARITY` | 70 or more = a probable match |

The bot looks for the product that the customer meant:

```sql
DECLARE @q nvarchar(100) = N'gym shoos';

SELECT TOP (5) Name,
       EDIT_DISTANCE_SIMILARITY(@q, Name) AS Similarity
FROM dbo.Products
WHERE EDIT_DISTANCE_SIMILARITY(@q, Name) >= 70
ORDER BY Similarity DESC;
```

```check
{
  "tag": "Exam style",
  "q": "EDIT_DISTANCE('Smith', 'Smyth') is 1. What is EDIT_DISTANCE_SIMILARITY('Smith', 'Smyth')?",
  "options": ["99", "80", "20"],
  "answer": 1,
  "hints": ["The similarity is not 100 minus the distance.", null, "20 is the part that is different. The similarity is the part that is the same."],
  "why": "(1 − 1 ÷ 5) × 100 = 80. One edit in five characters."
}
```

`EDIT_DISTANCE` has an optional third argument, a **maximum distance**. If
the real distance is larger, the function stops and returns the maximum
plus 1:

```sql
SELECT EDIT_DISTANCE('Chocolate', 'Sweets');      -- 8
SELECT EDIT_DISTANCE('Chocolate', 'Sweets', 2);   -- 3  = "more than 2"
```

## 4. Jaro-Winkler

Jaro-Winkler looks at which characters the two texts have in common and in
which order, and it gives a **better score when the texts start the same**.
A typing error in a name is rarely in the first letters, so this fits
**names and short texts**.

| | Edit distance | Jaro-Winkler |
|---|---|---|
| Idea | Count the edits | Common characters, and an equal start counts more |
| Best for | Text of any length: product names, addresses, descriptions | **Names**, short codes |
| Functions | `EDIT_DISTANCE`, `EDIT_DISTANCE_SIMILARITY` | `JARO_WINKLER_DISTANCE`, `JARO_WINKLER_SIMILARITY` |

At sign-up, the app looks for a customer that is probably the same person:

```sql
SELECT CustomerID, FirstName, LastName
FROM dbo.Customers
WHERE JARO_WINKLER_SIMILARITY(N'Jon',   FirstName) >= 90
  AND JARO_WINKLER_SIMILARITY(N'Smith', LastName)  >= 90;
```

> [!IMPORTANT]
> Be careful with `JARO_WINKLER_DISTANCE`. In the reference it is a
> **distance**: 0 for identical texts, and `('Colour', 'Color')` returns
> 0.033. The Microsoft Learn training module uses it as a score from 0 to 1
> where **1 is identical**, with conditions such as `> 0.85`. If a question
> shows `JARO_WINKLER_DISTANCE(…) > 0.85` as "a strong match", it follows the
> training module. `JARO_WINKLER_SIMILARITY` (0 to 100, 100 = identical) has
> no such doubt.

```check
{
  "tag": "Exam style",
  "q": "A call centre types a first name and a last name, often with a small spelling error near the end. You must find the probable customer. Which function fits best?",
  "options": [
    "A Jaro-Winkler function on the first name and on the last name",
    "EDIT_DISTANCE on the full address",
    "REGEXP_LIKE with the name as the pattern"
  ],
  "answer": 0,
  "hints": [null, "The question is about names, not addresses.", "A regular expression tests a shape that you know. You do not know where the error is."],
  "why": "Names and short texts, with the start probably correct: Jaro-Winkler."
}
```

## 5. Make it fast: filter first

A fuzzy function compares all the characters of the two texts, and it must
do that for each row that reaches it. No index can help the function
itself.

![Two ways to find a name in one million rows. The fuzzy function on all rows makes one million calculations. An indexed LIKE filter first narrows the rows to 300 candidates, then the fuzzy function runs 300 times.](fuzzy-3-prefilter.svg)

```sql
-- slow: the function runs for each row of the table
SELECT * FROM dbo.Customers
WHERE EDIT_DISTANCE_SIMILARITY(N'John Smith', FullName) > 70;

-- better: an index does the large cut, the function decides between the rest
SELECT * FROM dbo.Customers
WHERE FirstName LIKE N'Jo%'
  AND LastName  LIKE N'Sm%'
  AND JARO_WINKLER_SIMILARITY(N'John',  FirstName) >= 85
  AND JARO_WINKLER_SIMILARITY(N'Smith', LastName)  >= 85;
```

Good filters for the first cut: a `LIKE` with a fixed start, an exact match
on a related column (the same city, the same postcode), or a range.

```check
{
  "tag": "Exam style",
  "q": "A job looks for duplicate customers by comparing each customer with each other customer, with EDIT_DISTANCE on the full name. The table has 200,000 rows and the job never ends. What is the best change?",
  "options": [
    "Compare only the customers that have the same postcode, then use the fuzzy function on those pairs",
    "Change EDIT_DISTANCE to EDIT_DISTANCE_SIMILARITY",
    "Add an index on the full name"
  ],
  "answer": 0,
  "hints": [null, "The number of comparisons is the same.", "The function reads the two full texts. An index on the column does not make the comparison faster."],
  "why": "200,000 × 200,000 is 40 billion pairs. An exact match on a related column makes small groups, and the fuzzy function runs only in each group."
}
```

## 6. The rules and where it works

| | |
|---|---|
| Available | **SQL Server 2025**, Azure SQL Database, SQL database in Microsoft Fabric |
| SQL Server 2025 before CU11 | In preview: `ALTER DATABASE SCOPED CONFIGURATION SET PREVIEW_FEATURES = ON` |
| A `NULL` input | The result is `NULL` |
| `varchar(max)`, `nvarchar(max)` | **Not permitted** |
| Case and accents | Decided by the **collation** of the inputs |

> [!NOTE]
> This is the opposite of the regular expression functions. `REGEXP_LIKE`
> does not use the collation. The fuzzy functions do: with a
> case-insensitive collation, *SMITH* and *smith* have a distance of 0.

## 7. Which tool for which search

| The customer types | The problem | Use |
|---|---|---|
| *gym shoos* | A **spelling** error | A fuzzy function |
| *ORD-12345* in a sentence | A known **shape** | A regular expression |
| *running* for a product named *run* | A form of a **word** | Full-text search |
| *something for the gym* | The **meaning** | Vector search |

```check
{
  "tag": "Exam style",
  "q": "The bot must find products for 'trainers for indoor sport'. No product has these words in its name, but 'Gym shoes' is the correct answer. Which search finds it?",
  "options": [
    "EDIT_DISTANCE_SIMILARITY on the product name",
    "A vector search on the embeddings of the products",
    "REGEXP_LIKE on the product name"
  ],
  "answer": 1,
  "hints": ["The two texts share nearly no characters. The similarity is very low.", null, "There is no pattern in the name to match."],
  "why": "A fuzzy function compares characters, not meaning. 'Trainers' and 'shoes' are near in meaning and far in spelling. That is a job for embeddings."
}
```

> [!WARNING]
> **Exam traps**
>
> - **Distance**: lower = more similar, **0** = identical.
>   **Similarity**: higher = more similar, **100** = identical.
> - `EDIT_DISTANCE` → `int`. `EDIT_DISTANCE_SIMILARITY` → `int`, 0 to 100.
> - **Names and short texts** → Jaro-Winkler. **Longer text** → edit
>   distance similarity.
> - A fuzzy function **cannot use an index**. Filter first with an indexed
>   condition.
> - `NULL` in → `NULL` out. No `(max)` types.
> - The **collation** decides case sensitivity (not so for regex).
> - Fuzzy = **spelling**. Not meaning: that is vector search.
> - SQL Server **2025**. Not in SQL Server 2022.

Next: [the same facts on one page](10-fuzzy-string-matching-exam-summary.md).
