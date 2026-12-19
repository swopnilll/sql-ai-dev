---
title: "Give a person access to the database"
lede: A colleague must use your database. There are two places where you can add them, and they are not the same. A role on the Azure resource manages the server. A user in the database opens the data.
quiz:
  - q: "You give a colleague the Reader role on the SQL server in Access control (IAM). Can they now run SELECT in the database?"
    options:
      - "Yes"
      - "No. They also need a user in the database"
    answer: 1
    why: A role on the Azure resource is for the management of the resource. To connect and query, there must be a user in the database.
  - q: "Which statement makes a database user for a Microsoft Entra identity?"
    options:
      - "CREATE USER [maria@contoso.com] FROM EXTERNAL PROVIDER;"
      - "CREATE LOGIN [maria@contoso.com] WITH PASSWORD = '…';"
      - "CREATE USER [maria@contoso.com] FOR ENTRA;"
    answer: 0
    why: FROM EXTERNAL PROVIDER says that the identity comes from Microsoft Entra ID.
  - q: "Who can run CREATE USER … FROM EXTERNAL PROVIDER?"
    options:
      - A person who is connected with SQL authentication
      - A person who is connected with a Microsoft Entra identity, for example the Microsoft Entra admin
      - Any person with the Reader role
    answer: 1
    why: The server must look up the identity in Microsoft Entra ID. A connection with SQL authentication cannot do that.
  - q: "What does the Reader role on an Azure resource permit?"
    options:
      - To see the resource, but not to change it
      - To read all the tables
      - To delete the resource
    answer: 0
    why: Reader can view all the resources and can change nothing.
  - q: "In Access control (IAM), to which can you assign a role?"
    options:
      - Only a user
      - A user, a group, a service principal or a managed identity
      - Only a group
    answer: 1
    why: All four are identities in Microsoft Entra ID.
  - q: "You run CREATE USER Maria FOR LOGIN MariaLogin WITH DEFAULT_SCHEMA = SalesLT. Maria runs SELECT * FROM Customer. Which table does the engine look for first?"
    options:
      - dbo.Customer
      - SalesLT.Customer
      - master.Customer
    answer: 1
    why: The default schema is the schema that the engine uses when a name has no schema.
  - q: "A new user was created a minute ago. Nothing more was done. Can they read SalesLT.Customer?"
    options:
      - "Yes"
      - "No. The user can connect, but has no permission on the table yet"
    answer: 1
    why: CREATE USER is authentication. Permissions on objects are a separate step.
---

# Give a Person Access to the Database

You are the owner of the server and the database. A colleague, Maria,
must query `dp-800`.

```check
{
  "tag": "Predict",
  "q": "In the Azure portal you open the server, then Access control (IAM), and you give Maria the role Reader. Maria opens the query editor. Can she run a SELECT?",
  "options": ["Yes. Reader means that she can read", "No. Something is missing in the database"],
  "answer": 1,
  "hints": ["That is the trap of this lesson. Reader of what? You gave the role on the Azure resource, not in the database.", null],
  "why": "The role is about the Azure resource. To query, Maria needs a user in the database. These are two different levels."
}
```

## Two levels

![Two levels. On the Azure resource, Access control (IAM) gives a role such as Owner, Contributor or Reader. It manages the resource and does not let a person read a row. Inside the database, a database user lets a person connect and query.](sec-11-two-levels.svg)

| | The Azure resource | Inside the database |
|---|---|---|
| Other name | **Control plane** | **Data plane** |
| Where | Azure portal, **Access control (IAM)** | A T-SQL statement |
| You give | A **role**: Owner, Contributor, Reader | A **user** |
| It is for | See, configure, delete the server | Connect and query |

## Level 1: a role on the resource

**Access control (IAM) > Add > Add role assignment.**

| Step | What you select |
|---|---|
| **Role** | For example **Reader**: can view the resource, can change nothing. |
| **Members** | A user, a group, a service principal or a managed identity. |
| **Review + assign** | Done. |

```check
{
  "q": "Maria has only the role Reader on the server. Which of these can she do?",
  "options": [
    "See the server and its settings in the Azure portal",
    "Delete the database",
    "Read the rows of SalesLT.Customer",
    "Change the firewall rules"
  ],
  "answer": 0,
  "hints": [null, "Reader can change nothing.", "A row is inside the database. The role is on the Azure resource.", "That is a change. Reader can change nothing."],
  "why": "Reader can view the resource. No change, and no data."
}
```

## Level 2: a user in the database

![Two statements that make a user. For a Microsoft Entra identity: CREATE USER with the name in square brackets, FROM EXTERNAL PROVIDER. For SQL authentication: CREATE LOGIN in master, then CREATE USER FOR LOGIN with a default schema.](sec-17-two-ways-to-make-a-user.svg)

```check
{
  "tag": "Exam style",
  "q": "You are connected as the server admin, with a name and a password (SQL authentication). You run: CREATE USER [maria@contoso.com] FROM EXTERNAL PROVIDER; What is the result?",
  "options": [
    "The user is made",
    "An error. Only a connection with a Microsoft Entra identity can make a Microsoft Entra user",
    "The user is made, with an empty password"
  ],
  "answer": 1,
  "hints": ["The server must ask Microsoft Entra ID who Maria is. Can a connection with a name and a password do that?", null, "A Microsoft Entra user has no password in the database."],
  "why": "Connect with a Microsoft Entra identity, for example the Microsoft Entra admin of the server, and run it again."
}
```

```check
{
  "q": "A web application has a managed identity with the name my-web-app. Which statement lets it connect to dp-800?",
  "options": [
    "CREATE LOGIN [my-web-app] WITH PASSWORD = '…';",
    "CREATE USER [my-web-app] FROM EXTERNAL PROVIDER;",
    "CREATE USER [my-web-app] WITH PASSWORD = '…';"
  ],
  "answer": 1,
  "hints": ["A managed identity has no password that you know.", null, "A managed identity has no password that you know."],
  "why": "A managed identity is an identity in Microsoft Entra ID. So it is the same statement as for a person or a group."
}
```

```check
{
  "q": "The default schema of Maria is SalesLT. She runs: SELECT * FROM dbo.ErrorLog; Which table does the engine use?",
  "options": ["SalesLT.ErrorLog", "dbo.ErrorLog", "An error. She can use only SalesLT"],
  "answer": 1,
  "hints": ["The default schema is used only when the name has no schema. This name has one.", null, "A default schema is not a limit. It is only the schema for a name with no schema."],
  "why": "The default schema is for a name with no schema, such as FROM Customer. Here the schema is written."
}
```

## She is in. Can she read?

```check
{
  "tag": "Predict",
  "q": "CREATE USER ran one minute ago. Nothing more was done. Maria runs SELECT * FROM SalesLT.Customer. What happens?",
  "options": [
    "She gets the rows",
    "She is connected, and the SELECT is refused: permission denied",
    "She cannot connect"
  ],
  "answer": 1,
  "hints": ["Who gave her a permission on that table? Nobody.", null, "The user exists. So she can connect."],
  "why": "CREATE USER lets her come in. A permission on a table is a different step: authorization."
}
```

![Three gates between a person and a row. Gate 1: a role in IAM, to manage the server. Gate 2: a user, to connect. Gate 3: a permission, to read the rows. Three examples show what Maria can do with each.](sec-16-three-gates.svg)

Gate 3, the permissions on tables and other objects, is in a later
lesson.

```check
{
  "tag": "Exam style",
  "q": "Maria has a Microsoft Entra account. She must read SalesLT.Customer. She does not manage the server. Which two things are necessary?",
  "options": [
    "The role Reader in Access control (IAM)",
    "CREATE USER [maria@contoso.com] FROM EXTERNAL PROVIDER;",
    "GRANT SELECT ON SalesLT.Customer TO [maria@contoso.com];",
    "The role Owner in Access control (IAM)"
  ],
  "answer": [1, 2],
  "why": "Gate 2 and gate 3. A role in IAM is for the management of the Azure resource. It is not on the way to the data."
}
```

> [!WARNING]
> **Exam traps**
>
> - **Reader** in IAM does not mean "can read data".
> - `FROM EXTERNAL PROVIDER` = Microsoft Entra. No password in the
>   statement. Run it from a **Microsoft Entra connection**.
> - The same statement is for a **person**, a **group** and a
>   **managed identity**.
> - A new user can **connect** and has **no permission** on a table.
> - The **default schema** is used only for a name with no schema.

## Key takeaways

- **IAM** gives a **role** on the Azure resource: control plane.
- To query, a person needs a **user in the database**: data plane.
- Microsoft Entra: `CREATE USER [name] FROM EXTERNAL PROVIDER;`
- SQL authentication: `CREATE LOGIN` in `master`, then
  `CREATE USER … FOR LOGIN … WITH DEFAULT_SCHEMA = …`.
- Role, user, permission: **three different gates**.
