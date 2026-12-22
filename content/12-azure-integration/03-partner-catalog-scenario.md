---
title: "Worked scenario: a partner product catalogue API"
lede: "Use a retail partner scenario to distinguish database objects, DAB entities, interfaces, operations, permissions, and roles. Each checkpoint asks you to make the least-privilege exam decision."
mins: 10
quiz:
  - q: "Which two RetailDB objects should a read-only partner be given through DAB?"
    options:
      - "ProductCatalog and GetProductAvailability"
      - "Products and WarehouseInventory"
      - "Every object in the dbo schema"
    answer: 0
    why: "The partner needs public product details and availability, not direct access to base products or inventory records. DAB should expose only the needed view and stored procedure."
  - q: "What is the relationship between dbo.ProductCatalog and the Product entity?"
    options:
      - "They are the same name for a newly created SQL table"
      - "Product is DAB's configured API name for the existing ProductCatalog view"
      - "ProductCatalog is the partner role"
    answer: 1
    why: "The database object remains dbo.ProductCatalog. Product is the configured entity through which DAB exposes that object."
  - q: "Which action should a partner role receive for a read-only view?"
    options:
      - "read"
      - "execute"
      - "delete"
    answer: 0
    why: "read applies to a table or view. execute is the action for a stored procedure."
  - q: "What must be true before an Entra-authenticated caller can select the custom partner role with X-MS-API-ROLE?"
    options:
      - "The caller's token must include the partner role"
      - "The caller chooses any role name in the header"
      - "The connection string contains partner"
    answer: 0
    why: "DAB rejects a custom role selection when the requested role is not present in the caller's token claims."
---

# Worked Scenario: a Partner Product Catalogue API

You are designing an Inventory Management System for a retailer. A partner
needs to see public products and check stock in a warehouse. It must **not**
change products or inventory.

Do not read this as a list of definitions. At each checkpoint, make the design
choice first; the worked example unlocks after your answer.

## The existing database

The Azure SQL Database is called `RetailDB`. These are existing database
objects:

| Object | Type | Purpose |
|---|---|---|
| `dbo.Products` | Table | Product records, including internal columns |
| `dbo.WarehouseInventory` | Table | Quantity by product and warehouse |
| `dbo.ProductCatalog` | View | Public product details joined and shaped for consumers |
| `dbo.GetProductAvailability` | Stored procedure | Receives a product and warehouse, then returns availability |

> **Database object** means a table, view, or stored procedure already in SQL
> Server. DAB does not create these objects. It creates a controlled API layer
> in front of selected ones.

## Checkpoint 1: choose the exposure allow-list

```check
{
  "tag": "Case-study decision",
  "q": "The partner must browse public products and check availability, but must not alter product or inventory records. Which two objects should DAB expose?",
  "options": [
    "dbo.ProductCatalog and dbo.GetProductAvailability",
    "dbo.Products and dbo.WarehouseInventory",
    "All four objects, so the partner can choose its own queries"
  ],
  "answer": 0,
  "hints": [null, "Those base tables contain the data the partner must not manage directly.", "A consumer requirement is not permission to expose every database object."],
  "why": "The view gives the partner the intended public shape, and the stored procedure gives it a controlled availability operation. The base tables stay unexposed."
}
```

To **expose an object** is to deliberately include that object in DAB's
configuration. It is an allow-list decision:

```mermaid
flowchart LR
  ProductTable[dbo.Products\nbase table] --> Catalog[dbo.ProductCatalog\npublic view]
  Inventory[dbo.WarehouseInventory\nbase table] --> Procedure[dbo.GetProductAvailability\nstored procedure]
  Catalog --> ProductEntity[Product entity]
  Procedure --> AvailabilityEntity[CheckAvailability entity]
  ProductEntity --> Partner[Partner API consumer]
  AvailabilityEntity --> Partner
```

The partner never needs a direct `Products` or `WarehouseInventory`
entity. This is often the safest answer when an exam stem says *public data*,
*read-only*, or *must not modify*.

## Checkpoint 2: separate an entity from its source object

```check
{
  "tag": "Name the layer",
  "q": "The configuration maps dbo.ProductCatalog to an entity named Product. What is Product?",
  "options": [
    "A new SQL table made by DAB",
    "The API-facing entity name that represents the existing view",
    "A Microsoft Entra application role"
  ],
  "answer": 1,
  "hints": ["DAB does not create the source table or view in this workflow.", null, "Roles control who may act; entities name what DAB exposes."],
  "why": "Product is the configured entity. The source object remains dbo.ProductCatalog, while consumers use the entity's API name."
}
```

Here is a focused DAB 2.x configuration fragment for the read-only view:

```json
{
  "entities": {
    "Product": {
      "source": {
        "object": "dbo.ProductCatalog",
        "type": "view"
      },
      "fields": [
        { "name": "ProductID", "primary-key": true },
        { "name": "ProductName" },
        { "name": "SKU" },
        { "name": "Price" }
      ],
      "permissions": [
        {
          "role": "partner",
          "actions": [ "read" ]
        }
      ]
    }
  }
}
```

The words do different jobs:

| Term | In this scenario |
|---|---|
| **Source object** | `dbo.ProductCatalog`, the existing SQL view |
| **Entity** | `Product`, the name DAB exposes to its interfaces |
| **Primary key field** | `ProductID`, which lets DAB identify a view row uniquely |
| **Permission** | The `partner` role has only `read` |

For a view, DAB needs a way to identify each row. In DAB 2.x, the `fields`
array can mark the key field with `primary-key: true`.

## Checkpoint 3: choose the operation, then the interface

```check
{
  "tag": "Permission mapping",
  "q": "CheckAvailability maps to dbo.GetProductAvailability, a stored procedure. Which permission action should the partner role receive?",
  "options": ["read", "execute", "update"],
  "answer": 1,
  "hints": ["read is the usual read action for a table or view.", null, "The requirement says the partner must not modify inventory."],
  "why": "Stored procedures use execute. Tables and views use create, read, update, and delete actions; stored procedures use execute."
}
```

The availability entity can use a stored-procedure source:

```json
{
  "CheckAvailability": {
    "source": {
      "object": "dbo.GetProductAvailability",
      "type": "stored-procedure"
    },
    "rest": {
      "methods": [ "GET" ]
    },
    "permissions": [
      {
        "role": "partner",
        "actions": [ "execute" ]
      }
    ]
  }
}
```

An **interface** is how a consumer reaches the configured entity. The source
does not change; the access style does.

| Need | DAB interface example |
|---|---|
| Partner app lists products | REST `GET /api/Product` |
| Partner app checks availability | REST `GET /api/CheckAvailability?ProductID=101&WarehouseID=5` |
| Web application requests exactly selected product fields | A GraphQL query against the enabled GraphQL endpoint |
| AI agent uses a permitted inventory capability | A configured MCP tool or entity |

For stored procedures, REST supports `GET` and `POST`. `GET` passes
parameters in the query string; `POST` sends them in a JSON body. An exam
question that says “call the availability procedure with query-string
parameters” points to `GET`.

## Checkpoint 4: a role is not authentication

```check
{
  "tag": "Security scenario",
  "q": "A partner calls the Product REST endpoint with a valid Microsoft Entra token and X-MS-API-ROLE: partner. What must also be true for DAB to use the partner role?",
  "options": [
    "The token contains partner in its roles claim",
    "The request body contains the word partner",
    "The SQL view is named partner"
  ],
  "answer": 0,
  "hints": [null, "The request body does not establish authorization.", "Database-object naming does not authenticate an API caller."],
  "why": "The header selects a custom role only when that role is present in the authenticated caller's token. Otherwise DAB rejects the request."
}
```

A **role** is a category of API consumer whose permitted actions you configure.
It is not an identity system by itself.

| Role | Product entity | CheckAvailability entity |
|---|---|---|
| `partner` | `read` | `execute` |
| `admin` | A separate, deliberately designed set of management actions | A separate, deliberately designed set of actions |
| `anonymous` | No permission in this design | No permission in this design |

For a JWT bearer provider such as Microsoft Entra ID, DAB validates the token
first. The `X-MS-API-ROLE` header may select `partner` only if the token's
`roles` claim includes it. Simply putting `partner` in the JSON
configuration does not make a caller a partner.

## Exam checklist: read the requirement, then eliminate

Use this checklist in a DP-800-style scenario:

1. **Which source object is least risky?** A public view is often better than
   a base table when the consumer needs only a shaped subset of data.
2. **Which entity should consumers see?** The entity name is the API-facing
   abstraction; it need not equal the source-object name.
3. **What action is needed?** `read` for the view, `execute` for the
   availability procedure—no update or delete without a requirement.
4. **Which interface fits the consumer?** REST for the partner's fixed
   requests; GraphQL for flexible selection; MCP for an AI client.
5. **How is the caller entitled to the role?** Configure authentication and
   role claims; a role string alone is not security.

## Key takeaways

- Database objects are the existing table, view, and procedure; DAB entities
  are the configured API-facing representations of selected objects.
- Expose only `ProductCatalog` and `GetProductAvailability` for this
  partner. The base tables stay private.
- Use `read` for the view and `execute` for the stored procedure.
- REST, GraphQL, and MCP are interfaces to configured entities; they do not
  change the underlying database object.
- A custom role must be established by the configured authentication provider
  and the caller's claims, not merely written into `dab-config.json`.
