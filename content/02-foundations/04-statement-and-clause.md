---
title: "Statement and clause: the words for the parts of a query"
lede: A statement is the full command. A clause is one part of it. The word SELECT is the name of the two, and exam questions use that to trap you.
quiz:
  - q: Which sentence is true?
    options:
      - A SELECT clause is made of six principal statements
      - A SELECT statement is made of six principal clauses
      - A SELECT statement needs two SELECT clauses
    answer: 1
    why: The statement is the whole. The clauses are its parts. The whole has parts, never the other way.
  - q: "SELECT Name FROM SalesLT.Product WHERE Color = 'Red'; How many statements and how many clauses?"
    options:
      - 3 statements, 1 clause
      - 1 statement, 3 clauses
      - 1 statement, 1 clause
    answer: 1
    why: One command, so one statement. It has three parts that each start with a keyword. SELECT, FROM and WHERE.
  - q: What is the smallest valid SELECT statement?
    options:
      - One with a SELECT clause only, such as SELECT 1
      - One with SELECT and FROM
      - One with all six clauses
    answer: 0
    why: Only the SELECT clause is required. The other five are optional.
  - q: "In WHERE ListPrice > 100, what is ListPrice > 100?"
    options:
      - A clause
      - A statement
      - A predicate
    answer: 2
    why: A predicate is a test that is true or false for a row. The clause is the full part, WHERE with its predicate.
  - q: A question says "the FROM statement". What do you do?
    options:
      - Read on. It is the same as the FROM clause
      - Stop. There is no FROM statement, so that option is probably wrong
      - Assume it means a subquery
    answer: 1
    why: FROM cannot run alone, so it is a clause and never a statement. A wrong noun is often the only thing that makes an option wrong.
---

# Statement and Clause

Two words are in each lesson and each exam question. They are easy to swap,
and a question can be built on the swap.

## The two words

- A **statement** is one complete command. You can run it.
- A **clause** is one part of a statement. You cannot run it alone.

![One SELECT statement with its six clauses. Inside a clause are keywords, expressions and predicates.](words-1-statement-and-clauses.svg)

A sentence is a good picture. *"The dog sleeps on the mat"* is a sentence.
*"on the mat"* is a part of it. It means nothing alone.

```sql
SELECT Name FROM SalesLT.Product;     -- a statement: it runs
FROM SalesLT.Product                  -- a clause: alone, it is an error
```

## Why this is confusing

The word `SELECT` is the name of two things.

| | What it is | Example |
|---|---|---|
| The `SELECT` **statement** | The full query, all its clauses together | `SELECT Name FROM SalesLT.Product WHERE Color = 'Red';` |
| The `SELECT` **clause** | Only the first part: the list of columns | `SELECT Name` |

So "the SELECT statement" and "the SELECT clause" are different things with
nearly the same name. Read the noun, not only the keyword.

The statement gets its name from its first clause. That is all.

## The six principal clauses

The `SELECT` statement has six principal clauses. Only the first is required.

| Clause | Job | Required |
|---|---|---|
| `SELECT` | Which columns | **Yes** |
| `FROM` | From which table | No |
| `WHERE` | Which rows | No |
| `GROUP BY` | Make groups | No |
| `HAVING` | Which groups | No |
| `ORDER BY` | In which order | No |

```sql
SELECT 1;        -- one statement, one clause. Valid.
```

## Take the trap apart

This is the kind of question that uses the two words. Check each option with
one rule: **the whole has parts. A part does not have wholes.**

| Option | Verdict | Why |
|---|---|---|
| The SELECT statement is made of 6 principal clauses | **True** | The whole has parts. |
| The SELECT clause is made of 6 principal statements | False | A part cannot have wholes in it. |
| A valid SELECT statement needs at least 2 SELECT clauses | False | It needs one. |
| A valid SELECT clause needs at least 2 SELECT statements | False | A part cannot have wholes in it. |

Three of the four options are the same words in a different order. The
question does not test SQL. It tests if you read the nouns.

> [!TIP]
> In an exam question, find the words *statement* and *clause* first. Ask of
> each one: is this the whole, or a part? Then read the rest.

## The other words on the ladder

From small to large:

| Word | What it is | Example |
|---|---|---|
| **Keyword** | A word that T-SQL owns | `SELECT`, `FROM`, `AS`, `DISTINCT` |
| **Expression** | Something that gives one value | `ListPrice * 1.1`, `Name`, `42` |
| **Predicate** | A test: true or false | `ListPrice > 100`, `Color IS NULL` |
| **Clause** | A part of a statement, starts with a keyword | `WHERE ListPrice > 100` |
| **Statement** | One complete command | `SELECT … FROM … WHERE …;` |
| **Batch** | Statements sent to the server together | All that is between two `GO` lines |

Three more that you will meet:

- A **query** is a statement that reads data. In practice: a `SELECT`
  statement.
- `SELECT` is not the only statement. `INSERT`, `UPDATE`, `DELETE`,
  `CREATE TABLE` and `GRANT` are statements too, and each has its own clauses.
  `UPDATE` has a `SET` clause and a `WHERE` clause.
- `GO` is not T-SQL. It is a word for the tool: "send what is above to the
  server now".

## Key takeaways

- **Statement** = the complete command. **Clause** = one part of it.
- A statement has clauses. A clause never has statements.
- "SELECT" names a statement and also its first clause. Read the noun.
- The `SELECT` statement has **six principal clauses**: `SELECT`, `FROM`,
  `WHERE`, `GROUP BY`, `HAVING`, `ORDER BY`. Only `SELECT` is required.
- Smaller than a clause: keyword, expression, predicate. Larger than a
  statement: batch.
- In a question, a wrong noun can be the only error in an option.

Next: [column aliases](05-column-aliases.md).
