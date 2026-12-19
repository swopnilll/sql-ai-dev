---
title: "Deterministic or randomized"
lede: Each encrypted column has an encryption type. Deterministic gives the same ciphertext for the same value. Randomized gives a different ciphertext each time. One lets you search. The other is more secure.
quiz:
  - q: "The Title column uses deterministic encryption. Three rows have the title 'Mr.'. How do the three ciphertexts compare?"
    options:
      - All three are the same
      - All three are different
      - It changes with each query
    answer: 0
    why: Deterministic means that the same value gives the same ciphertext each time.
  - q: "The CompanyName column uses randomized encryption. Two rows have the same company name. How do the two ciphertexts compare?"
    options:
      - They are the same
      - They are different
      - They are both NULL
    answer: 1
    why: Randomized encrypts the same value differently each time.
  - q: "You must find a customer with WHERE EmailAddress = @email. Which encryption type does the column need?"
    options:
      - Deterministic
      - Randomized
      - The two types work
    answer: 0
    why: The engine can only compare ciphertext. That works when the same value always gives the same ciphertext.
  - q: "Which operation works on a column with deterministic encryption?"
    options:
      - "LIKE '%bike%'"
      - "ORDER BY, in alphabetical order"
      - GROUP BY
      - "A range search with > and <"
    answer: 2
    why: GROUP BY only needs to know if two values are equal. LIKE, sorting and ranges need the value itself.
  - q: "What is the weak point of deterministic encryption?"
    options:
      - It is slower than randomized
      - A person who sees the ciphertext can see which rows have the same value
      - It cannot be decrypted
    answer: 1
    why: With few different values, for example a title or a yes/no column, the pattern can show the data.
  - q: "A column holds a salary. Nobody searches by it, joins on it or groups by it. Which type do you use?"
    options:
      - Deterministic
      - Randomized
    answer: 1
    why: If the engine does not have to compare the values, use the more secure type.
  - q: "Can a column with randomized encryption be the key of an index?"
    options:
      - "Yes"
      - "No"
    answer: 1
    why: An index is a sorted list for a search by value. With randomized encryption the engine cannot find a value.
---

# Deterministic or Randomized

The engine has only ciphertext. So how can it run
`WHERE EmailAddress = @email`?

It compares **ciphertext with ciphertext**. That works only if the same
value always gives the same ciphertext. You decide that for each
column, with the **encryption type**.

![On the left, deterministic encryption of the Title column: each "Mr." becomes the same ciphertext. On the right, randomized encryption of the CompanyName column: "A Bike Store" becomes a different ciphertext in each row.](sec-4-deterministic-or-randomized.svg)

## Deterministic

> **Deterministic encryption**: the same plain text always gives the
> same ciphertext.

The engine cannot read the values, but it can see that two of them are
**equal**. Each operation that needs only "equal or not equal" works:

| Works | Example |
|---|---|
| Point lookup | `WHERE EmailAddress = @email`, `IN (…)` |
| Equality join | `JOIN … ON a.Email = b.Email` |
| Grouping | `GROUP BY Title` |
| Remove repeated values | `SELECT DISTINCT Title` |
| Indexing | An index on the column, used by the searches above |

**The weak point.** A person who sees the ciphertext sees the pattern.
In `Title`, most rows have the same ciphertext, a smaller group has a
second one. It is easy to guess which is "Mr." and which is "Ms.". No
key is necessary.

> [!WARNING]
> Do not use deterministic encryption on a column with few different
> values: a title, a gender, a yes/no flag, a status.

## Randomized

> **Randomized encryption**: the same plain text gives a different
> ciphertext each time.

Two customers of "A Bike Store" have two different ciphertexts. A
person who sees the column learns nothing. It is the more secure type.

The cost: the engine cannot see that two values are equal. So there is
**no searching, no grouping, no indexing and no joining** on the
column. You can only store the value and read it back.

## Side by side

| | Deterministic | Randomized |
|---|---|---|
| Same value gives | The same ciphertext | A different ciphertext each time |
| `=`, `IN` | Yes | No |
| Equality `JOIN` | Yes | No |
| `GROUP BY`, `DISTINCT` | Yes | No |
| Index on the column | Yes | No |
| Shows which rows are equal | Yes | No |
| Security | Lower | Higher |

For the two types, these do **not** work: `LIKE`, `ORDER BY` in the
order of the real values, `>` and `<`, `SUM`. They need the value
itself, not only "equal or not".

## Which one

One question: **does the engine have to compare this column?**

- **Yes**, you search by it, join on it or group by it: deterministic.
  An email address for a login. A national identity number for a
  lookup.
- **No**, you only store it and show it: randomized. A salary. A
  diagnosis. A comment.

> [!NOTE]
> There is a more advanced form, Always Encrypted **with secure
> enclaves**. The engine does the work in a protected part of memory,
> and more operations become possible on randomized columns. Know that
> it exists. It is not in these notes.

## Key takeaways

- The encryption type is set **for each column**.
- **Deterministic**: same value, same ciphertext. The engine can do
  `=`, `IN`, equality joins, `GROUP BY`, `DISTINCT` and indexing.
- Deterministic shows **which rows have the same value**. A person can
  guess the data when there are few different values.
- **Randomized**: same value, different ciphertext each time. More
  secure.
- Randomized permits **no** searching, grouping, indexing or joining.
- Search by the column: deterministic. Only store and show it:
  randomized.
