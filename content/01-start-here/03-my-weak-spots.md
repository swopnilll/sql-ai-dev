---
title: My weak spots
lede: A running list of the questions I got wrong, what the real gap was, and the lesson that closes it. Read this page again before the exam.
mins: 2
---

# My Weak Spots

A wrong answer is useful only if it is written down. Each row is one gap:
what the question asked, why the answer was wrong, and where the fix is.

## The list

| # | Date | Topic | What went wrong | The rule to remember | Lesson |
|---|---|---|---|---|---|
| 1 | 9 Dec 2026 | Vocabulary: statement and clause | The four options used the same words in a different order: "statement made of clauses", "clause made of statements". I did not see which noun was the whole and which was the part. | A **statement** is the whole command. A **clause** is a part. The whole has parts, never the other way. | [Statement and clause](/learn/foundations/statement-and-clause) |
| 2 | 9 Dec 2026 | GROUP BY | A long-standing struggle, not one question. The middle of the query is hidden: rows go in, different rows come out, and it is not clear what the engine does between. | **Deal cards into piles.** For each row, find its box or start one, and update the running values. One row out for each box. `WHERE` removes rows before the boxes, `HAVING` removes boxes after. | [GROUP BY](/learn/foundations/group-by) · [HAVING](/learn/foundations/having) |

## The patterns

When some rows have the same cause, write the cause here.

- **Precise words.** The first gap was not about SQL. It was about the exact
  meaning of two words. This exam has many questions like that: *clause* and
  *statement*, *schema* and *owner*, *login* and *user*, *server* and
  *database*. When two words feel like the same thing, stop and learn the
  difference.

- **Seeing the steps.** `GROUP BY` hides its middle. The animations show it
  one row at a time. When a clause feels like magic, step through it on
  eight rows by hand before reading the rule.

## How to read a question with this weak spot

1. Find the nouns before the keywords.
2. For each noun, ask: is it the whole, or a part?
3. Remove the options where a part contains a whole.
4. Then read what is left.
