---
title: "What is a SQL database project?"
lede: Until now you made each table by hand, with a script in a query tool. Nothing records what you did. A SQL database project keeps the database as files, so you can put it in source control, build it, test it and deploy it. This lesson shows the project, the two styles, and the build.
quiz:
  - q: "What does the build of a SQL database project make?"
    options:
      - "A .bacpac file"
      - "A .dacpac file"
      - "A .bak file"
    answer: 1
    why: "The build artifact is a .dacpac: the schema in one package. A .bacpac also has the data. A .bak is a backup."
  - q: "Does the build connect to a database?"
    options:
      - "Yes, to the target database"
      - "No. It validates the files and makes the .dacpac"
    answer: 1
    why: "Build needs no database. Publish is the step that connects."
  - q: "Which style is recommended for a new project?"
    options:
      - "Original style (SSDT)"
      - "SDK style (Microsoft.Build.Sql)"
    answer: 1
    why: "SDK style: cross-platform, .NET 8 or later, NuGet references, default globbing."
  - q: "In an SDK-style project, you add the file Orders.sql to the folder. What must you change in the .sqlproj file?"
    options:
      - "Add a Build Include line for the file"
      - "Nothing. All .sql files of the folder are included automatically"
      - "Add a NuGet reference"
    answer: 1
    why: "The default globbing pattern includes all .sql files. The original style needs one line for each file."
  - q: "Which command shows if the .NET SDK is installed?"
    options:
      - "dotnet --list-sdks"
      - "dotnet build"
      - "sqlcmd -?"
    answer: 0
    why: "SDK-style projects need the .NET SDK, version 8 or later."
  - q: "A code analysis rule must stop the build when the code breaks it. Which setting?"
    options:
      - "Disabled"
      - "Warning"
      - "Error"
    answer: 2
    why: "Error stops the build. Warning only writes a message. Disabled does nothing."
---

# What Is a SQL Database Project?

## 1. The problem

You made the tables of `dp-800` with `CREATE TABLE` in a query tool.
Three months later:

- Which script made the table? Who changed the column, and when?
- How do you make the same database for testing?
- How does a pipeline deploy a change with no person at the keyboard?

> **SQL database project**: the objects of a database (tables, views,
> stored procedures, functions) as **files on your computer**. One
> `.sql` file for each object.

```check
{
  "tag": "Predict",
  "q": "The project has a file Customer.sql with CREATE TABLE dbo.Customer (Id, Name). The table is in the database. Now you need a new column Email. What do you write in the project?",
  "options": [
    "A new file with ALTER TABLE dbo.Customer ADD Email ...",
    "You change Customer.sql: you add the column Email to the CREATE TABLE statement",
    "You drop the table and make it again by hand"
  ],
  "answer": 1,
  "hints": ["That is a migration script. A database project does not work like that.", null, "Then you lose the rows."],
  "why": "The project has the state that you WANT. The tool compares it with the database and makes the ALTER TABLE for you."
}
```

![A project is a folder with a .sqlproj file and one .sql file for each object. Build, with dotnet build, validates the code and makes one .dacpac file in bin/Debug, with no connection to a database. Publish compares the .dacpac with the target database, makes the script of the differences and runs it.](cicd-1-project-to-dacpac.svg)

> **.dacpac** (data-tier application package): the build artifact. One
> file with the **schema** of the database. It has no rows.

```check
{
  "tag": "Exam style",
  "q": "You must move the schema AND the rows of a database to a different server, in one file. Is a .dacpac the correct file?",
  "options": [
    "Yes. A .dacpac has all the database",
    "No. A .dacpac has the schema only. A .bacpac has the schema and the data",
    "No. Only a .sqlproj file can do that"
  ],
  "answer": 1,
  "hints": ["Look at the definition above: does it have rows?", null, "A .sqlproj is the project file. It has no objects and no rows."],
  "why": "D for the definition (schema): .dacpac. B for the backup of the data too: .bacpac. A project builds a .dacpac."
}
```

A project can also have a **pre-deployment script** and a
**post-deployment script**: T-SQL that runs before and after the
changes of a publish. For example, a post-deployment script that
fills a lookup table.

## 2. Two styles

![Original style, SSDT: Windows only, the project file lists each .sql file, database references are .dacpac files. SDK style, Microsoft.Build.Sql, recommended: cross-platform with .NET 8 or later, all .sql files included by the default globbing pattern, database references as NuGet packages, used by VS Code. An original project can be converted.](cicd-2-two-styles.svg)

An SDK-style project file is short:

```xml
<Project DefaultTargets="Build">
  <Sdk Name="Microsoft.Build.Sql" Version="1.0.0" />
  <PropertyGroup>
    <Name>dp-800</Name>
    <DSP>Microsoft.Data.Tools.Schema.Sql.SqlAzureV12DatabaseSchemaProvider</DSP>
  </PropertyGroup>
</Project>
```

- `Sdk Name="Microsoft.Build.Sql"`: this line makes it SDK style.
- `DSP`: the **target platform**. Here, Azure SQL Database.
- No list of files: the **default globbing pattern** includes all
  `.sql` files of the folder.

```check
{
  "tag": "Exam style",
  "q": "A team has developers on Windows and on macOS. The pipeline runs on Linux. Database references must come from a package feed. Which project style?",
  "options": [
    "Original style, because it has more features",
    "SDK style, with Microsoft.Build.Sql",
    "No project. Use scripts"
  ],
  "answer": 1,
  "hints": ["The original style is for Windows.", null, "Then there is no build and no .dacpac."],
  "why": "Cross-platform and NuGet package references are the two features that only the SDK style has."
}
```

```check
{
  "tag": "Exam style",
  "q": "You open a .sqlproj file and see the line <Sdk Name=\"Microsoft.Build.Sql\" ... /> and no <Build Include=...> lines. The folder has 40 .sql files. How many of them are part of the build?",
  "options": [
    "None. No file is listed",
    "All 40. The default globbing pattern includes them",
    "Only the files that are open"
  ],
  "answer": 1,
  "hints": ["That would be true for the original style.", null, "The editor does not decide what is in the build."],
  "why": "Globbing = match files with wildcards. SDK style includes **/*.sql automatically."
}
```

## 3. Make and build a project

What you need for VS Code:

| Need | How to examine |
|---|---|
| The extension **SQL Database Projects** | The icon Database Projects in the side bar |
| The **.NET SDK**, version 8 or later | `dotnet --list-sdks` |

When you make the project, you select the **target platform**: Azure
SQL Database, a version of SQL Server, SQL database in Fabric, and
others. The build validates your code for that platform.

```sql
-- dbo/Tables/TableTest.sql
CREATE TABLE [dbo].[TableTest]
(
    [Id]          INT            NOT NULL PRIMARY KEY,
    [Description] NVARCHAR (100) NOT NULL
);
```

```bash
dotnet build          # makes bin/Debug/dp-800.dacpac
```

```check
{
  "tag": "Predict",
  "q": "You add the file above and you build. The build is successful. Is the table TableTest in the Azure SQL database now?",
  "options": [
    "Yes. The build makes the table",
    "No. The build only makes the .dacpac on your computer. The database changes at publish",
    "Yes, but it is empty"
  ],
  "answer": 1,
  "hints": ["Look at the first picture: which arrow goes to the database?", null, "The build does not connect to a database."],
  "why": "Build = validate and package. Publish = change the database. The two steps are separate, and that is why a pipeline can build with no access to the database."
}
```

```check
{
  "tag": "Exam style",
  "q": "A view in the project has SELECT CustomerName FROM dbo.Customer. Someone removes the column CustomerName from Customer.sql. When do you get the error?",
  "options": [
    "At the build: the build validates the references between objects",
    "At publish only",
    "When a user queries the view"
  ],
  "answer": 0,
  "hints": [null, "The error comes before that.", "That is what happens with no project. The project finds it before."],
  "why": "The build compiles all the objects together. A reference to an object or a column that is not there is a build error. You find it before the database changes."
}
```

## 4. Code analysis

The build can also examine the quality of the T-SQL, with rules in
three groups: **design**, **naming**, **performance**. For example a
rule against `SELECT *`.

For each rule you select what happens when the code breaks it:

| Setting | Result |
|---|---|
| **Disabled** | Nothing |
| **Warning** | A message. The build continues |
| **Error** | The **build fails** |

You run it with **Build with Code Analysis**, or on each build with
**Enable Code Analysis on Build**.

```check
{
  "tag": "Exam style",
  "q": "The pipeline must refuse a change that uses SELECT * in a view. What do you configure?",
  "options": [
    "Code analysis on build, with that rule set to Error",
    "Code analysis on build, with that rule set to Warning",
    "A post-deployment script that looks for SELECT *"
  ],
  "answer": 0,
  "hints": [null, "A warning does not stop the build. The pipeline continues.", "Then the change is in the database before you find it."],
  "why": "Only an error fails the build. A failed build stops the pipeline before a deployment."
}
```

> [!WARNING]
> **Exam traps**
>
> - A project has the state that you **want**: `CREATE`, not `ALTER`.
> - Build artifact: **`.dacpac`** = schema only. **`.bacpac`** = schema
>   and data.
> - **Build** connects to no database. **Publish** changes the
>   database.
> - The build finds **broken references** between objects.
> - **SDK style** (`Microsoft.Build.Sql`): cross-platform, **.NET 8 or
>   later**, **NuGet** database references, **default globbing**.
>   Recommended. Original projects can be converted.
> - `dotnet --list-sdks` shows the SDKs. `dotnet build` builds.
> - Output: `bin/Debug/<project>.dacpac`.
> - Code analysis: design, naming, performance. Only **Error** fails
>   the build.
> - Pre-deployment and post-deployment scripts run before and after
>   the changes of a publish.

Next: [Publish a project](/learn/ci-cd-with-sql-database-projects/publish-a-project),
from the .dacpac to the database.

## Key takeaways

- A **SQL database project** is the database as files: source
  control, build, test, deploy.
- **Build** validates and makes a **`.dacpac`**. **Publish** applies
  it to a database.
- For a new project: **SDK style**.
- **Code analysis** stops bad T-SQL at the build, when a rule is an
  error.
