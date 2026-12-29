---
title: "Fuzzy string matching: the exam summary"
lede: "The fuzzy functions on one page: what each one returns, which direction the number goes, which one for which scenario, and the traps."
mins: 4
quiz:
  - q: "Which condition keeps the texts that are near the search text?"
    options:
      - "EDIT_DISTANCE(@q, Name) >= 10"
      - "EDIT_DISTANCE_SIMILARITY(@q, Name) >= 70"
      - "EDIT_DISTANCE_SIMILARITY(@q, Name) <= 10"
    answer: 1
    why: "A similarity is high for near texts. A distance is low for near texts."
  - q: "What does EDIT_DISTANCE('Chocolate', 'Sweets', 2) return, when the real distance is 8?"
    options:
      - "8"
      - "2"
      - "3"
    answer: 2
    why: "With a maximum distance, a larger real distance returns the maximum plus 1."
  - q: "Which type is not permitted as an input of the fuzzy functions?"
    options:
      - "nvarchar(100)"
      - "varchar(50)"
      - "nvarchar(max)"
    answer: 2
    why: "The (max) types are not permitted."
  - q: "In a database with a case-insensitive collation, EDIT_DISTANCE('SMITH', 'smith') returns:"
    options:
      - "0"
      - "5"
      - "NULL"
    answer: 0
    why: "The collation of the inputs decides. With a case-sensitive or binary collation it is 5."
  - q: "For which input is Jaro-Winkler the better choice?"
    options:
      - "Long product descriptions"
      - "First names and last names"
      - "JSON documents"
    answer: 1
    why: "It is made for names and short texts, and it prefers an equal start."
---

# Fuzzy string matching: the exam summary

The pictures and the questions are in
[the lesson before this one](09-fuzzy-string-matching.md).

## The functions

| Function | Returns | Identical | Near texts | `('Colour', 'Color')` |
|---|---|---|---|---|
| `EDIT_DISTANCE(a, b [, max])` | `int`, number of edits | 0 | **Low** | 1 |
| `EDIT_DISTANCE_SIMILARITY(a, b)` | `int`, 0 to 100 | 100 | **High** | 83 |
| `JARO_WINKLER_DISTANCE(a, b)` | `float` | 0 | **Low** | 0.033 |
| `JARO_WINKLER_SIMILARITY(a, b)` | `int`, 0 to 100 | 100 | **High** | 97 |

## Edit distance

| Edit | Example | Distance |
|---|---|---|
| Insert | color → colour | 1 |
| Delete | Microsoft → Microsft | 1 |
| Substitute | Smith → Smyth | 1 |
| None | SQL Server → SQL Server | 0 |
| All different | hello → world | 4 |

```text
EDIT_DISTANCE_SIMILARITY = ( 1 − distance ÷ length of the longer text ) × 100
'Colour', 'Color'  →  ( 1 − 1 ÷ 6 ) × 100 = 83
```

`EDIT_DISTANCE(a, b, max)`: if the real distance is more than `max`, the
result is `max + 1`.

## Which one for the scenario

| The question says | Use |
|---|---|
| "Typing errors", "misspelled", "approximate match" | A fuzzy function, not `LIKE` or regex |
| "How many characters are different" | `EDIT_DISTANCE` |
| "A score from 0 to 100", "at least 70% similar" | `EDIT_DISTANCE_SIMILARITY` |
| "Names", "short texts", "the start is the same" | `JARO_WINKLER_SIMILARITY` / `JARO_WINKLER_DISTANCE` |
| "Addresses", "descriptions", longer text | `EDIT_DISTANCE_SIMILARITY` |
| "Find duplicate customers / products" | A self join with a fuzzy function, **on prefiltered pairs** |
| "The fuzzy query is slow" | Filter first with an indexed `LIKE 'x%'`, an exact match or a range |
| "Similar in meaning" | Not fuzzy. Vector search |

## Thresholds from the training module

| | |
|---|---|
| `EDIT_DISTANCE`, text of 5 to 10 characters | 1 to 2 = similar |
| `EDIT_DISTANCE_SIMILARITY` | 70 or more |
| Jaro-Winkler for names | A strong match: above 0.9 on the 0-to-1 scale of the module |

## The Jaro-Winkler direction

| Source | `JARO_WINKLER_DISTANCE` |
|---|---|
| The reference | A **distance**. 0 = identical. `('Colour','Color')` = 0.033. Near: `<= 0.05` |
| The Microsoft Learn training module | A score from 0 to 1. **1 = identical**. Near: `> 0.85` |

`JARO_WINKLER_SIMILARITY` is 0 to 100 with 100 = identical in the two
sources.

## Prefilter

```sql
SELECT * FROM dbo.Customers
WHERE FirstName LIKE N'Jo%'                                   -- an index can do this
  AND LastName  LIKE N'Sm%'
  AND JARO_WINKLER_SIMILARITY(N'John',  FirstName) >= 85      -- only on what is left
  AND JARO_WINKLER_SIMILARITY(N'Smith', LastName)  >= 85;
```

## Rules and versions

| | |
|---|---|
| Available | **SQL Server 2025**, Azure SQL Database, SQL database in Fabric |
| SQL Server 2025 before CU11 | Preview: `PREVIEW_FEATURES = ON` (database scoped configuration) |
| `NULL` input | `NULL` |
| `(max)` types | Not permitted |
| Case, accents | The **collation** of the inputs decides |
| Collations | Windows and binary collations. For a `SQL_…` collation, add `COLLATE` |

## Traps

| # | The trap | The fact |
|---|---|---|
| 1 | `EDIT_DISTANCE(…) >= 90` for near texts | A distance is low for near texts: `<= 2`. |
| 2 | `EDIT_DISTANCE_SIMILARITY` returns 0 to 1 | 0 to 100, an `int`. |
| 3 | Similarity = 100 − distance | It is `(1 − distance ÷ longer length) × 100`. |
| 4 | "An index on the column makes the fuzzy function fast" | The function runs for each row. Prefilter. |
| 5 | Jaro-Winkler for long descriptions | It is for names and short texts. |
| 6 | Edit distance for a first name, when the start is correct | Jaro-Winkler prefers an equal start. |
| 7 | A fuzzy function finds a synonym | It compares characters. Meaning is vector search. |
| 8 | "Case never matters" | The collation decides. A binary collation is case sensitive. |
| 9 | "It works on SQL Server 2022" | SQL Server 2025. |
| 10 | An `nvarchar(max)` column as input | Not permitted. `CAST` to a fixed length. |
