---
title: "Reference data in a project"
lede: A project builds a .dacpac, and a .dacpac has no rows. But some tables are useless when they are empty, for example a table of order statuses. This lesson shows where those rows go, and how to write a script that is safe to run at each publish.
quiz:
  - q: "Where do you put the rows of a lookup table in a SQL database project?"
    options:
      - "In the CREATE TABLE file of the table"
      - "In a post-deployment script"
      - "In the publish profile"
    answer: 1
    why: "The .dacpac has the schema only. Rows go in a post-deployment script."
  - q: "Why a POST-deployment script and not a PRE-deployment script?"
    options:
      - "A post-deployment script is faster"
      - "It runs after the schema changes, so the tables are there"
      - "A pre-deployment script cannot have INSERT"
    answer: 1
    why: "A new table does not exist when the pre-deployment script runs."
  - q: "How frequently does the post-deployment script run?"
    options:
      - "Only at the first publish"
      - "At each publish"
      - "Only when the script changed"
    answer: 1
    why: "At each publish. So the script must be safe to run again."
  - q: "A post-deployment script has only INSERT INTO dbo.Status VALUES (1, 'Active'). Id is the primary key. What happens at the second publish?"
    options:
      - "Nothing"
      - "An error: the primary key value is there already"
      - "A second row with Id 1"
    answer: 1
    why: "The row is there from the first publish. Use MERGE, or delete and insert, or IF NOT EXISTS."
  - q: "In MERGE, which clause adds a row that is in the source and not in the table?"
    options:
      - "WHEN MATCHED THEN UPDATE"
      - "WHEN NOT MATCHED BY TARGET THEN INSERT"
      - "WHEN NOT MATCHED BY SOURCE THEN DELETE"
    answer: 1
    why: "Not matched by target = the target (the table) does not have it. So insert."
  - q: "How many post-deployment scripts can a project have?"
    options:
      - "One. It can include other files with :r"
      - "One for each table"
      - "No limit"
    answer: 0
    why: "One pre-deployment and one post-deployment script. The SQLCMD command :r includes other .sql files in it."
---

# Reference Data in a Project

> **Reference data** (or static data): rows that the application
> needs to work, and that change rarely. A list of order statuses,
> countries, product categories. It is part of the design of the
> database, so it belongs in source control.

## 1. Where the rows go

```check
{
  "tag": "Predict",
  "q": "The project has Status.sql with CREATE TABLE dbo.Status. You build and publish to a new, empty database. How many rows does dbo.Status have?",
  "options": [
    "The rows of the development database",
    "0. The .dacpac has the schema only",
    "The build fails with no rows"
  ],
  "answer": 1,
  "hints": ["The project does not read rows from a database.", null, "A table with no rows is valid."],
  "why": "A .dacpac has no data. You must add the rows with a script that runs at publish."
}
```

![One publish has three steps in order. The pre-deployment script runs before the schema changes, when the new tables are not there yet. The schema changes come from the .dacpac. The post-deployment script runs after them, when the tables are there, and is the place for reference data. The scripts run at each publish.](cicd-5-deploy-order.svg)

In VS Code: right-click the project, **Add Post-Deployment Script**.
In the project file it is not a normal object:

```xml
<PostDeploy Include="Script.PostDeployment1.sql" />
```

A project has **one** pre-deployment and **one** post-deployment
script. To keep a file for each table, include the files with the
SQLCMD command `:r`:

```sql
-- Script.PostDeployment1.sql
:r .\ReferenceData\Status.sql
:r .\ReferenceData\Country.sql
```

```check
{
  "tag": "Exam style",
  "q": "A new table dbo.Country comes with this release, and it must have its 195 rows after the deployment. A developer puts the INSERT statements in the pre-deployment script. What happens at the publish to production?",
  "options": [
    "It works. The order is not important",
    "An error: the table dbo.Country does not exist when the pre-deployment script runs",
    "The rows are added two times"
  ],
  "answer": 1,
  "hints": ["Look at the picture: what is there at step 1?", null, "The script does not get that far."],
  "why": "Pre-deployment is before the schema changes. The table is made in step 2. The rows must go in step 3, the post-deployment script."
}
```

## 2. Safe to run again

The post-deployment script runs at **each** publish. A script that is
safe to run again is called **idempotent**: the second run gives the
same result as the first.

```check
{
  "tag": "Predict",
  "q": "The script is: INSERT INTO dbo.Status (Id, Name) VALUES (1, 'Active'), (2, 'Closed'); Id is the primary key. The first publish is successful. What happens at the second publish?",
  "options": [
    "Nothing. The rows are there",
    "The publish fails: violation of the primary key",
    "The table has 4 rows"
  ],
  "answer": 1,
  "hints": ["The INSERT does not look if the row is there.", null, "A primary key does not permit the same Id two times."],
  "why": "A plain INSERT is not safe to run again. There are two usual solutions."
}
```

**Solution 1: delete, then insert**

```sql
DELETE FROM dbo.Status WHERE Id IN (1, 2);

INSERT INTO dbo.Status (Id, Name)
VALUES (1, 'Active'), (2, 'Closed');
```

Always write the **list of columns** in the `INSERT`. When someone
adds a column to the table later, the script continues to work.

**Solution 2: MERGE**

![MERGE compares the source, the rows in the script, with the target, the table, on Id. The same in the two: nothing. In the two but different: WHEN MATCHED THEN UPDATE. Only in the source: WHEN NOT MATCHED BY TARGET THEN INSERT. Only in the table: WHEN NOT MATCHED BY SOURCE THEN DELETE, optional.](cicd-6-merge.svg)

```sql
MERGE INTO dbo.Status AS target
USING (VALUES
    (1, 'Active'),
    (2, 'Closed'),
    (3, 'On hold')
) AS source (Id, Name)
ON target.Id = source.Id
WHEN MATCHED THEN
    UPDATE SET Name = source.Name
WHEN NOT MATCHED BY TARGET THEN
    INSERT (Id, Name) VALUES (source.Id, source.Name)
WHEN NOT MATCHED BY SOURCE THEN
    DELETE;
```

```check
{
  "q": "The script has the MERGE above. A person changed the name of Id 2 to 'Clsed' directly in production. What does the next publish do to that row?",
  "options": [
    "Nothing. MERGE only adds rows",
    "WHEN MATCHED: it updates the name to 'Closed' again",
    "It deletes the row"
  ],
  "answer": 1,
  "hints": ["Look at the first WHEN clause.", null, "Id 2 is in the source, so it is matched."],
  "why": "The Id is in the two, so the row is matched and updated from the script. The script in source control is the truth."
}
```

```check
{
  "tag": "Exam style",
  "q": "dbo.Orders has a foreign key to dbo.Status, and there are orders with status 1. The post-deployment script uses DELETE FROM dbo.Status, then INSERT of all the rows. The publish fails. Which change keeps the script safe to run again and makes it work?",
  "options": [
    "Move the script to pre-deployment",
    "Use MERGE: it updates and inserts, and does not delete rows that are in use",
    "Remove the list of columns from the INSERT"
  ],
  "answer": 1,
  "hints": ["The foreign key is there before and after.", null, "That does not change the DELETE."],
  "why": "The DELETE fails because orders use the rows. MERGE changes the rows where they are, so the foreign key is not broken."
}
```

```check
{
  "tag": "Exam style",
  "q": "The status 'Old' (Id 9) was removed from the script last month, but the row is still in all the databases. The MERGE has WHEN MATCHED and WHEN NOT MATCHED BY TARGET only. What must you add so that the script removes such rows?",
  "options": [
    "WHEN NOT MATCHED BY SOURCE THEN DELETE",
    "WHEN NOT MATCHED BY TARGET THEN DELETE",
    "DropObjectsNotInSource = True in the publish profile"
  ],
  "answer": 0,
  "hints": [null, "Not matched by target = the table does not have the row. There is nothing to delete.", "That option drops objects (tables, views), not rows."],
  "why": "Not matched by SOURCE = the row is in the table and not in the script. That clause is optional, so without it old rows stay."
}
```

> [!WARNING]
> **Exam traps**
>
> - A `.dacpac` has **no rows**. Reference data = **post-deployment
>   script**.
> - Order: **pre-deployment → schema changes → post-deployment**.
> - The scripts run at **each publish**. They must be safe to run
>   again (idempotent).
> - A plain `INSERT` fails the second time.
> - **Delete + insert** fails when a foreign key uses the rows.
>   **MERGE** does not.
> - `NOT MATCHED BY TARGET` → **INSERT**. `NOT MATCHED BY SOURCE` →
>   **DELETE**. `MATCHED` → **UPDATE**.
> - One pre-deployment and one post-deployment script for each
>   project. Include more files with **`:r`**.
> - `DropObjectsNotInSource` is for objects, not for rows.

Next: [Schema drift and Schema Compare](/learn/ci-cd-with-sql-database-projects/schema-drift),
when the database changes outside the project.

## Key takeaways

- **Reference data** is in source control, in a **post-deployment
  script**.
- The script runs at each publish, so write it to be **safe to run
  again**.
- **MERGE** makes the table the same as the script: update, insert,
  and (optional) delete.
- Always write the **list of columns**.
