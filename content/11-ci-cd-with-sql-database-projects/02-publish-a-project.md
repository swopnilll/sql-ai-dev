---
title: "Publish a project"
lede: The build gave you a .dacpac on your computer. Publish takes it to a database. This lesson shows what publish does, the publish profile and its options, and SqlPackage, the tool that does the work. The exam asks which option protects the data and which one drops objects.
quiz:
  - q: "A table in the database has 2 million rows. In the project you add one column to it and you publish. What does publish do?"
    options:
      - "It drops the table and makes it again"
      - "It runs ALTER TABLE ... ADD for the new column. The rows stay"
      - "It fails. You must write the ALTER yourself"
    answer: 1
    why: "Publish compares and does only the steps that are necessary."
  - q: "Which option stops a publish when a change can lose rows?"
    options:
      - "DropObjectsNotInSource"
      - "BlockOnPossibleDataLoss"
      - "IgnoreColumnOrder"
    answer: 1
    why: "BlockOnPossibleDataLoss, True by default."
  - q: "The database has a table that is not in the project. DropObjectsNotInSource is False. What happens to the table at publish?"
    options:
      - "It is dropped"
      - "It stays"
      - "The publish fails"
    answer: 1
    why: "With False, publish drops nothing that is extra. With True, the table is dropped."
  - q: "Which tool applies a .dacpac to a database from the command line?"
    options:
      - "SqlPackage"
      - "dotnet build"
      - "sqlcmd"
    answer: 0
    why: "SqlPackage /Action:Publish. dotnet build makes the .dacpac. sqlcmd runs T-SQL scripts."
  - q: "Which SqlPackage action makes the T-SQL script of the changes and does NOT change the database?"
    options:
      - "Publish"
      - "Script"
      - "Extract"
    answer: 1
    why: "Script: the deployment script only, for a review. Extract makes a .dacpac from a database."
  - q: "What is in a publish profile?"
    options:
      - "The .sql files of the project"
      - "The target (server, database) and the options of the publish"
      - "The rows of the tables"
    answer: 1
    why: "A .publish.xml file. You keep it with the project, so each publish uses the same options."
---

# Publish a Project

In [What is a SQL database project?](/learn/ci-cd-with-sql-database-projects/what-is-a-sql-database-project)
the build made a `.dacpac`. The database did not change. **Publish**
is the step that changes it.

## 1. What publish does

```check
{
  "tag": "Predict",
  "q": "The table TableTest is in the database with rows. In the project you change Description from nvarchar(100) to nvarchar(101), you build and you publish. What does publish run?",
  "options": [
    "DROP TABLE, then CREATE TABLE with the new type",
    "ALTER TABLE ... ALTER COLUMN Description nvarchar(101)",
    "Nothing. A type cannot change at publish"
  ],
  "answer": 1,
  "hints": ["Then the rows are lost. The tool does the smallest step that works.", null, "It can. Publish makes the ALTER for you."],
  "why": "Publish compares the .dacpac with the database and does only the difference."
}
```

![The .dacpac says: Description nvarchar(101) and a new column Email. The database has Description nvarchar(100). SqlPackage compares the two, puts the steps in the correct order, and runs a script with only the differences: ALTER COLUMN and ADD. No DROP TABLE, and the rows stay.](cicd-3-publish-diff.svg)

Publish also puts the steps in the **correct order**. A table is made
before the view that reads it.

## 2. The publish profile

A **publish profile** is a file (`.publish.xml`) with the **target**
of the publish and its **options**.

```xml
<Project>
  <PropertyGroup>
    <TargetDatabaseName>dp-800</TargetDatabaseName>
    <TargetConnectionString>Server=your-server.database.windows.net;...</TargetConnectionString>
    <BlockOnPossibleDataLoss>True</BlockOnPossibleDataLoss>
    <DropObjectsNotInSource>False</DropObjectsNotInSource>
  </PropertyGroup>
</Project>
```

![BlockOnPossibleDataLoss, default True: publish stops if a change can lose rows. DropObjectsNotInSource, default False: when True, objects in the database that are not in the project are dropped. IgnoreColumnOrder: a different column order is not a difference. AllowIncompatiblePlatform: publish also when the target platform of the project and the database are different.](cicd-4-publish-options.svg)

```check
{
  "tag": "Exam style",
  "q": "The table Customer has rows. A developer removes the column Phone from Customer.sql. The pipeline publishes with the default options. What happens?",
  "options": [
    "The column is dropped and its data is lost",
    "The publish stops with an error, because BlockOnPossibleDataLoss is True",
    "The column stays, and the publish is successful"
  ],
  "answer": 1,
  "hints": ["The default protects you from this.", null, "The project says that the column must go. Publish cannot ignore that."],
  "why": "To drop a column that has data is a possible loss of data. With the default (True), publish stops. A person must decide."
}
```

```check
{
  "tag": "Exam style",
  "q": "A DBA made the table dbo.TempFix directly in the production database. It is not in the project. After each deployment, the database must have exactly the objects of the project, and no others. Which option do you set?",
  "options": [
    "BlockOnPossibleDataLoss = False",
    "DropObjectsNotInSource = True",
    "IgnoreColumnOrder = True"
  ],
  "answer": 1,
  "hints": ["That permits changes that lose data. It does not drop extra objects.", null, "That is about the order of columns."],
  "why": "'Not in source' = not in the project. True drops them. The default is False, so the extra table stays."
}
```

```check
{
  "q": "Your database is full of tables that are not in the new project. You publish with DropObjectsNotInSource = True. What do you expect?",
  "options": [
    "Nothing. Only the project tables change",
    "Publish tries to drop all the tables that are not in the project",
    "The tables are copied in to the project"
  ],
  "answer": 1,
  "hints": ["That is the behavior of False.", null, "Publish goes from the project to the database, not back."],
  "why": "This is why the default is False. Use True only when the project has ALL the objects of the database."
}
```

## 3. SqlPackage

The publish in VS Code uses a command-line tool: **SqlPackage**. A
pipeline uses the same tool.

```bash
SqlPackage /Action:Publish \
  /SourceFile:bin/Debug/dp-800.dacpac \
  /Profile:dp-800.publish.xml

# or with no profile:
SqlPackage /Action:Publish /SourceFile:bin/Debug/dp-800.dacpac \
  /TargetConnectionString:"Server=...;Database=dp-800;..." \
  /p:BlockOnPossibleDataLoss=True
```

| `/Action:` | What it does |
|---|---|
| **Publish** | Changes the database to match the `.dacpac` |
| **Script** | Makes the T-SQL script of the changes. **Changes nothing** |
| **DeployReport** | Makes a report (XML) of the changes that a publish would do |
| **Extract** | Makes a `.dacpac` **from** a database |
| **Export** / **Import** | Makes or loads a `.bacpac` (schema **and** data) |

```check
{
  "tag": "Exam style",
  "q": "Before each production deployment, a DBA must read and approve the exact T-SQL that will run. The database must not change in this step. Which SqlPackage action?",
  "options": [
    "/Action:Publish",
    "/Action:Script",
    "/Action:Extract"
  ],
  "answer": 1,
  "hints": ["Publish changes the database.", null, "Extract goes the other way: from a database to a .dacpac."],
  "why": "Script compares the .dacpac with the target and writes the deployment script to a file. Nothing runs."
}
```

```check
{
  "tag": "Exam style",
  "q": "A database was made by hand years ago. There is no project. You want a .dacpac of its schema as a start. Which action?",
  "options": [
    "/Action:Extract",
    "/Action:Export",
    "/Action:Publish"
  ],
  "answer": 0,
  "hints": [null, "Export makes a .bacpac, with the data.", "Publish needs a .dacpac as its source."],
  "why": "Extract = database to .dacpac (schema). Export = database to .bacpac (schema and data)."
}
```

## 4. The connection

To publish, the tool must connect to the target database, with one of
the methods of the security section: a SQL login, or Microsoft Entra
ID. **Trust server certificate** tells the client to not validate the
certificate of the server. Use it for a local test server, not for
production.

> [!WARNING]
> **Exam traps**
>
> - Publish does **only the difference**, in the correct order. No
>   drop and recreate for a new column.
> - **`BlockOnPossibleDataLoss`**: default **True**. Stops a publish
>   that can lose rows.
> - **`DropObjectsNotInSource`**: default **False**. True drops what
>   is in the database and not in the project.
> - Publish profile = **`.publish.xml`**: target and options.
> - **SqlPackage** does the publish, in VS Code and in a pipeline.
> - **Script** = the script only. **DeployReport** = a report.
>   **Extract** = database → `.dacpac`. **Export** = database →
>   `.bacpac`.
> - Change the project → **build** → **publish**. A publish of an old
>   `.dacpac` deploys the old schema.

Next: [Reference data in a project](/learn/ci-cd-with-sql-database-projects/reference-data),
where the rows go when the .dacpac has none.

## Key takeaways

- **Publish** compares the `.dacpac` with the database and runs only
  the changes.
- The **publish profile** keeps the target and the options in a file.
- Two options decide the risk: **`BlockOnPossibleDataLoss`** (keep
  True) and **`DropObjectsNotInSource`** (True only with a complete
  project).
- **SqlPackage** is the tool. Its actions are Publish, Script,
  DeployReport, Extract, Export, Import.
