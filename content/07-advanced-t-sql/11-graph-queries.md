---
title: "Graph queries with MATCH"
lede: "Who knows whom, who bought what, who reports to whom: some data is a network. SQL Server stores a network in node tables and edge tables, and MATCH reads it with an arrow in place of joins. The exam asks for the table syntax, the direction of the arrow, and the parts of SHORTEST_PATH."
quiz:
  - q: "Which statement creates a table for relationships between nodes?"
    options:
      - "CREATE TABLE dbo.Knows (Since date) AS EDGE"
      - "CREATE TABLE dbo.Knows (Since date) AS NODE"
      - "CREATE EDGE dbo.Knows (Since date)"
    answer: 0
    why: "AS EDGE at the end of a normal CREATE TABLE. AS NODE is for the things that the edges connect."
  - q: "Which columns does the engine add to an edge table?"
    options:
      - "$node_id"
      - "$edge_id, $from_id, $to_id"
      - "$from_id and $to_id only"
    answer: 1
    why: "A node table gets $node_id. An edge table gets an id of its own and the two ends."
  - q: "In which clause is MATCH written?"
    options:
      - "FROM"
      - "WHERE"
      - "SELECT"
    answer: 1
    why: "The tables are listed in FROM with commas. The pattern goes in WHERE."
  - q: "MATCH(a-(k)->b-(k)->c) gives an error. Why?"
    options:
      - "A pattern can have only one hop"
      - "The edge alias k is used two times"
      - "The arrows must go in opposite directions"
    answer: 1
    why: "An edge alias is used one time only. Add the edge table to FROM a second time with a new alias."
  - q: "What does FOR PATH mark?"
    options:
      - "The tables in the part of a SHORTEST_PATH pattern that repeats"
      - "The start node"
      - "An index on the edge table"
    answer: 0
    why: "The edge table and the node table in the repeated part need FOR PATH in the FROM clause."
  - q: "From which version is SHORTEST_PATH available?"
    options:
      - "SQL Server 2016"
      - "SQL Server 2017"
      - "SQL Server 2019"
    answer: 2
    why: "Graph tables and MATCH: 2017. SHORTEST_PATH and edge constraints: 2019."
---

# Graph Queries with MATCH

## 1. The problem: a network, in tables with joins

The chat bot of the ordering app wants to say: *"People you know bought
these."* A customer knows other customers, and they know more customers.

```check
{
  "tag": "Predict",
  "q": "Relational tables: Person, and Knows(PersonID, FriendID). You want the friends of the friends of the friends of Asha. How many times is the table Knows in the query?",
  "options": ["1", "3", "It depends on the number of rows"],
  "answer": 1,
  "hints": ["One join gives only the direct friends.", null, "The number of joins comes from the number of steps, not from the data."],
  "why": "One join for each step, and each one is a self join with ON conditions. It works, but nobody can read it. A graph query writes the same thing as one line with arrows."
}
```

## 2. Nodes and edges

![On the left, a graph of three people and two products with arrows named Knows and Purchased. On the right, the same graph as tables: a node table with one row for each person, and an edge table with one row for each arrow.](graph-1-nodes-and-edges.svg)

| Word | Meaning | In the database |
|---|---|---|
| **Node** | A thing: a person, a product | A row in a **node table** |
| **Edge** | A relationship from one node to another. It has a **direction** | A row in an **edge table** |

```sql
CREATE TABLE dbo.Person
( PersonID int PRIMARY KEY, Name nvarchar(100) NOT NULL ) AS NODE;

CREATE TABLE dbo.Product
( ProductID int PRIMARY KEY, Name nvarchar(200) NOT NULL ) AS NODE;

CREATE TABLE dbo.Knows     ( Since date ) AS EDGE;
CREATE TABLE dbo.Purchased ( PurchaseDate date NOT NULL, Quantity int NOT NULL ) AS EDGE;
```

It is a normal `CREATE TABLE` with two words at the end. The engine adds the
columns that make it a graph:

| Table | Added by the engine | Holds |
|---|---|---|
| Node table | `$node_id` | The id of the node |
| Edge table | `$edge_id` | The id of the edge |
| | `$from_id` | The `$node_id` where the edge **starts** |
| | `$to_id` | The `$node_id` where the edge **ends** |

An edge table can have its own columns (a date, a quantity, a weight) or no
columns at all.

```check
{
  "tag": "Exam style",
  "q": "You must store 'customer X rated product Y with 4 stars on a date'. Where do the stars and the date go?",
  "options": [
    "In columns of the edge table dbo.Rated",
    "In the node table dbo.Person",
    "In the node table dbo.Product"
  ],
  "answer": 0,
  "hints": [null, "A person rates many products. One column in Person cannot hold them.", "A product is rated by many people."],
  "why": "The stars are a property of the relationship, not of the person and not of the product. Properties of a relationship are columns of the edge table."
}
```

## 3. Insert nodes and edges

A node is a normal `INSERT`. You do not write `$node_id`.

```sql
INSERT INTO dbo.Person (PersonID, Name)
VALUES (1, N'Asha'), (2, N'Ben'), (3, N'Chen');
```

An edge needs the two ends. You get them with a subquery on `$node_id`:

```sql
INSERT INTO dbo.Knows ($from_id, $to_id, Since)
VALUES ( (SELECT $node_id FROM dbo.Person WHERE PersonID = 1),   -- Asha
         (SELECT $node_id FROM dbo.Person WHERE PersonID = 2),   -- Ben
         '2024-06-01' );
```

| Rule | |
|---|---|
| `$from_id` and `$to_id` | Take a **`$node_id`**, not `PersonID` |
| `$node_id`, `$edge_id` | You **cannot insert** a value. The engine makes it |
| All four `$` columns | You **cannot update** them. To move an edge: delete it, insert a new one |

```check
{
  "tag": "Exam style",
  "q": "Ben now reports to a different manager. The edge table dbo.ReportsTo has a row from Ben to the old manager. How do you change it?",
  "options": [
    "UPDATE dbo.ReportsTo SET $to_id = (the new manager)",
    "DELETE the old edge and INSERT a new edge",
    "UPDATE dbo.Person SET $node_id = (the new manager)"
  ],
  "answer": 1,
  "hints": ["$from_id and $to_id cannot be updated.", null, "$node_id cannot be updated, and the manager is not a property of the node."],
  "why": "The ends of an edge are fixed. A new relationship is a new row in the edge table."
}
```

## 4. MATCH: an arrow in place of joins

```sql
SELECT c.Name, pr.Name AS Product, p.PurchaseDate
FROM dbo.Person AS c, dbo.Purchased AS p, dbo.Product AS pr     -- commas
WHERE MATCH(c-(p)->pr);
```

![The pattern MATCH(c-(p)->pr) in three pieces: a node alias, the edge alias in parentheses with an arrow, and a node alias. Three tests show that the arrow must follow the direction of the edge.](graph-2-match-arrow.svg)

| Rule | |
|---|---|
| Where | In the **`WHERE`** clause of a `SELECT` |
| `FROM` | The node and edge tables, with **commas**. No `JOIN … ON` |
| The arrow | `-(edge)->` or `<-(edge)-`. It **must** have a direction |
| With other conditions | **`AND`** only. `OR` and `NOT` with `MATCH` are not supported |

```check
{
  "tag": "Exam style",
  "q": "The edges in dbo.ReportsTo were inserted with $from_id = the employee and $to_id = the manager. The query uses MATCH(m-(r)->e), with m as the manager and e as the employee, and returns no rows. What do you change?",
  "options": [
    "MATCH(e-(r)->m)",
    "MATCH(m-(r)-e)",
    "Add FOR PATH to dbo.ReportsTo"
  ],
  "answer": 0,
  "hints": [null, "An edge in a pattern must have an arrow.", "FOR PATH is for SHORTEST_PATH."],
  "why": "The arrow goes from $from_id to $to_id: from the employee to the manager. MATCH(m<-(r)-e) is the same and is also correct."
}
```

## 5. More than one hop

![Two patterns with two hops. Friend of a friend uses the edge table dbo.Knows two times with two aliases. What the people I know bought uses two edge tables.](graph-3-hops.svg)

```sql
-- what did the people that Asha knows buy?
SELECT DISTINCT pr.Name
FROM dbo.Person AS a, dbo.Knows AS k, dbo.Person AS b,
     dbo.Purchased AS p, dbo.Product AS pr
WHERE MATCH(a-(k)->b-(p)->pr)
  AND a.Name = N'Asha';
```

For a friend of a friend, the same edge table is in `FROM` two times:

```sql
FROM dbo.Person AS a, dbo.Knows AS k1, dbo.Person AS b,
     dbo.Knows AS k2, dbo.Person AS c
WHERE MATCH(a-(k1)->b-(k2)->c)
  AND a.Name = N'Asha'
  AND c.Name <> a.Name;                 -- not Asha again
```

Two arrows can end at the same node. Inside `MATCH`, `AND` joins two
patterns:

```sql
WHERE MATCH(a-(p1)->pr<-(p2)-b)                   -- a and b bought the same product
WHERE MATCH(a-(p1)->pr AND b-(p2)->pr)            -- the same
```

```check
{
  "tag": "Exam style",
  "q": "You need the products that were bought by a person that Asha knows, where that person is in the same city as Asha. Which pattern is the base of the query?",
  "options": [
    "MATCH(a-(k)->b-(p)->pr) AND a.City = b.City",
    "MATCH(a-(k)->b-(k)->pr) AND a.City = b.City",
    "MATCH(a-(k)->b) OR MATCH(b-(p)->pr)"
  ],
  "answer": 0,
  "hints": [null, "The alias k is used two times, and Knows does not go from a person to a product.", "MATCH cannot be combined with OR."],
  "why": "Two hops over two edge tables, and a normal predicate on the node columns with AND."
}
```

## 6. SHORTEST_PATH: a depth you do not know

*"Everybody that Asha can reach in 1 to 3 steps."* The number of hops is not
fixed, so one fixed pattern cannot say it.

![An animation. A chain of five people. SHORTEST_PATH with the quantifier 1 to 3 starts at Asha and reaches Ben in 1 hop, Chen in 2 and Dana in 3. Eli is 4 hops away and is not reached. The result has the last node, the path and the number of hops.](graph-4-shortest-path.svg)

```sql
SELECT s.Name,
       LAST_VALUE(r.Name)       WITHIN GROUP (GRAPH PATH) AS Reached,
       STRING_AGG(r.Name, '->') WITHIN GROUP (GRAPH PATH) AS Path,
       COUNT(r.Name)            WITHIN GROUP (GRAPH PATH) AS Hops
FROM dbo.Person AS s,
     dbo.Knows  FOR PATH AS k,
     dbo.Person FOR PATH AS r
WHERE MATCH(SHORTEST_PATH( s(-(k)->r){1,3} ))
  AND s.Name = N'Asha';
```

| Part | Meaning |
|---|---|
| `SHORTEST_PATH( … )` | Only inside `MATCH` |
| `( -(k)->r )` | The part that repeats |
| `+` | 1 or more times, no upper limit |
| `{1,n}` | From 1 to `n` times |
| `FOR PATH` | On each table in the part that repeats |
| `WITHIN GROUP (GRAPH PATH)` | On each aggregate that reads a `FOR PATH` table |

A column of a `FOR PATH` table cannot be in the `SELECT` list directly. A
path has many nodes, so you must say which one, or how to put them together:

| Aggregate | Returns |
|---|---|
| `LAST_VALUE(r.Name)` | The **last** node of the path |
| `STRING_AGG(r.Name, '->')` | The path as text |
| `COUNT(r.Name)` | The number of hops. `COUNT(*)` is **not** permitted |
| `SUM`, `AVG`, `MIN`, `MAX` | Over the values on the path |

| `SHORTEST_PATH` returns | |
|---|---|
| **One** shortest path for each pair of nodes | Not all shortest paths, not all paths |
| The path with the fewest **hops** | It does not use a weight column |

```check
{
  "tag": "Exam style",
  "q": "A SHORTEST_PATH query has FROM dbo.Person AS s, dbo.Knows AS k, dbo.Person AS r and fails. The pattern is s(-(k)->r)+. What is missing?",
  "options": [
    "FOR PATH on dbo.Knows and on the second dbo.Person",
    "FOR PATH on all three tables",
    "A JOIN between the tables"
  ],
  "answer": 0,
  "hints": [null, "s is the start. It is not in the part that repeats.", "A graph query lists the tables with commas."],
  "why": "The tables inside the repeated parentheses, k and r, need FOR PATH. The start node does not."
}
```

## 7. Edge constraints

By default, an edge can connect **any** node to any node, and a node can be
deleted while edges still point to it. An **edge constraint** fixes the
two things.

```sql
CREATE TABLE dbo.Purchased
( PurchaseDate date NOT NULL,
  CONSTRAINT EC_Purchased CONNECTION (dbo.Person TO dbo.Product)
      ON DELETE CASCADE
) AS EDGE;
```

| | |
|---|---|
| `CONNECTION (A TO B)` | Only edges from node table A to node table B |
| `CONNECTION (A TO B, C TO B)` | Two clauses in one constraint: one **or** the other |
| Two constraints on one edge table | The two must be true: **and** |
| `ON DELETE NO ACTION` | A node with edges cannot be deleted: an error |
| `ON DELETE CASCADE` | Delete the node, and its edges are deleted |

```check
{
  "tag": "Exam style",
  "q": "When a customer is deleted from the node table dbo.Person, all its rows in the edge table dbo.Purchased must go too, with no application code. What do you create?",
  "options": [
    "An edge constraint with CONNECTION (dbo.Person TO dbo.Product) ON DELETE CASCADE",
    "A FOREIGN KEY on $from_id",
    "A MATCH in a DELETE statement"
  ],
  "answer": 0,
  "hints": [null, "The ends of an edge are protected by an edge constraint, not by a foreign key.", "MATCH is for a SELECT."],
  "why": "The edge constraint says which node tables the edge connects, and ON DELETE CASCADE removes the edges with the node."
}
```

## 8. Graph, relational or a recursive CTE

| The data and the question | Use |
|---|---|
| Attributes, filters, sums. Few relationships, fixed depth | Normal tables and joins |
| One tree, each row has one parent, unknown depth | A [recursive CTE](01-common-table-expressions.md) |
| A **network**: many-to-many, the relationships are the main thing | Graph tables + `MATCH` |
| Reachable nodes, the shortest way, unknown depth in a network | `SHORTEST_PATH` |

Graph tables are tables. You can join them with normal tables and create
indexes on them. An index on `($from_id, $to_id)` is recommended for
lookups along the direction of the edge.

A node or edge table **cannot** be: a temporary table, a table variable, a
temporal table, or a memory-optimized table. A query over graph objects of
two databases is not supported.

> [!WARNING]
> **Exam traps**
>
> - **`AS NODE`** / **`AS EDGE`** at the end of `CREATE TABLE`.
> - Node: `$node_id`. Edge: `$edge_id`, **`$from_id`**, **`$to_id`**.
> - Insert an edge with **`$node_id`** values from a subquery, not the
>   business key.
> - `MATCH` goes in **`WHERE`**. `FROM` has **commas**.
> - No rows? The **arrow** points the wrong way.
> - An **edge alias one time only**. The same edge table two times = two
>   aliases.
> - `MATCH` with **`AND`** only. No `OR`, no `NOT`.
> - `SHORTEST_PATH`: **`FOR PATH`** + **`WITHIN GROUP (GRAPH PATH)`**.
> - `+` = 1 or more. `{1,3}` = 1 to 3.
> - Graph and `MATCH`: SQL Server **2017**. `SHORTEST_PATH` and edge
>   constraints: **2019**.

Next: [the same facts on one page](12-graph-queries-exam-summary.md).
