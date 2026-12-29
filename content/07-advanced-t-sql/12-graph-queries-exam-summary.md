---
title: "Graph queries: the exam summary"
lede: "SQL Graph on one page: node and edge tables, the MATCH pattern, SHORTEST_PATH, edge constraints, the versions and the traps."
mins: 5
quiz:
  - q: "What do you put in $from_id when you insert an edge?"
    options:
      - "The primary key of the start row, for example PersonID"
      - "The $node_id of the start node"
      - "Nothing, the engine fills it"
    answer: 1
    why: "The two ends are $node_id values, usually from a subquery. The engine fills only $edge_id."
  - q: "Which pattern is NOT valid?"
    options:
      - "MATCH(a-(k)->b)"
      - "MATCH(a<-(k)-b)"
      - "MATCH(a-(k)-b)"
    answer: 2
    why: "An edge in a pattern must have an explicit direction."
  - q: "Which quantifier means 'one or more hops'?"
    options:
      - "*"
      - "+"
      - "{0,n}"
    answer: 1
    why: "The two quantifiers are + and {1,n}."
  - q: "Which aggregate returns the last node of a path?"
    options:
      - "LAST_VALUE(r.Name) WITHIN GROUP (GRAPH PATH)"
      - "MAX(r.Name) WITHIN GROUP (GRAPH PATH)"
      - "LAST_NODE(r.Name)"
    answer: 0
    why: "LAST_VALUE with WITHIN GROUP (GRAPH PATH). MAX gives the largest value on the path, not the last."
  - q: "What does an edge table permit by default, with no edge constraint?"
    options:
      - "Only edges between rows of the same node table"
      - "An edge from any node to any node"
      - "No edges until a constraint is created"
    answer: 1
    why: "CONNECTION (A TO B) limits the node tables that an edge connects."
  - q: "A node table cannot be:"
    options:
      - "Indexed"
      - "Joined with a normal table"
      - "A temporary table"
    answer: 2
    why: "Also not a table variable, a temporal table or a memory-optimized table."
---

# Graph queries: the exam summary

The pictures and the questions are in
[the lesson before this one](11-graph-queries.md).

## The objects

| | Node table | Edge table |
|---|---|---|
| Holds | The things | The relationships, each with a direction |
| Create | `CREATE TABLE … AS NODE` | `CREATE TABLE … AS EDGE` |
| Added by the engine | `$node_id` | `$edge_id`, `$from_id`, `$to_id` |
| Own columns | Yes | Optional: properties of the relationship |
| Insert | Normal. No value for `$node_id` | Give `$from_id` and `$to_id` as **`$node_id`** values |
| Update the `$` columns | Not permitted | Not permitted: delete the edge and insert a new one |

```sql
CREATE TABLE dbo.Person ( PersonID int PRIMARY KEY, Name nvarchar(100) ) AS NODE;
CREATE TABLE dbo.Knows  ( Since date ) AS EDGE;

INSERT INTO dbo.Knows ($from_id, $to_id, Since)
VALUES ( (SELECT $node_id FROM dbo.Person WHERE PersonID = 1),
         (SELECT $node_id FROM dbo.Person WHERE PersonID = 2), '2024-06-01' );
```

## MATCH

```sql
SELECT a.Name, b.Name
FROM dbo.Person AS a, dbo.Knows AS k, dbo.Person AS b
WHERE MATCH(a-(k)->b)
  AND a.Name = N'Asha';
```

| Pattern | Meaning |
|---|---|
| `a-(k)->b` | An edge `k` from `a` to `b` |
| `a<-(k)-b` | An edge `k` from `b` to `a` |
| `a-(k1)->b-(k2)->c` | Two hops |
| `a-(p1)->x<-(p2)-b` | `a` and `b` point to the same node |
| `a-(p1)->x AND b-(p2)->x` | The same, with `AND` inside `MATCH` |

| Rule | |
|---|---|
| Clause | `WHERE` of a `SELECT` |
| `FROM` | Tables with commas, no `JOIN` |
| Direction | Required. It goes from `$from_id` to `$to_id` |
| Edge alias | **One time only** in a `MATCH` |
| Node alias | Can repeat |
| `AND` | Permitted |
| `OR`, `NOT` | **Not** supported with `MATCH` |

## SHORTEST_PATH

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

| Part | Fact |
|---|---|
| `SHORTEST_PATH` | Only inside `MATCH` |
| `+` | 1 or more hops |
| `{1,n}` | 1 to `n` hops |
| `FOR PATH` | On the tables in the part that repeats |
| Columns of `FOR PATH` tables | Only through an aggregate with `WITHIN GROUP (GRAPH PATH)` |
| Aggregates | `STRING_AGG`, `LAST_VALUE`, `SUM`, `AVG`, `MIN`, `MAX`, `COUNT` (no `COUNT(*)`) |
| Result | **One** shortest path for each pair, by number of hops. No weights, not all paths |

## Edge constraints

```sql
CONSTRAINT EC_Purchased CONNECTION (dbo.Person TO dbo.Product) ON DELETE CASCADE
```

| | |
|---|---|
| No constraint | An edge can connect any two nodes. A node with edges can be deleted |
| `CONNECTION (A TO B)` | Only from A to B. The nodes must exist |
| Clauses in one constraint | **OR** |
| Two constraints | **AND** |
| `ON DELETE NO ACTION` | Error when a node with edges is deleted |
| `ON DELETE CASCADE` | The edges of the deleted node are deleted |
| Index | Not created by the constraint. Create one on `($from_id, $to_id)` |

## Which one for the scenario

| The question says | Use |
|---|---|
| "Friends of friends", "recommendations", "a network", many self joins | Graph tables + `MATCH` |
| "Reachable within n steps", "the shortest connection", "unknown depth" | `SHORTEST_PATH` |
| "The relationship has a date / a weight" | Columns on the **edge** table |
| "Only customers can purchase products" | Edge constraint `CONNECTION (… TO …)` |
| "Delete the edges with the node" | `ON DELETE CASCADE` |
| "The query returns no rows" | The direction of the arrow |
| "Syntax error on a repeated edge" | A second alias for the edge table |
| One tree, one parent for each row | A recursive CTE is enough |
| Filters and sums on attributes | Normal tables |

## Versions and limits

| | |
|---|---|
| Graph tables, `MATCH` | SQL Server **2017** and later, Azure SQL Database, SQL database in Fabric |
| `SHORTEST_PATH`, edge constraints | SQL Server **2019** and later |
| Not possible as a node or edge table | Temporary table, table variable, temporal table, memory-optimized table |
| Not supported | A query over graph objects of two databases |

## Traps

| # | The trap | The fact |
|---|---|---|
| 1 | `CREATE NODE TABLE …` | `CREATE TABLE … AS NODE`. |
| 2 | `PersonID` in `$from_id` | It takes a `$node_id`. |
| 3 | `UPDATE … SET $to_id = …` | Not permitted. Delete and insert. |
| 4 | `MATCH` in the `FROM` clause, or with `JOIN` | `WHERE`, and commas in `FROM`. |
| 5 | An arrow against the direction of the edge | No rows, no error. |
| 6 | The same edge alias two times | An error. Two aliases. |
| 7 | `MATCH(…) OR …` | Only `AND`. |
| 8 | `SHORTEST_PATH` with no `FOR PATH` | It fails. |
| 9 | `SELECT r.Name` from a `FOR PATH` table | Use `LAST_VALUE` or `STRING_AGG` with `WITHIN GROUP (GRAPH PATH)`. |
| 10 | "`SHORTEST_PATH` returns all paths" | One shortest path, by hops. |
| 11 | "An edge table checks its ends" | Only with an edge constraint. |
| 12 | `SHORTEST_PATH` on SQL Server 2017 | SQL Server 2019. |
