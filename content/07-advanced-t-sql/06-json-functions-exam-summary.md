---
title: "JSON functions: the exam summary"
lede: JSON in T-SQL on one page. Each function in one line, which one for which scenario, the defaults and the traps.
mins: 5
quiz:
  - q: "JSON_VALUE(@j, '$.items') where items is an array, in the default mode. What is the result?"
    options:
      - "The array as text"
      - "NULL"
      - "An error"
    answer: 1
    why: "JSON_VALUE is for scalars. In lax mode the wrong kind gives NULL. In strict mode it is an error."
  - q: "In the output of OPENJSON with no WITH clause, what does type = 4 mean?"
    options:
      - "A number"
      - "An array"
      - "An object"
    answer: 1
    why: "0 null, 1 string, 2 number, 3 boolean, 4 array, 5 object."
  - q: "Which one makes a single JSON array from the values of many rows?"
    options:
      - "JSON_ARRAY"
      - "JSON_ARRAYAGG"
      - "JSON_OBJECT"
    answer: 1
    why: "AGG = aggregate. JSON_ARRAY takes the values that you list in one call."
  - q: "ISJSON(NULL) returns:"
    options:
      - "0"
      - "1"
      - "NULL"
    answer: 2
    why: "NULL in, NULL out. Valid JSON is 1 and other text is 0."
  - q: "Which path makes a missing property an error?"
    options:
      - "'lax $.email'"
      - "'strict $.email'"
      - "'$.email'"
    answer: 1
    why: "lax is the default and returns NULL."
  - q: "What does PERSISTED do on a computed column over JSON_VALUE?"
    options:
      - "It stores the value, so the JSON is parsed only at INSERT and UPDATE"
      - "It makes the column an index"
      - "It checks that the JSON is valid"
    answer: 0
    why: "A computed column with no PERSISTED is calculated when a query reads it."
---

# JSON functions: the exam summary

The pictures and the questions are in
[the lesson before this one](05-json-functions.md).

## The functions

| Job | Function | Returns |
|---|---|---|
| Read | `JSON_VALUE(json, path)` | A **scalar**, as `nvarchar(4000)` |
| Read | `JSON_QUERY(json, path)` | An **object** or an **array**, as JSON text |
| Rows | `OPENJSON(json [, path])` | Rows: `key`, `value`, `type` |
| Rows | `OPENJSON(…) WITH (col type 'path', …)` | Rows with your typed columns |
| Build | `JSON_OBJECT('key': value, …)` | `{ … }` |
| Build | `JSON_ARRAY(v1, v2, …)` | `[ … ]` from the values you list |
| Build | `JSON_ARRAYAGG(expr)` | `[ … ]` from many rows (aggregate) |
| Build | `SELECT … FOR JSON PATH` | The result set as JSON |
| Check | `ISJSON(text)` | 1, 0, or `NULL` for `NULL` |
| Check | `JSON_PATH_EXISTS(json, path)` | 1 or 0 |
| Check | `JSON_CONTAINS(json, value, path)` | 1 or 0 |

## Paths

| You write | Meaning |
|---|---|
| `$` | The full document |
| `$.customer.name` | A property in a property |
| `$.items[0]` | The **first** element. The index starts at 0 |
| `$.items[0].product` | A property of the first element |
| `lax $.email` (default) | Missing → `NULL` |
| `strict $.email` | Missing → **error** |

## Which one for the scenario

| The question says | Use |
|---|---|
| "Get the name / the price / one value from the JSON" | `JSON_VALUE` |
| "Get the nested object / the array, keep it as JSON" | `JSON_QUERY` |
| "Turn the array into rows", "insert the items", "join the JSON with a table" | `OPENJSON … WITH` |
| "For each row of the table, the elements of its JSON column" | `CROSS APPLY OPENJSON` |
| "…and keep the rows that have no JSON" | `OUTER APPLY OPENJSON` |
| "Make one JSON object from columns" | `JSON_OBJECT` |
| "One array for each group / each customer" | `JSON_ARRAYAGG` + `GROUP BY` |
| "Return the result set as JSON" (also before 2022) | `FOR JSON PATH` |
| "Keep only rows with valid JSON", "a CHECK constraint" | `ISJSON(col) = 1` |
| "Does the document have this property?" | `JSON_PATH_EXISTS` |
| "Does the array have this value?" | `JSON_CONTAINS` |
| "A missing property must stop the statement" | A `strict` path |
| "The filter on a JSON property is slow" | Computed column + index |

## OPENJSON

```sql
SELECT o.OrderID, i.Product, i.Qty
FROM dbo.Orders AS o
CROSS APPLY OPENJSON(o.Details, '$.items')
            WITH ( Product nvarchar(100) '$.product',
                   Qty     int           '$.qty' ) AS i;
```

| `type` | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| Means | null | string | number | boolean | **array** | **object** |

## Index a JSON property

```sql
ALTER TABLE dbo.Products
ADD Brand AS JSON_VALUE(Attributes, '$.brand') PERSISTED;

CREATE INDEX IX_Products_Brand ON dbo.Products (Brand);
```

| | |
|---|---|
| Computed column, default | Virtual. Calculated when it is read |
| `PERSISTED` | Stored. Parsed at `INSERT` and `UPDATE` only |
| Index on the column | A seek in place of a scan |
| A number | `AS CAST(JSON_VALUE(…) AS decimal(10,2))` |

## Versions

| Feature | Where |
|---|---|
| `JSON_VALUE`, `JSON_QUERY`, `OPENJSON`, `ISJSON`, `FOR JSON` | SQL Server 2016 and later, Azure SQL, Fabric |
| `JSON_OBJECT`, `JSON_ARRAY`, `JSON_ARRAYAGG`, `JSON_PATH_EXISTS` | SQL Server **2022** and later, Azure SQL Database, Fabric |

## Traps

| # | The trap | The fact |
|---|---|---|
| 1 | `JSON_VALUE` for an object or an array | `NULL`. Use `JSON_QUERY`. |
| 2 | `JSON_QUERY` for a scalar | `NULL`. Use `JSON_VALUE`. |
| 3 | Sort or compare `JSON_VALUE` as a number | It is `nvarchar(4000)`. `CAST` it. |
| 4 | `$.items[1]` for the first element | The index starts at 0. |
| 5 | "A missing property is an error" | Only with `strict`. The default `lax` gives `NULL`. |
| 6 | `OPENJSON` in the `SELECT` list | It is a table-valued function: `FROM` or `APPLY`. |
| 7 | `CROSS APPLY` and rows are missing | Rows with `NULL` JSON are dropped. `OUTER APPLY`. |
| 8 | `JSON_ARRAY(col)` with `GROUP BY` | Not an aggregate. `JSON_ARRAYAGG`. |
| 9 | `ISJSON(NULL)` = 0 | It is `NULL`. |
| 10 | `OPENJSON` = build JSON | It **reads** JSON. `FOR JSON` builds it. |
