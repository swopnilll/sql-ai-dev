---
title: "Give the database access to a model"
lede: A model is in Microsoft Foundry. The database is in Azure SQL. Before T-SQL can call the model, three things must be in place. The exam asks where each one is configured and which role is the correct one.
quiz:
  - q: "Which role lets the managed identity of a SQL server call a model in a Foundry resource?"
    options:
      - "Cognitive Services OpenAI User"
      - "SQL DB Contributor"
      - "Owner"
    answer: 0
    why: "It permits to call the deployed models. It is the least privilege for this task."
  - q: "On which resource do you turn on the managed identity?"
    options:
      - "The Azure SQL logical server"
      - "The database"
      - "The Foundry resource"
    answer: 0
    why: "Server › Security › Identity. The identity is for the server, not for one database."
  - q: "On which resource do you add the role assignment?"
    options:
      - "The SQL server"
      - "The Foundry resource, in Access control (IAM)"
      - "The resource group of the SQL server"
    answer: 1
    why: "A role is given on the resource that is called."
  - q: "Which managed identity is deleted automatically when its resource is deleted?"
    options:
      - "System-assigned"
      - "User-assigned"
    answer: 0
    why: "System-assigned belongs to one resource and has the same life."
  - q: "Five SQL servers must use one identity with the same permissions. Which type?"
    options:
      - "System-assigned"
      - "User-assigned"
    answer: 1
    why: "A user-assigned identity can be assigned to one or more resources."
  - q: "You found a model in the Foundry model catalog. What must you do before the database can call it?"
    options:
      - "Deploy it"
      - "Download it"
      - "Nothing"
    answer: 0
    why: "Only a deployment has an endpoint that you can call."
---

# Give the Database Access to a Model

## 1. The three steps

**Microsoft Foundry** is the Azure service where you find and deploy
AI models: from OpenAI, Microsoft, Meta, DeepSeek, Hugging Face and
others. (An older name that you can see in questions: Azure AI
Foundry, or Azure OpenAI.)

```check
{
  "tag": "Predict",
  "q": "The database must call the embedding model many times each day. One way: put the API key of the model in the database. A second way: the SQL server has its own identity in Microsoft Entra ID, and that identity has permission on the model. Why is the second way better?",
  "options": [
    "It is faster",
    "There is no key to store, to steal, or to change when it expires",
    "It is the only way that works"
  ],
  "answer": 1,
  "hints": ["The speed is the same.", null, "A key also works. It is only less safe."],
  "why": "That identity is a managed identity. Azure keeps its credentials, so the solution has no secret."
}
```

![Step 1, in Microsoft Foundry: deploy the model. Step 2, on the SQL server and not the database: Security, Identity, turn on the system-assigned managed identity. Step 3, on the Foundry resource: Access control (IAM), add the role Cognitive Services OpenAI User for the identity of the SQL server.](model-3-access-chain.svg)

From AWS: a managed identity is like an **IAM role attached to a
resource**. The role assignment is like the **policy** that lets
that role call a service.

```check
{
  "tag": "Exam style",
  "q": "You must let an Azure SQL database call a deployed embedding model with no stored key. Where do you turn on the system-assigned managed identity?",
  "options": [
    "On the database: Settings › Identity",
    "On the logical server: Security › Identity",
    "On the Foundry resource: Access control (IAM)"
  ],
  "answer": 1,
  "hints": ["The identity is not for one database.", null, "That is where the role goes, in step 3."],
  "why": "The managed identity belongs to the Azure SQL logical server. All its databases use it."
}
```

```check
{
  "tag": "Exam style",
  "q": "The managed identity of the SQL server is on. The model is deployed. A call from the database fails with an authorization error. What is missing?",
  "options": [
    "A role assignment on the Foundry resource: Cognitive Services OpenAI User for the identity of the server",
    "A role assignment on the SQL server for the Foundry resource",
    "A firewall rule on the database"
  ],
  "answer": 0,
  "hints": [null, "The server is the caller. The role goes on the target.", "The database makes the call out. Its firewall is for connections that come in."],
  "why": "An identity alone has no permissions. It needs a role on the resource that it calls."
}
```

```check
{
  "tag": "Exam style",
  "q": "Which role gives the identity of the SQL server the permission to call the model, and no more than that?",
  "options": [
    "Owner",
    "Cognitive Services OpenAI Contributor",
    "Cognitive Services OpenAI User",
    "Reader"
  ],
  "answer": 2,
  "hints": ["That gives full control. It is not least privilege.", "A contributor can also create and delete deployments. That is too much.", null, "A reader can see the resource but cannot call a model."],
  "why": "User = use the models. Contributor = also manage deployments. The exam wants least privilege: User."
}
```

## 2. System-assigned or user-assigned

![System-assigned: made by a switch on one resource, used by that one resource, deleted with it. User-assigned: made by you as a separate resource, used by one or more resources, stays until you delete it.](model-4-managed-identity-types.svg)

```check
{
  "tag": "Exam style",
  "q": "A company has 12 Azure SQL servers. All of them must call the same Foundry resource. The administrator wants to add the role assignment one time only. Which identity?",
  "options": [
    "A system-assigned managed identity on each server",
    "One user-assigned managed identity, assigned to the 12 servers",
    "One SQL login"
  ],
  "answer": 1,
  "hints": ["That is 12 identities, so 12 role assignments.", null, "A SQL login is not an identity in Microsoft Entra ID."],
  "why": "One user-assigned identity for many resources: one role assignment."
}
```

```check
{
  "tag": "Exam style",
  "q": "A SQL server with a system-assigned managed identity is deleted. What happens to the identity?",
  "options": [
    "It stays, and you can assign it to a new server",
    "It is deleted with the server",
    "It changes in to a user-assigned identity"
  ],
  "answer": 1,
  "hints": ["That is the behaviour of a user-assigned identity.", null, "The type does not change."],
  "why": "A system-assigned identity has the same life as its resource. A new server gets a new identity, and it needs a new role assignment."
}
```

> [!WARNING]
> **Exam traps**
>
> - A model must be **deployed** before it can be called.
> - The managed identity is on the **server** (Security › Identity),
>   **not** on the database.
> - The role is given on the **Foundry resource** (Access control
>   (IAM)), **not** on the SQL server.
> - The role: **Cognitive Services OpenAI User**. Not Contributor,
>   not Owner.
> - **System-assigned**: one resource, deleted with it.
> - **User-assigned**: a separate resource, for one or more
>   resources, stays.
> - "No key", "no password", "no secret to rotate" → **managed
>   identity**.

Next: [Create an external model in T-SQL](/learn/models-and-embeddings/create-an-external-model).

## Key takeaways

- Three steps: **deploy** the model, **identity** on the server,
  **role** on the Foundry resource.
- Identity on the caller, role on the target.
- **Cognitive Services OpenAI User** is the least privilege that
  lets the database call a model.
- One server: system-assigned. Many servers with the same
  permissions: user-assigned.
