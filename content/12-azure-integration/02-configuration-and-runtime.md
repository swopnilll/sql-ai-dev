---
title: "DAB configuration versus runtime connection"
lede: "Do not confuse a DAB configuration file with a live database connection. Work through configuration, entity registration, runtime secrets, and the security clues that DP-800 can test."
mins: 9
quiz:
  - q: "What does @env('DATABASE_CONNECTION_STRING') in dab-config.json mean?"
    options:
      - "DAB stores the full connection string in the configuration file"
      - "DAB stores a runtime reference and resolves the value from an environment variable when it runs"
      - "DAB creates a new environment variable in Azure SQL Database"
    answer: 1
    why: "The configuration keeps the @env() expression. DAB resolves the environment variable at runtime, which keeps a secret out of the configuration file."
  - q: "What is the primary effect of dab add Company --source esg.Companies?"
    options:
      - "It creates an esg.Companies table in the database"
      - "It registers an existing database object as a DAB entity in the configuration"
      - "It grants every database user access to Companies"
    answer: 1
    why: "dab add creates an entity definition in the DAB configuration. It is an API-exposure decision, not a database migration."
  - q: "A production client must only read public company profiles. Which is the safest design?"
    options:
      - "Expose all company tables with anonymous:* permissions"
      - "Expose only the required view or table with read-only permissions for an authenticated, least-privileged role"
      - "Give the client the database owner account"
    answer: 1
    why: "Map only the needed entity and allow only the needed action. Production authentication and authorization should not be replaced with broad anonymous access."
  - q: "When must DAB have valid database connectivity?"
    options:
      - "When it starts and serves configured endpoints"
      - "Only when dab init writes the JSON file"
      - "Never, because DAB does not access database objects"
    answer: 0
    why: "The configuration commands define the server. At runtime, DAB needs the resolved connection information and database access to serve API or MCP requests."
---

# DAB Configuration versus Runtime Connection

This lesson corrects one common mistake: seeing a connection-string reference
in a DAB command and assuming DAB has already connected to the database.

It has not. First answer the checkpoints; each explanation unlocks after you
choose correctly.

## The exam decision hiding in this topic

The [official DP-800 study guide](https://learn.microsoft.com/credentials/certifications/resources/study-guides/dp-800)
explicitly includes creating DAB configuration files, configuring entities and
REST or GraphQL endpoints, exposing database objects, and implementing DAB
deployment. That makes this distinction testable:

| Stage | What you decide | What has not happened yet |
|---|---|---|
| **Configuration** | Which database type, entities, permissions, and interfaces DAB should use | A proof that the secret works or that endpoints can serve data |
| **Runtime** | Where the actual secret comes from and how DAB connects when it starts | A database migration or automatic exposure of every object |

## Checkpoint 1: configuration reference or live secret?

```check
{
  "tag": "Exam stem",
  "q": "A team runs dab init with --connection-string \"@env('DATABASE_CONNECTION_STRING')\". Which statement is correct?",
  "options": [
    "The full production connection string is now stored in dab-config.json",
    "The configuration contains a reference that DAB resolves from an environment variable when it runs",
    "DAB has already tested the connection to Azure SQL Database"
  ],
  "answer": 1,
  "hints": ["The value between @env(...) is the variable name, not the secret itself.", null, "Writing a configuration reference is different from starting DAB and serving a request."],
  "why": "DAB keeps the literal @env(...) expression in its configuration and resolves it at runtime. This lets the same configuration be used without committing a secret."
}
```

This is a current DAB CLI pattern:

```bash
dab init \
  --config dab-config.json \
  --database-type mssql \
  --connection-string "@env('DATABASE_CONNECTION_STRING')" \
  --host-mode Development \
  --rest.enabled true \
  --graphql.enabled true \
  --mcp.enabled true
```

The command creates a **configuration file**. The `@env(...)` expression is
not the secret; it names the place DAB will look for the secret when the DAB
process runs. Microsoft’s DAB documentation confirms that `@env()` is resolved
at runtime, not during `dab init`.

> [!TIP]
> A useful exam clue is “do not store credentials in source control.” An
> `@env()` reference or a supported secret provider points in the right
> direction. The actual environment value or secret-store value belongs to the
> deployment environment, not to `dab-config.json`.

## Checkpoint 2: what does adding an entity do?

```check
{
  "tag": "Entity exposure",
  "q": "An existing CarbonOps database has an esg.Companies table. The team runs dab add Company --source esg.Companies --source.type table. What are they doing?",
  "options": [
    "Creating a new SQL table named Company",
    "Registering the existing table as an entity that DAB can expose",
    "Copying all Companies rows into a GraphQL cache"
  ],
  "answer": 1,
  "hints": ["DAB is not a database migration tool.", null, "Caching is a separate, optional configuration choice."],
  "why": "dab add writes an entity definition to an existing DAB configuration. It tells DAB which existing database object it may expose; it does not create that object."
}
```

Think of an entity as an **API exposure whitelist**:

```mermaid
flowchart LR
  Db[(CarbonOps database\n100 database objects)]
  Db --> Selected[Chosen objects\nCompanies view\nAvailability procedure]
  Selected --> Config[dab-config.json\nentity definitions and permissions]
  Config --> Dab[Data API Builder]
  Dab --> Api[REST, GraphQL, and MCP consumers]
```

Your database can contain many objects, while DAB exposes only the ones you
configure. For an entity definition, be able to identify:

1. **Source**: the existing table, view, or stored procedure.
2. **Source type**: table, view, or stored procedure.
3. **Entity name**: the logical name the client uses through DAB.
4. **Interfaces and operations**: REST, GraphQL, and/or MCP; then only the
   read or write actions the client needs.
5. **Permissions**: the roles allowed to use those actions.

This is why `dab add` is configuration work. Do not treat the command as proof
that the object exists, that the secret is valid, or that a deployed endpoint
can be reached. Those are runtime checks.

## Checkpoint 3: spot the dangerous demo shortcut

```check
{
  "tag": "Exam trap",
  "q": "A quickstart contains --permissions \"anonymous:*\". What does the asterisk most strongly signal?",
  "options": [
    "Anonymous callers are allowed all supported actions for that entity",
    "Only anonymous read requests are allowed",
    "The entity is hidden from REST and GraphQL"
  ],
  "answer": 0,
  "hints": [null, "Read-only permission is expressed as read, not *.", "Permissions control access; this syntax does not hide the entity."],
  "why": "anonymous:* is convenient for a controlled demo, but it is broad access. A production design should use appropriate authentication and give each role only the actions it needs."
}
```

The table below turns a common prompt into an exam decision:

| Requirement | Good configuration direction | Red flag |
|---|---|---|
| Public demo, read-only catalogue | A deliberately limited read-only entity; understand the risk of unauthenticated access | `anonymous:*` just because it is shorter |
| Partner can retrieve company profiles only | An authenticated partner role with `read` on the smallest useful view or table | Database owner credentials or broad write actions |
| Support agent checks an order status | An authenticated, read-only MCP entity or tool | Exposing all order tables and mutations “for context” |
| App creates a support case | Only the required create action for its application role | Allowing update and delete without a requirement |

> [!WARNING]
> In current DAB configuration, an unauthenticated provider treats requests as
> `anonymous`. Never read a quickstart's `anonymous:*` as a production
> recommendation. DP-800 names security for REST, GraphQL, and MCP endpoints,
> so least privilege is part of the answer.

## Checkpoint 4: put the stages in order

```check
{
  "tag": "Build the flow",
  "q": "Which order best describes a safe DAB setup for existing Azure SQL objects?",
  "options": [
    "Start DAB, create new database tables, then decide which entities exist",
    "Configure DAB and selected entities, provide the runtime secret, then start and test the endpoints",
    "Publish every database object, then remove unwanted endpoints later"
  ],
  "answer": 1,
  "hints": ["DAB does not create the existing application tables in this workflow.", null, "Exposure should be deliberate from the start, not corrected after broad publication."],
  "why": "First define the DAB configuration and selected entities. Then provide the actual runtime secret through the deployment environment and start DAB to verify API or MCP access."
}
```

Use this sequence when reading a deployment scenario:

1. **Database already exists**: tables, views, and procedures are database
   objects, not DAB objects.
2. **Configure DAB**: `dab init` creates `dab-config.json` with runtime and
   data-source settings.
3. **Register entities**: `dab add` adds the selected existing objects to the
   configuration.
4. **Provide runtime values**: the deployment environment supplies
   `DATABASE_CONNECTION_STRING` or another configured secret source.
5. **Start and verify**: DAB resolves the secret, connects to the database,
   and serves the enabled REST, GraphQL, and/or MCP interfaces.

## 60-second exam recall

Say these aloud without looking back:

1. **`@env()` is a runtime secret reference, not the secret or a tested
   connection.**
2. **`dab add` registers an existing object as an entity; it does not create a
   SQL table.**
3. **An entity is an allow-list decision: source, name, interface, actions,
   and permissions.**
4. **`anonymous:*` is a broad demo shortcut, not a default production answer.**
5. **Connectivity is proven when DAB starts with a valid runtime secret and
   successfully serves the configured endpoint.**

## Key takeaways

- DAB configuration and runtime connectivity are separate stages.
- Use `@env()` or a supported secret source so credentials are not committed to
  the configuration file.
- `dab add` exposes configured **existing** tables, views, or procedures; it
  does not migrate or create database objects.
- Read every permissions string as a security decision. For production,
  prefer authenticated, least-privileged roles over broad anonymous actions.
