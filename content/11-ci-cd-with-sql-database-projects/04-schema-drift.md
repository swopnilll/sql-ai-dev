---
title: "Schema drift and Schema Compare"
lede: The project says what the database must be. But a person with access can run ALTER TABLE directly in the database. Then the two are different, and the next publish gives a surprise. This lesson shows what schema drift is, how to find it with Schema Compare, and how to resolve it.
quiz:
  - q: "What is schema drift?"
    options:
      - "The rows of a table changed"
      - "The schema of the database is different from the project, because of a change outside the project"
      - "A build error in the project"
    answer: 1
    why: "Drift = the database changed (or the project changed) and the two do not match."
  - q: "You changed a .sql file of the project and you run Schema Compare with the project as the source. What must you do first?"
    options:
      - "Publish the project"
      - "Build the project"
      - "Nothing"
    answer: 1
    why: "The comparison uses the last build. With no new build, it compares an old version. Do not publish: that makes the changes."
  - q: "In Schema Compare, in which direction does a change go?"
    options:
      - "From the target to the source"
      - "From the source to the target"
      - "In the two directions"
    answer: 1
    why: "Apply and Generate Script make the target the same as the source."
  - q: "A DBA added an index directly in production, and it must stay. How do you resolve the drift?"
    options:
      - "Publish the project"
      - "Compare with the database as the source and the project as the target, apply, and commit"
      - "Set DropObjectsNotInSource = True"
    answer: 1
    why: "Bring the change in to the project. Then it is in source control and the next publish keeps it."
  - q: "The database has the column Notes. The project has the column Note. What does the comparison show for the table?"
    options:
      - "A rename of the column"
      - "A change: drop the column Notes, add the column Note"
      - "No difference"
    answer: 1
    why: "The tool compares names. Two names = two columns. The data of Notes would be lost."
  - q: "What can be the target of Schema Compare?"
    options:
      - "A database only"
      - "A database, a .dacpac file, or a project"
      - "A publish profile"
    answer: 1
    why: "Source and target can each be a database, a .dacpac or a project."
---

# Schema Drift and Schema Compare

## 1. What schema drift is

```check
{
  "tag": "Predict",
  "q": "At night, a query fails in production because Description is too short. A DBA runs ALTER TABLE ... ALTER COLUMN Description nvarchar(200) directly in the database. The project still says nvarchar(100). Nobody changes the project. What happens at the next publish?",
  "options": [
    "Nothing. Publish does not look at columns that are there",
    "Publish tries to change the column back to nvarchar(100)",
    "Publish updates the project to nvarchar(200)"
  ],
  "answer": 1,
  "hints": ["Publish compares all the objects of the project with the database.", null, "Publish goes from the project to the database. It never changes the project."],
  "why": "The project is the state that publish wants. It sees 200 in the database and 100 in the project, so it makes the column 100 again. The fix of the DBA is lost, or the publish is blocked for possible data loss."
}
```

> **Schema drift**: the schema of the database and the project do not
> match, because a change was made **outside the project**.

![On day 1 the project and the database are the same. A person runs ALTER TABLE by hand in the database: Description becomes nvarchar(200) and a column Notes is added. In the project a developer adds a column Note. Schema Compare with the project as source and the database as target shows the action Change: alter Description to 100, drop Notes, add Note.](cicd-7-schema-drift.svg)

## 2. Find it: Schema Compare

In VS Code: right-click the project, **Schema Compare**.

| Part | Meaning |
|---|---|
| **Source** | The side that is the model |
| **Target** | The side that would change. A **database**, a **`.dacpac`**, or a **project** |
| **Options** | Which object types and which differences to compare |
| **Compare** | Shows the list of differences |
| **Switch direction** | Exchanges source and target |
| **Generate script** | Makes the T-SQL to make the target the same as the source. Runs nothing |
| **Apply** | Makes the changes in the target |

Each difference has an **action**, seen from the target:

| Action | Meaning |
|---|---|
| **Add** | The object is in the source and not in the target |
| **Change** | The object is in the two, but different |
| **Delete** | The object is in the target and not in the source |

```check
{
  "tag": "Exam style",
  "q": "You changed two files in the project. You run Schema Compare (source: project, target: database), and it shows NO differences for those two objects. You are sure that the database does not have the changes. What did you not do?",
  "options": [
    "You did not publish the project",
    "You did not build the project. The comparison used the old build",
    "You did not commit to source control"
  ],
  "answer": 1,
  "hints": ["If you publish, the differences go away. That is not a way to see them.", null, "Schema Compare does not read source control."],
  "why": "The project side of the comparison is the last build. Save, build, then compare. And do not publish before: a publish makes the changes that you wanted to examine."
}
```

```check
{
  "tag": "Exam style",
  "q": "Source: the project, with 1 table. Target: a database with 12 tables. The comparison shows 11 rows with the action Delete. What does it mean, and what happens to those tables at a publish with the default options?",
  "options": [
    "The tables are damaged. Publish repairs them",
    "The 11 tables are not in the project. With DropObjectsNotInSource = False, publish does not drop them",
    "The 11 tables are dropped at the next publish"
  ],
  "answer": 1,
  "hints": ["Delete is an action of the comparison, not a state of the table.", null, "That is true only with DropObjectsNotInSource = True."],
  "why": "Delete = in the target and not in the source. The comparison shows all differences. The publish option decides if the drop really happens."
}
```

```check
{
  "tag": "Exam style",
  "q": "The database has the column Notes with data. A developer wants the name Note, and changes the name in the CREATE TABLE of the project. The comparison shows: drop column Notes, add column Note. What is the risk?",
  "options": [
    "No risk. It is a rename",
    "The data of Notes is lost: the tool sees two different columns",
    "The build fails"
  ],
  "answer": 1,
  "hints": ["The tool compares names. It does not know that you wanted a rename.", null, "The project is valid. The build is successful."],
  "why": "A different name is a different column: one DROP and one ADD. With the default BlockOnPossibleDataLoss = True, the publish stops. That is the protection working."
}
```

In a pipeline there is no person to click. There, SqlPackage gives the
same answer as a file:

| SqlPackage action | Gives |
|---|---|
| `/Action:DeployReport` | A report of the changes that a publish **would** do to the target |
| `/Action:Script` | The T-SQL script of those changes |
| `/Action:DriftReport` | A report of the changes made to a **registered** database after its last deployment |

## 3. Resolve it

![If the database is correct: compare with the database as the source and the project as the target, apply the change to the project files, and commit. If the project is correct: compare with the project as the source and the database as the target, or publish, and the change that was made by hand is removed. The change always goes from the source to the target.](cicd-8-resolve-drift.svg)

```check
{
  "tag": "Exam style",
  "q": "A DBA made an index directly in production to fix a slow query. It works and must stay. The next release is in two days. What do you do so that the release does not remove the index?",
  "options": [
    "Nothing. Publish never drops an index",
    "Schema Compare with the database as source and the project as target, apply the index to the project, commit",
    "Set BlockOnPossibleDataLoss = False"
  ],
  "answer": 1,
  "hints": ["An index is an object. With some options, publish drops objects that are not in the project.", null, "That permits loss of data. It does not keep the index."],
  "why": "Bring the hotfix in to the project. Now source control has it, each environment gets it, and no publish removes it."
}
```

```check
{
  "tag": "Exam style",
  "q": "A team has drift after almost each release, because some persons change production by hand. Which change removes the cause?",
  "options": [
    "Run Schema Compare more frequently",
    "All schema changes go through the project and the pipeline. Persons get no permission to change the schema of production",
    "Set DropObjectsNotInSource = True"
  ],
  "answer": 1,
  "hints": ["That finds the drift. It does not stop it.", null, "That removes the extra objects, with their data. It does not stop people from making them."],
  "why": "Drift comes from changes outside the project. The fix is the process: one way to change the schema, and permissions that enforce it."
}
```

> [!WARNING]
> **Exam traps**
>
> - **Schema drift** = database and project do not match, from a
>   change **outside the project**.
> - Before a compare: **save and build**. Do **not** publish.
> - Changes go **source → target**. **Switch direction** exchanges
>   them.
> - Target can be a **database**, a **`.dacpac`** or a **project**.
> - **Add** / **Change** / **Delete** are seen from the target.
>   Delete = in the target only.
> - **Generate script** runs nothing. **Apply** changes the target.
> - A different column name = **drop + add**, not a rename. Data loss.
> - Keep a hotfix: database as **source**, project as **target**,
>   then commit.
> - In a pipeline: `SqlPackage /Action:DeployReport` or `Script`.

Next: [Unit tests for a database project](/learn/ci-cd-with-sql-database-projects/unit-tests),
to examine that the code gives the correct result.

## Key takeaways

- A publish makes the database the same as the project. A change made
  by hand in the database is **removed** or **blocks** the publish.
- **Schema Compare** shows the differences and can script or apply
  them, in one direction.
- Decide which side is correct, then make the other side the target.
- Prevent drift: all changes through the **project**.
