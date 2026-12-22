---
title: "Data API Builder: exam decisions for REST, GraphQL, and MCP"
lede: "Learn DAB by making the same design choices that DP-800 calls out: entities, endpoint type, query features, deployment, and security. Answer each checkpoint before the explanation unlocks."
mins: 10
quiz:
  - q: "Which Data API Builder task is explicitly in the current DP-800 skills outline?"
    options:
      - "Create a configuration file for DAB"
      - "Replace an Azure SQL database with a DAB server"
      - "Write arbitrary SQL in every REST request"
    answer: 0
    why: "DP-800 explicitly includes creating DAB configuration files. DAB is an integration layer in front of a database, not a replacement for it."
  - q: "A client requires a stable resource URL and ordinary CRUD operations. Which interface is the clearest first choice?"
    options:
      - "REST"
      - "GraphQL"
      - "MCP"
    answer: 0
    why: "REST is resource-oriented and uses familiar HTTP operations. GraphQL is better when the client needs flexible data shapes; MCP is for AI clients using tools."
  - q: "Which requirement is the strongest reason to choose GraphQL?"
    options:
      - "A page needs different fields and related rows in different screens"
      - "A client needs a database backup"
      - "An anonymous agent must change every table"
    answer: 0
    why: "GraphQL lets a client describe the fields and related data it needs. It does not remove the need for permissions or query limits."
  - q: "What is the safe first design for an MCP tool that lets a support copilot find an order status?"
    options:
      - "Expose every table with read and write access"
      - "Expose only the required entity and read action to an authenticated, least-privileged role"
      - "Disable database permissions because MCP has its own protocol"
    answer: 1
    why: "MCP is another client interface. It should use the smallest possible set of entities and actions, protected by authentication and authorization."
  - q: "Which statement about DP-800 question formats is accurate?"
    options:
      - "Microsoft publishes the exact formats for each exam before test day"
      - "Every DP-800 question is multiple choice"
      - "Microsoft does not publish exact formats in advance; the exam sandbox shows examples of question experiences that may appear"
    answer: 2
    why: "Microsoft does not identify the exact formats in advance. Its sandbox demonstrates examples such as multiple choice, build list, drag and drop, hot area, case studies, and labs."
---

# Data API Builder: Exam Decisions for REST, GraphQL, and MCP

This is an **active exam-prep lesson**, not a note to read straight through.
Make a choice at each checkpoint first. The explanation below it unlocks only
after the right answer.

## What DP-800 actually names

The current [official DP-800 study guide](https://learn.microsoft.com/credentials/certifications/resources/study-guides/dp-800)
lists these DAB skills under **Integrate SQL solutions with Azure services**:

| Microsoft names this skill | Be ready to decide this in a scenario |
|---|---|
| Create DAB configuration files | What belongs in the configuration, and what must stay out of source control? |
| Configure entities for REST and GraphQL | Which table, view, or stored procedure should be exposed, and with which query features? |
| Configure REST or GraphQL endpoints | Which interface fits the consumer and its data shape? |
| Expose database objects, stored procedures, views, and GraphQL relationships | How should the client reach the required data without arbitrary database access? |
| Configure and implement DAB deployment | What must be ready to run DAB safely outside development? |
| Secure GraphQL, REST, and MCP endpoints | Which identity, role, and allowed actions meet the least-privilege requirement? |

The study guide is the source for **what is in scope**. It does not reveal
live questions. Expect requirements and trade-offs, not a request to memorise
marketing wording or every configuration property.

## Checkpoint 1: recognise the layer

```check
{
  "tag": "Exam stem",
  "q": "A team has an Azure SQL Database and wants to make selected views and stored procedures available to a web application without writing a separate custom API for each object. What should you recommend?",
  "options": [
    "Data API Builder with explicit entity configuration",
    "Give the web application a database owner account",
    "Copy the database into the web application"
  ],
  "answer": 0,
  "hints": [null, "A database owner account gives far more permission than an application should have.", "The application needs an interface to the existing database, not a copy of it."],
  "why": "DAB is a configurable API layer in front of selected database objects. The word selected matters: it is not an instruction to expose the whole database."
}
```

**Data API Builder (DAB)** is a cross-platform, open-source engine that can
provide REST and GraphQL endpoints for configured database objects. It can
also present configured entities as **MCP tools** for an AI client.

```mermaid
flowchart LR
  App[Traditional app] --> Rest[REST resources]
  Web[Data-heavy web app] --> Gql[GraphQL endpoint]
  Agent[AI app or agent] --> Mcp[MCP tools]

  Rest --> Dab[Data API Builder\nentities, roles, and configuration]
  Gql --> Dab
  Mcp --> Dab
  Dab --> Db[(Azure SQL Database)]
```

## Checkpoint 2: choose the interface from the requirement

```check
{
  "tag": "Choose the endpoint",
  "q": "A mobile application needs predictable URLs for products and standard create, read, update, and delete operations. It does not need different nested data shapes on each screen. Which interface is the best first fit?",
  "options": ["REST", "GraphQL", "MCP"],
  "answer": 0,
  "hints": [null, "GraphQL can work, but its flexible query shape is not the requirement here.", "MCP is for an AI client that invokes tools, not a conventional mobile client."],
  "why": "REST is resource-oriented and uses standard HTTP operations. DAB can also support configured filtering, field selection, sorting, pagination, and caching for REST resources."
}
```

Use the requirement to pick the door:

| Requirement in the question | Best answer to consider first | Why |
|---|---|---|
| Stable resource routes and ordinary CRUD | **REST** | Resource URLs and standard HTTP methods are easy for conventional applications to consume. |
| Each screen needs a different set of fields and related data | **GraphQL** | A query can request the shape of data the screen needs, including configured relationships. |
| An AI client must discover and invoke database capabilities | **MCP** | DAB can expose configured entities and operations as tools. |

> [!NOTE]
> REST is not “less capable,” and GraphQL is not automatically “better.” The
> exam choice should follow the consumer's requirement. A query-heavy front
> end points to GraphQL; predictable resource operations point to REST.

## Checkpoint 3: think in configured entities, not open database access

```check
{
  "tag": "Build-list thinking",
  "q": "Select two actions for a DAB design that must expose a Product view and an availability stored procedure to a partner application.",
  "options": [
    "Map the required view and stored procedure as configured entities",
    "Expose every table and stored procedure for future flexibility",
    "Configure only the necessary endpoint operations and role permissions",
    "Put the production connection secret in the application repository"
  ],
  "answer": [0, 2],
  "hints": [null, "Future flexibility is not a security model.", null, "A secret belongs in an appropriate secret store or deployment environment, not in source control."],
  "why": "DP-800 expects you to configure entities and expose objects deliberately. Map only what the consumer needs, then allow only the actions and roles that requirement needs."
}
```

The configuration is the boundary between a database object and a client
interface. In a scenario, look for these decisions:

1. **Object**: table, view, or stored procedure.
2. **Entity**: the configured name and shape through which DAB exposes it.
3. **Interface**: REST, GraphQL, MCP, or the specific combination the client
   needs.
4. **Operations and query features**: read, create, update, delete; plus only
   the filtering, searching, pagination, caching, or relationship behaviour
   that is required.
5. **Role**: the identity or group allowed to perform each action.

For GraphQL, notice the word **relationship** in the official outline. A
customer screen that needs a customer and its orders is testing whether you
can expose a useful, controlled relationship—not whether you can give the
client direct table access.

## Checkpoint 4: secure the AI route

```check
{
  "tag": "Security scenario",
  "q": "A support copilot must answer “Where is my order?” It must never alter orders. Which MCP design best meets the requirement?",
  "options": [
    "An authenticated role with a read-only order-status entity or tool",
    "Anonymous access to all order entities so the copilot has enough context",
    "Write access to the order table, because the copilot might need to correct data"
  ],
  "answer": 0,
  "hints": [null, "Anonymous, broad access does not meet a least-privilege requirement.", "The requirement explicitly says the copilot must never alter orders."],
  "why": "MCP does not bypass security. Limit the identity, entities, actions, and data exposed to the agent. Start read-only when the task is read-only."
}
```

The DP-800 outline calls out securing **GraphQL, REST, and MCP endpoints**.
Treat that as a design question, not an afterthought:

- authenticate the caller;
- authorize an appropriate role;
- expose the smallest useful set of entities and actions;
- keep connection strings and other secrets out of source control; and
- test using a least-privileged account, not an administrator account.

> [!WARNING]
> An MCP client can be an AI agent, but that does not make broad write access
> safe. A prompt can be wrong or malicious. In an exam scenario, “only reads
> order status” is a strong clue to choose a read-only, limited entity and
> role.

## What question style should you practise?

Microsoft does **not** publish the exact question formats for an individual
exam before test day. Its [exam experience guidance](https://learn.microsoft.com/credentials/support/exam-duration-exam-experience)
shows examples of formats that **may** appear, including multiple choice,
build list, drag and drop, hot area, case studies, and labs. Use the exam
sandbox to practise the interface; do not assume that every format will appear
on DP-800.

For DAB, practise these requirement-to-design patterns:

| Practice pattern | The decision to make |
|---|---|
| **Choose one** | REST, GraphQL, or MCP for the stated consumer |
| **Build list** | The entities, endpoint features, and security controls required for the scenario |
| **Case-study reasoning** | Read the client, data, identity, and deployment constraints; discard choices that expose too much data or use the wrong interface |
| **Deployment check** | Configuration, protected secrets, authentication, authorization, and the selected entities must be ready—not just a running local endpoint |

## 60-second recall

Without looking back, say these four lines aloud:

1. **DAB is a configured layer, not a replacement database.**
2. **REST for predictable resources; GraphQL for flexible data shapes; MCP for AI tools.**
3. **Expose entities and operations deliberately—tables, views, procedures, and relationships only when needed.**
4. **Secure REST, GraphQL, and MCP with authentication, authorization, secrets management, and least privilege.**

## Key takeaways

- DP-800 explicitly tests DAB configuration, entities, endpoints, query
  features, relationships, deployment, and endpoint security.
- Read every DAB question as a **requirements-to-configuration** problem.
- Choose the interface by the consumer's need, not by which technology sounds
  most advanced.
- Microsoft does not preannounce exact DP-800 question formats; use its
  sandbox and practice assessment to become comfortable with possible exam
  experiences.
