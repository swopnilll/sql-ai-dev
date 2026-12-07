---
title: "The exam map: what DP-800 measures"
lede: Three skill groups, twelve skill areas, one pass mark. Know the map before you start, so each lesson has a place.
quiz:
  - q: Which skill group has the lowest weight in the exam?
    options:
      - Design and develop database solutions
      - Secure, optimize, and deploy database solutions
      - Implement AI capabilities in database solutions
    answer: 2
    why: The AI group is 25–30%. Each of the other two is 35–40%. Most of the exam is database development, not AI.
  - q: What score do you need to pass?
    options:
      - 500
      - 700
      - 900
    answer: 1
    why: 700 or greater, on a scale of 1 to 1,000. It is a scaled score, not 70% of the questions.
  - q: Data API builder (DAB) is in which skill group?
    options:
      - Design and develop database solutions
      - Secure, optimize, and deploy database solutions
      - Implement AI capabilities in database solutions
    answer: 1
    why: DAB is in the skill area "Integrate SQL solutions with Azure services", which is part of the second group.
  - q: Change data capture (CDC) is in the outline two times. Why?
    options:
      - It is a mistake in the outline
      - One time to handle data changes in general, and one time as a method to keep embeddings up to date
      - One time for Azure SQL and one time for Fabric
    answer: 1
    why: The same tools (triggers, Change Tracking, CDC, CES, Azure Functions, Logic Apps) react to a change. An embedding that must be made again is one more reason to react.
  - q: Which platforms does the exam cover?
    options:
      - Azure SQL Database only
      - SQL Server, Azure SQL, and SQL database in Microsoft Fabric
      - Azure SQL and Azure Cosmos DB
    answer: 1
    why: The exam is about the Microsoft SQL platforms. The T-SQL is nearly the same on all three, but some features are not on every platform.
---

# The Exam Map: What DP-800 Measures

Exam **DP-800** is named *Developing AI-Enabled Database Solutions*. If you
pass it, you get the certification **Microsoft Certified: SQL AI Developer
Associate**.

The name says "AI". The content is mostly database development. That is the
first thing to know, and the picture shows it.

![The three skill groups of exam DP-800 with their weights, and the skill areas in each group.](exam-1-three-groups.svg)

## The facts

| | |
|---|---|
| Exam | DP-800: Developing AI-Enabled Database Solutions |
| Certification | Microsoft Certified: SQL AI Developer Associate |
| Pass mark | 700 or greater, on a scale of 1 to 1,000 |
| Platforms | SQL Server, Azure SQL, SQL database in Microsoft Fabric |
| Outline used in these notes | Skills measured as of March 12, 2026 |

> [!NOTE]
> Microsoft changes the outline from time to time. Before you book the exam,
> read the current
> [study guide](https://learn.microsoft.com/credentials/certifications/resources/study-guides/dp-800)
> and compare it with this page.

The exam has mostly generally available features. It can have Preview features
if they are in common use.

## Group 1: design and develop database solutions (35–40%)

This group is about what you make in the database and how you write T-SQL.

| Skill area | What is in it |
|---|---|
| **Database objects** | Tables, data types, indexes and columnstore indexes. Specialized tables: in-memory, temporal, external, ledger, graph. JSON columns and indexes. Constraints. Sequences. Partitioning. |
| **Programmability objects** | Views, scalar functions, table-valued functions, stored procedures, triggers. |
| **Advanced T-SQL** | CTEs, window functions, JSON functions, regular expressions, fuzzy string matching, graph queries with `MATCH`, correlated queries, error handling. |
| **AI-assisted tools** | GitHub Copilot and Copilot in Fabric: enable them, instruction files, model and MCP options, MCP server endpoints, and the security impact. |

Some of the functions are new. Learn their names, because the outline gives
them by name:

- **JSON:** `JSON_OBJECT`, `JSON_ARRAY`, `JSON_ARRAYAGG`, `JSON_CONTAINS`,
  `OPENJSON`, `JSON_VALUE`
- **Regular expressions:** `REGEXP_LIKE`, `REGEXP_REPLACE`, `REGEXP_SUBSTR`,
  `REGEXP_INSTR`, `REGEXP_COUNT`, `REGEXP_MATCHES`, `REGEXP_SPLIT_TO_TABLE`
- **Fuzzy string matching:** `EDIT_DISTANCE`, `EDIT_DISTANCE_SIMILARITY`,
  `JARO_WINKLER_DISTANCE`

## Group 2: secure, optimize, and deploy database solutions (35–40%)

This group is about a database that runs in production: it is safe, it is
fast, and you change it in a controlled way.

| Skill area | What is in it |
|---|---|
| **Security and compliance** | Always Encrypted and column-level encryption. Dynamic Data Masking. Row-Level Security. Object-level permissions. Passwordless access. Auditing. Secure model endpoints (Managed Identity). Secure GraphQL, REST and MCP endpoints. |
| **Performance** | Database configurations. Isolation levels and concurrency controls. Execution plans, DMVs, Query Store, Query Performance Insight. Blocking and deadlocks. |
| **CI/CD with SQL Database Projects** | SDK-style projects: create, build, validate. Source control, branches, pull requests, conflicts. Unit tests and integration tests. Reference data. Secrets. Schema drift. Deployment. Pipeline controls: branching policies, approvals, code owners. |
| **Azure integration** | Data API builder (DAB): configuration files, entities, REST and GraphQL endpoints, caching, pagination, filtering, relationships, deployment. Azure Monitor. Change handling: CES, CDC, Change Tracking, Azure Functions with SQL trigger binding, Logic Apps. |

## Group 3: implement AI capabilities in database solutions (25–30%)

This group is the new material. It has three skill areas, and they follow each
other like three steps.

| Skill area | What is in it |
|---|---|
| **Models and embeddings** | Evaluate and create external models. Which columns to embed. Chunks. Generate embeddings. How to keep embeddings up to date. |
| **Intelligent search** | Full-text, vector and hybrid search, and how to choose. The vector data type, vector indexes and their size. `VECTOR_DISTANCE`, `VECTOR_SEARCH`, `VECTOR_NORMALIZE`, `VECTORPROPERTY`. ANN and ENN. Reciprocal rank fusion (RRF). |
| **RAG** | Use cases. Convert rows to JSON. Build a prompt and send it with `sp_invoke_external_rest_endpoint`. Extract the response. |

The [next lesson](02-how-a-database-talks-to-a-model.md) shows these three
steps as one flow, before the details.

## How to use the weights

Two groups of 35–40% and one of 25–30% tell you where the marks are.

- **Do not study only the AI part.** It is the smallest group. Security,
  performance and CI/CD together are worth more.
- **Do not skip the AI part.** It is new, so you cannot answer it from
  experience. A quarter of the exam is still a quarter.
- **Count skill areas, not pages.** Group 2 has four areas that are wide. DAB
  and SQL Database Projects are tools that many SQL developers have not used.
  Give them hands-on time.

## Key takeaways

- DP-800 has **three skill groups**: design and develop (35–40%), secure,
  optimize and deploy (35–40%), and AI capabilities (25–30%).
- The pass mark is **700**.
- The exam covers **SQL Server, Azure SQL and SQL database in Fabric**.
- About three quarters of the exam is database development, security,
  performance and deployment. The AI group is about one quarter.
- The AI group is three steps: **make embeddings, search them, give the
  results to a language model**.
- The outline names functions. Learn the names of the JSON, regular
  expression, fuzzy matching and vector functions.
