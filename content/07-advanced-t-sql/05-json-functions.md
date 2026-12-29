---
title: "JSON functions"
lede: An app sends JSON, and an app wants JSON back. T-SQL can read a value from JSON, turn JSON into rows, build JSON from rows, and check JSON. The exam gives a scenario and asks for the function.
quiz:
  - q: "Which function returns the array in $.items as JSON text?"
    options:
      - "JSON_VALUE"
      - "JSON_QUERY"
      - "ISJSON"
    answer: 1
    why: "JSON_QUERY returns an object or an array. JSON_VALUE returns a scalar, and gives NULL for an array."
  - q: "What is the return type of JSON_VALUE?"
    options:
      - "nvarchar(4000)"
      - "The type of the JSON value: int, bit, and so on"
      - "nvarchar(max)"
    answer: 0
    why: "Always text. CAST it before you calculate, compare as a number, or sort."
  - q: "OPENJSON(@json) with no WITH clause returns which columns?"
    options:
      - "One column for each property"
      - "key, value, type"
      - "id, name, value"
    answer: 1
    why: "The default schema is always these three. A WITH clause gives your own typed columns."
  - q: "Some orders have NULL in the JSON column. The report must show all orders. Which one?"
    options:
      - "CROSS APPLY OPENJSON(…)"
      - "OUTER APPLY OPENJSON(…)"
      - "INNER JOIN OPENJSON(…)"
    answer: 1
    why: "CROSS APPLY drops a row when OPENJSON returns nothing for it. OUTER APPLY keeps it, with NULL in the JSON columns."
  - q: "JSON_VALUE(@j, 'strict $.email') and the property is missing. What happens?"
    options:
      - "NULL"
      - "An error"
      - "An empty string"
    answer: 1
    why: "lax (the default) returns NULL. strict raises an error."
  - q: "A query filters 100,000 rows on JSON_VALUE(Attributes, '$.brand') and is slow. What do you add?"
    options:
      - "A computed column on the JSON_VALUE expression, and an index on it"
      - "ISJSON in the WHERE clause"
      - "FOR JSON PATH"
    answer: 0
    why: "The index makes a seek possible, and the JSON is not parsed for each row at query time."
---

# JSON Functions

## 1. Four jobs

The mobile app of the ordering app sends a cart as JSON. The chat bot wants
its answer data as JSON. The database is in the middle, and it has four
jobs.

![A map of the JSON functions in four jobs: read one value, make rows, build JSON, and check.](json-1-four-jobs.svg)

```check
{
  "tag": "Predict",
  "q": "The app sends one cart with 3 items as a JSON array. You must insert 3 rows into dbo.OrderItems. Which job is it?",
  "options": [
    "Read one value",
    "Make rows from JSON",
    "Build JSON"
  ],
  "answer": 1,
  "hints": ["One value is one cell. You need three rows.", null, "That is the other direction: from rows to JSON."],
  "why": "An array to rows is the job of OPENJSON. Find the job first, and only two or three functions are left."
}
```

## 2. Read one value: JSON_VALUE or JSON_QUERY

A **path** says where the value is. `$` is the document, a dot goes into a
property, `[0]` is the **first** element of an array.

![On the left, a JSON document of an order. On the right, seven calls. JSON_VALUE returns the scalars. JSON_QUERY returns the customer object and the items array. The wrong function for the type returns NULL.](json-2-value-or-query.svg)

| | `JSON_VALUE` | `JSON_QUERY` |
|---|---|---|
| Returns | A **scalar**: text, number, true/false | An **object** or an **array** |
| Type | `nvarchar(4000)` | `nvarchar(max)`, as JSON text |
| Used on the other kind | `NULL` | `NULL` |

```check
{
  "tag": "Exam style",
  "q": "The Details column holds {\"customer\":{\"id\":42,\"name\":\"Asha\"},\"total\":150}. You need the full customer object to pass to a second service. Which expression?",
  "options": [
    "JSON_VALUE(Details, '$.customer')",
    "JSON_QUERY(Details, '$.customer')",
    "JSON_VALUE(Details, '$.customer.*')"
  ],
  "answer": 1,
  "hints": ["The customer is an object, not a scalar. JSON_VALUE returns NULL.", null, "A path in T-SQL has no such wildcard here."],
  "why": "An object or an array: JSON_QUERY. It returns {\"id\":42,\"name\":\"Asha\"} as JSON text."
}
```

```check
{
  "tag": "Exam style",
  "q": "ORDER BY JSON_VALUE(Details, '$.total') DESC puts an order of 90 before an order of 150. Why?",
  "options": [
    "JSON_VALUE returns text, so '90' is after '150' in text order",
    "DESC does not work with JSON",
    "The path is wrong"
  ],
  "answer": 0,
  "hints": [null, "ORDER BY sorts what it gets. It got text.", "A wrong path gives NULL for all rows."],
  "why": "JSON_VALUE always returns nvarchar(4000). Write CAST(JSON_VALUE(Details, '$.total') AS decimal(10,2)) to sort or calculate."
}
```

### lax and strict

A path has a **mode**. You write it at the start of the path.

| Path | The property is missing |
|---|---|
| `'$.email'` or `'lax $.email'` (default) | `NULL` |
| `'strict $.email'` | An **error**: *Property cannot be found on the specified JSON path* |

Use `lax` when a missing property is normal. Use `strict` when it is a data
problem that must stop the statement.

## 3. Make rows: OPENJSON

`OPENJSON` is a **table-valued function**. It goes in `FROM`.

![On the left, a JSON array with three objects. In the middle, OPENJSON with no WITH clause returns the columns key, value and type. On the right, OPENJSON with a WITH clause returns the typed columns ID, Name and Price.](json-3-openjson.svg)

```sql
SELECT ID, Name, Price
FROM OPENJSON(@json)
WITH ( ID    int            '$.id',
       Name  nvarchar(50)   '$.name',
       Price decimal(10,2)  '$.price' );
```

The cart is in a column, one JSON document for each order. `CROSS APPLY`
runs `OPENJSON` for each row of the table:

```sql
SELECT o.OrderID, i.Product, i.Qty
FROM dbo.Orders AS o
CROSS APPLY OPENJSON(o.Details, '$.items')
            WITH ( Product nvarchar(100) '$.product',
                   Qty     int           '$.qty' ) AS i;
```

```check
{
  "tag": "Exam style",
  "q": "dbo.Orders has 1,000 rows. In 50 of them Details is NULL. The query above with CROSS APPLY returns items for how many orders?",
  "options": [
    "1,000. The 50 show NULL items",
    "950. The 50 orders are not in the result",
    "0. One NULL makes the statement fail"
  ],
  "answer": 1,
  "hints": ["That is OUTER APPLY.", null, "OPENJSON on NULL returns no rows. It is not an error."],
  "why": "CROSS APPLY works as an inner join: no rows from the function, no row in the result. OUTER APPLY works as a left join and keeps the 50 orders."
}
```

## 4. Build JSON

![Three product rows. JSON_OBJECT makes one JSON object for each row. JSON_ARRAYAGG with GROUP BY puts the objects of each category in one array.](json-4-build.svg)

| Function | Makes | Example |
|---|---|---|
| `JSON_OBJECT('key': value, …)` | One object `{ }` | `JSON_OBJECT('id': ProductID, 'name': Name)` |
| `JSON_ARRAY(v1, v2, …)` | One array `[ ]` from the values you list | `JSON_ARRAY('gym', 'indoor')` |
| `JSON_ARRAYAGG(expr)` | One array from **many rows**. An aggregate, as `SUM` is | With `GROUP BY` |
| `FOR JSON PATH` | The full result set as JSON | At the end of a `SELECT` |

The chat bot wants each category with its products in one JSON value:

```sql
SELECT c.Name AS Category,
       JSON_ARRAYAGG( JSON_OBJECT('name': p.Name, 'price': p.Price) ) AS Products
FROM dbo.Categories AS c
JOIN dbo.Products   AS p ON p.CategoryID = c.CategoryID
GROUP BY c.Name;
```

The three functions are in **SQL Server 2022 and later, Azure SQL Database
and SQL database in Fabric**. On an older version, use `FOR JSON PATH`.

With `FOR JSON PATH`, a dot in a column alias makes a nested object:

```sql
SELECT ProductID AS 'product.id', Name AS 'product.name'
FROM dbo.Products
FOR JSON PATH, ROOT('products');
-- {"products":[{"product":{"id":680,"name":"Trail shoes"}}]}
```

The options of `FOR JSON` are in
[Rows to JSON for the model](/learn/rag/rows-to-json).

```check
{
  "tag": "Exam style",
  "q": "For each customer you need ONE row with a JSON array of all their order IDs, for example [71774,71776]. The database is Azure SQL Database. Which expression?",
  "options": [
    "JSON_ARRAY(OrderID) … GROUP BY CustomerID",
    "JSON_ARRAYAGG(OrderID) … GROUP BY CustomerID",
    "JSON_QUERY(OrderID) … GROUP BY CustomerID"
  ],
  "answer": 1,
  "hints": ["JSON_ARRAY makes an array from the values in its own argument list, in one row. It is not an aggregate.", null, "JSON_QUERY reads from JSON. It does not build it."],
  "why": "Many rows into one array is an aggregate: JSON_ARRAYAGG, with GROUP BY."
}
```

## 5. Check

| Function | Question | Returns |
|---|---|---|
| `ISJSON(text)` | Is this valid JSON? | 1, 0, or `NULL` for `NULL` |
| `JSON_PATH_EXISTS(json, path)` | Is this path in the document? | 1 or 0 |
| `JSON_CONTAINS(json, value, path)` | Is this value at this path? | 1 or 0 |

```sql
SELECT ISJSON('{"name":"test"}');                          -- 1
SELECT ISJSON('not json');                                 -- 0
SELECT JSON_PATH_EXISTS(@j, '$.customer.email');           -- 0, no such property
SELECT JSON_CONTAINS('{"tags":["gym","indoor"]}', '"gym"', '$.tags');   -- 1
```

```check
{
  "tag": "Exam style",
  "q": "The Attributes column is nvarchar(max). Some old rows hold text that is not JSON, and a query with JSON_VALUE fails on them. You must keep only the rows with valid JSON. What do you add?",
  "options": [
    "WHERE ISJSON(Attributes) = 1",
    "WHERE JSON_PATH_EXISTS(Attributes, '$') = 1",
    "WHERE Attributes IS NOT NULL"
  ],
  "answer": 0,
  "hints": [null, "That function also needs valid JSON to read.", "Text that is not JSON is also not NULL."],
  "why": "ISJSON is the test for well-formed JSON. It is also used in a CHECK constraint, so that bad text cannot be inserted."
}
```

## 6. Make it fast: a computed column and an index

A customer tells the bot: *"Only Contoso products."* The brand is a property
in the JSON of each product.

```check
{
  "tag": "Predict",
  "q": "WHERE JSON_VALUE(Attributes, '$.brand') = 'Contoso' on 100,000 rows, with no index on it. How does the engine find the rows?",
  "options": [
    "It goes directly to the Contoso rows",
    "It reads each row and parses its JSON",
    "It uses the primary key"
  ],
  "answer": 1,
  "hints": ["Nothing is sorted by brand, so there is no place to go to.", null, "The primary key is sorted by ID, not by brand."],
  "why": "A function on a column is not sargable. All rows are read, and the JSON of each one is parsed, for each query."
}
```

![On the left, JSON_VALUE in WHERE with no index: the engine reads and parses all rows. On the right, a computed column with an index: the engine seeks to the Contoso rows and parses nothing.](json-5-computed-column.svg)

```sql
ALTER TABLE dbo.Products
ADD Brand AS JSON_VALUE(Attributes, '$.brand');            -- computed column

CREATE INDEX IX_Products_Brand ON dbo.Products (Brand);    -- seek
```

| Computed column | The value is |
|---|---|
| Default (virtual) | Calculated when a query reads it |
| `PERSISTED` | Stored in the table. The JSON is parsed at `INSERT` and `UPDATE` only |

For a number, put the `CAST` in the column:
`AS CAST(JSON_VALUE(Attributes, '$.price') AS decimal(10,2)) PERSISTED`.

```check
{
  "tag": "Exam style",
  "q": "A report filters on the JSON property $.category and sorts on $.brand, many times each minute. Which TWO steps give the most improvement?",
  "options": [
    "Add computed columns for the two JSON_VALUE expressions",
    "Create an index on the computed columns",
    "Change the path mode to strict",
    "Replace JSON_VALUE with JSON_QUERY"
  ],
  "answer": [0, 1],
  "hints": [null, null, "strict changes what a missing property does. It does not change the speed.", "JSON_QUERY is for objects and arrays, and it is also parsed for each row."],
  "why": "Properties that you use in WHERE, JOIN or ORDER BY: a computed column, then an index on it."
}
```

> [!WARNING]
> **Exam traps**
>
> - **`JSON_VALUE`** = scalar. **`JSON_QUERY`** = object or array. The wrong
>   one returns `NULL`.
> - `JSON_VALUE` returns **`nvarchar(4000)`**. `CAST` it for numbers.
> - Array index starts at **0**.
> - **lax** (default) → `NULL`. **strict** → error.
> - `OPENJSON` with no `WITH`: **key, value, type**. Type 4 = array, 5 =
>   object.
> - **`CROSS APPLY`** drops rows with no JSON. **`OUTER APPLY`** keeps them.
> - `JSON_ARRAY` = the values you list. **`JSON_ARRAYAGG`** = many rows.
> - `JSON_OBJECT`, `JSON_ARRAY`, `JSON_ARRAYAGG`: SQL Server **2022** and
>   later. Before: `FOR JSON PATH`.
> - `ISJSON(NULL)` is **`NULL`**, not 0.
> - Slow filter on a JSON property → **computed column + index**.

Next: [the same facts on one page](06-json-functions-exam-summary.md).
