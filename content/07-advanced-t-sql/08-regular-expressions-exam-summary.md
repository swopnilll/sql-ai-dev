---
title: "Regular expressions: the exam summary"
lede: The seven REGEXP functions and the pattern syntax on one page, with the defaults, the versions and the traps.
mins: 5
quiz:
  - q: "No match is found. What do REGEXP_SUBSTR and REGEXP_INSTR return?"
    options:
      - "NULL and 0"
      - "An empty string and -1"
      - "NULL and NULL"
    answer: 0
    why: "SUBSTR returns NULL. INSTR returns 0."
  - q: "Which flag makes the match not case sensitive?"
    options:
      - "'c'"
      - "'i'"
      - "'m'"
    answer: 1
    why: "'c' is the default, case sensitive. 'i' is case insensitive. The collation is not used."
  - q: "REGEXP_SPLIT_TO_TABLE returns which columns?"
    options:
      - "value, ordinal"
      - "key, value, type"
      - "match_id, match_value"
    answer: 0
    why: "key, value, type is OPENJSON. match_id and match_value are REGEXP_MATCHES."
  - q: "Which pattern accepts only a text of exactly 4 digits?"
    options:
      - "[0-9]{4}"
      - "^[0-9]{4}$"
      - "^[0-9]+$"
    answer: 1
    why: "With no anchors, 4 digits anywhere in a longer text also match. The + accepts any number of digits."
  - q: "Which functions need database compatibility level 170?"
    options:
      - "All seven"
      - "REGEXP_LIKE, REGEXP_MATCHES and REGEXP_SPLIT_TO_TABLE"
      - "Only REGEXP_REPLACE"
    answer: 1
    why: "The other four scalar functions work at all compatibility levels."
  - q: "REGEXP_REPLACE(Phone, '[^0-9]') with no third argument does what?"
    options:
      - "Gives an error"
      - "Removes all characters that are not digits"
      - "Returns the first digit"
    answer: 1
    why: "The default replacement is an empty string, and all occurrences are changed."
---

# Regular expressions: the exam summary

The pictures and the questions are in
[the lesson before this one](07-regular-expressions.md).

## The functions

| Function | Returns | No match |
|---|---|---|
| `REGEXP_LIKE(text, pattern [, flags])` | true / false | false |
| `REGEXP_COUNT(text, pattern [, start [, flags]])` | How many matches | 0 |
| `REGEXP_INSTR(text, pattern [, start [, occurrence [, return_option [, flags [, group]]]]])` | The position of the match | **0** |
| `REGEXP_SUBSTR(text, pattern [, start [, occurrence [, flags [, group]]]])` | The text of the match | **`NULL`** |
| `REGEXP_REPLACE(text, pattern [, replacement [, start [, occurrence [, flags]]]])` | The changed text | The original text |
| `REGEXP_MATCHES(text, pattern [, flags])` | **Rows**: `match_id`, `start_position`, `end_position`, `match_value`, `substring_matches` | No rows |
| `REGEXP_SPLIT_TO_TABLE(text, pattern [, flags])` | **Rows**: `value`, `ordinal` | One row, the full text |

## The defaults

| Argument | Default |
|---|---|
| `start` | 1 |
| `occurrence` | 1. In `REGEXP_REPLACE`: **0 = all** |
| `replacement` | `''`: the matches are removed |
| `flags` | `'c'`: case sensitive |
| `group` | 0: the full match |
| `return_option` | 0: the start of the match. 1: the end |

## The pattern

| Piece | Meaning | | Piece | Meaning |
|---|---|---|---|---|
| `.` | Any one character | | `*` | 0 or more |
| `\d` | A digit | | `+` | 1 or more |
| `\w` | A letter, digit or `_` | | `?` | 0 or 1 |
| `\s` | A space character | | `{n}` | Exactly `n` |
| `[abc]` | One of these | | `{n,m}` | From `n` to `m` |
| `[^abc]` | Not one of these | | `^` | Start of the text |
| `\.` | A real dot | | `$` | End of the text |
| `( )` | A group | | `a\|b` | a or b |

| Flag | Meaning |
|---|---|
| `'c'` | Case sensitive (default) |
| `'i'` | Not case sensitive |
| `'m'` | `^` and `$` at each line |
| `'s'` | `.` also matches a line break |

## Which one for the scenario

| The question says | Use |
|---|---|
| "Find the rows where the column fits a format", "validate" | `REGEXP_LIKE` in `WHERE` |
| "Refuse a wrong value at insert" | `CHECK (REGEXP_LIKE(…))` with `^` and `$` |
| "Extract the domain / the number / the code" | `REGEXP_SUBSTR` |
| "Extract one part of the match" | `REGEXP_SUBSTR` with the `group` argument |
| "The position of the first digit" | `REGEXP_INSTR` |
| "How many words / vowels / numbers" | `REGEXP_COUNT` |
| "Clean", "standardize", "mask", "remove the tags" | `REGEXP_REPLACE` |
| "Change the order of the parts" | `REGEXP_REPLACE` with groups: `'\2 \1'` |
| "All matches, one row each" | `REGEXP_MATCHES` |
| "Split a list with more than one kind of delimiter" | `REGEXP_SPLIT_TO_TABLE` |
| "For each row of the table, its tags" | `CROSS APPLY REGEXP_SPLIT_TO_TABLE` |

## Patterns to recognize

```text
^[A-Z]{2}-[A-Z0-9]{4,6}$                   a product number: FR-R92B
@(contoso|fabrikam)\.com$                  an email address of one of two companies
^\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}$      a US phone number, in several forms
[^\d]                                      a character that is not a digit
\s+                                        one or more spaces
<[^>]+>                                    an HTML tag
\d+\.?\d*                                  a number, with or without decimals
```

## Versions

| | |
|---|---|
| Available | **SQL Server 2025**, Azure SQL Database, SQL database in Fabric |
| Before SQL Server 2025 | CLR functions, or the application code |
| Compatibility level 170 | `REGEXP_LIKE`, `REGEXP_MATCHES`, `REGEXP_SPLIT_TO_TABLE` |
| All compatibility levels | `REGEXP_REPLACE`, `REGEXP_SUBSTR`, `REGEXP_INSTR`, `REGEXP_COUNT` |

## Two forms you can see

| In the reference | In the Microsoft Learn training module |
|---|---|
| `WHERE REGEXP_LIKE(col, 'x')` | `WHERE REGEXP_LIKE(col, 'x') = 1` |
| Group in a replacement: `\1` | Group in a replacement: `$1` |

## Traps

| # | The trap | The fact |
|---|---|---|
| 1 | `REGEXP_LIKE` to extract a text | It returns true/false. `REGEXP_SUBSTR` extracts. |
| 2 | `REGEXP_INSTR` returns `NULL` for no match | It returns 0. `REGEXP_SUBSTR` returns `NULL`. |
| 3 | "A CI collation makes the match case insensitive" | The collation is not used. Flag `'i'`. |
| 4 | A validation with no `^` and `$` | The pattern matches anywhere, so a longer wrong text passes. |
| 5 | `*` for "at least one" | `*` accepts zero. Use `+`. |
| 6 | `.com` for a real dot | `.` is any character. Write `\.com`. |
| 7 | `REGEXP_SPLIT_TO_TABLE` to get the matches | It returns the pieces between them. `REGEXP_MATCHES` returns the matches. |
| 8 | A table-valued function in the `SELECT` list | `FROM` or `CROSS APPLY`. |
| 9 | "Regex works on SQL Server 2022" | SQL Server 2025. Before: CLR or the application. |
| 10 | `REGEXP_LIKE` not found on SQL Server 2025 | Compatibility level below 170. |
| 11 | `REGEXP_LIKE(col, 'abc')` uses an index seek | Only a pattern that starts with `^` is sargable. |
