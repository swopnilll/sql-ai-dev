---
title: "Deploy from the pipeline"
lede: The workflow builds a .dacpac on the runner. Nothing uses it yet. This lesson adds the deploy step, shows why the .dacpac is not in the repository, and what to do when the deployment stops for possible data loss.
quiz:
  - q: "Which action deploys a .dacpac to Azure SQL Database in a GitHub workflow?"
    options:
      - "actions/checkout"
      - "azure/sql-action"
      - "actions/setup-dotnet"
    answer: 1
    why: "azure/sql-action with action: publish. It uses SqlPackage."
  - q: "The build step made bin/Debug/dp-800.dacpac. Where is that file?"
    options:
      - "In the repository on GitHub"
      - "On the runner, only for this run"
      - "In the database"
    answer: 1
    why: "The build output is temporary on the runner. It is not committed."
  - q: "The deploy step fails with 'Rows were detected. The schema update is terminating because data loss might occur.' Which option caused the stop?"
    options:
      - "DropObjectsNotInSource"
      - "BlockOnPossibleDataLoss"
      - "IgnoreColumnOrder"
    answer: 1
    why: "True by default. It stops a publish that can lose rows."
  - q: "How do you give a SqlPackage option to azure/sql-action?"
    options:
      - "With the input arguments, for example '/p:BlockOnPossibleDataLoss=false'"
      - "With a second checkout step"
      - "It is not possible"
    answer: 0
    why: "arguments takes the same /p: options as SqlPackage and a publish profile."
  - q: "The project has a post-deployment script. What must you add to the workflow so that it runs at deployment?"
    options:
      - "A step with run: sqlcmd for the script"
      - "Nothing. The script is in the .dacpac and runs at each publish"
      - "A second workflow"
    answer: 1
    why: "Pre- and post-deployment scripts are part of the build. Publish runs them."
  - q: "Where must the connection string of the deploy step be?"
    options:
      - "In plain text in the workflow file"
      - "In a secret"
      - "In the .sqlproj file"
    answer: 1
    why: "The workflow file is in the repository, with its history. A secret is kept out of it."
---

# Deploy from the Pipeline

In [A pipeline with GitHub Actions](/learn/ci-cd-with-sql-database-projects/deployment-pipeline)
the workflow ran `dotnet build`. That is continuous integration. Now
the deployment.

## 1. Where is the .dacpac?

```check
{
  "tag": "Predict",
  "q": "The build step of the workflow was successful and made bin/Debug/dp-800.dacpac. You open the repository on GitHub and look in bin/Debug. What do you find?",
  "options": [
    "The new .dacpac of the workflow",
    "Not the new one. The workflow made it on the runner and did not commit it",
    "An error"
  ],
  "answer": 1,
  "hints": ["A build does not make a commit.", null, "The repository is not changed by a build."],
  "why": "The runner is a temporary machine. Its files go away at the end of the run. So the step that uses the .dacpac must run in the same job, after the build."
}
```

## 2. The deploy step

![The step uses azure/sql-action version 2. connection-string is the target database and must come from a secret. path is the .dacpac that the build step made on the runner. action publish changes the database to match the .dacpac. arguments, optional, gives SqlPackage options such as /p:DropObjectsNotInSource=false.](cicd-17-deploy-step.svg)

```yaml
      - name: Build
        run: dotnet build dp-800.sqlproj

      - name: Deploy
        uses: azure/sql-action@v2
        with:
          connection-string: ${{ secrets.SQL_CONNECTION }}
          path: 'bin/Debug/dp-800.dacpac'
          action: 'publish'
```

It does what **Publish** did in VS Code: SqlPackage compares the
`.dacpac` with the database and runs only the difference.

```check
{
  "tag": "Exam style",
  "q": "A workflow has the connection string in plain text, with the password: connection-string: 'Server=...;User ID=sqladmin;Password=P@ss...'. The repository is private. Why must this change?",
  "options": [
    "The action cannot read plain text",
    "All persons with access to the repository can read the password, and it stays in the history of Git",
    "A private repository cannot run a workflow"
  ],
  "answer": 1,
  "hints": ["It can. The deployment works, and that is the problem.", null, "It can."],
  "why": "The workflow file is source code. A password there is exposed. The value must be a secret: ${{ secrets.NAME }}. GitHub also hides a secret in the log as ***."
}
```

```check
{
  "tag": "Exam style",
  "q": "The project has a post-deployment script that fills dbo.Status with MERGE. The workflow has only checkout, setup .NET, build and the deploy step above. Does the reference data arrive in the database?",
  "options": [
    "No. You must add a step that runs the script",
    "Yes. The script is part of the .dacpac, and publish runs it after the schema changes",
    "Only at the first run"
  ],
  "answer": 1,
  "hints": ["The build puts the pre- and post-deployment scripts in the .dacpac.", null, "It runs at each publish."],
  "why": "You change nothing in the workflow. Pre-deployment, schema changes and post-deployment are one publish."
}
```

## 3. The deployment stops

![The build is successful, the deploy fails with: Rows were detected. The schema update is terminating because data loss might occur. BlockOnPossibleDataLoss is True by default. Good: keep the data with a safe change or a pre-deployment script. Risky: the argument /p:BlockOnPossibleDataLoss=false. Not in production: empty the table by hand.](cicd-18-data-loss-block.svg)

```check
{
  "tag": "Exam style",
  "q": "The deploy step to PRODUCTION fails with 'Rows were detected ... data loss might occur'. The change drops the column Phone of Customer, and the data must move to a new table CustomerPhone first. What is the correct solution?",
  "options": [
    "Add arguments: '/p:BlockOnPossibleDataLoss=false' and run again",
    "Run TRUNCATE TABLE dbo.Customer, then run the workflow again",
    "Add the copy of the data to a pre-deployment script in the project, so the data is safe before the column is dropped"
  ],
  "answer": 2,
  "hints": ["That drops the column with its data. The phone numbers are lost.", "That deletes all the customers.", null],
  "why": "The pre-deployment script runs before the schema changes, when the column is still there. The data is copied, then the column can go."
}
```

```check
{
  "tag": "Exam style",
  "q": "A workflow deploys to a test database that is made again each night. Its rows are not important, and deployments must never stop for possible data loss. What do you add to the deploy step?",
  "options": [
    "arguments: '/p:BlockOnPossibleDataLoss=false'",
    "arguments: '/p:DropObjectsNotInSource=true'",
    "action: 'script'"
  ],
  "answer": 0,
  "hints": [null, "That drops extra objects. It does not permit data loss in a table that changes.", "That does not deploy."],
  "why": "The option is correct when the data really is not important. For production, keep the default True."
}
```

The runner must also be able to connect: the firewall of the logical
server must permit it.

> [!WARNING]
> **Exam traps**
>
> - The `.dacpac` of the build is on the **runner**, not in the
>   repository. Build and deploy in the **same job**.
> - **`azure/sql-action`**: `connection-string`, `path`,
>   `action: 'publish'`, optional `arguments`.
> - `arguments` = SqlPackage options: `/p:BlockOnPossibleDataLoss=...`,
>   `/p:DropObjectsNotInSource=...`.
> - Connection string: **from a secret**, never plain text.
> - "Rows were detected ... data loss might occur" =
>   **`BlockOnPossibleDataLoss`** did its work. The database did not
>   change.
> - Production: keep the data (**pre-deployment script**). Do not
>   turn the option off, do not empty the table.
> - Pre- and post-deployment scripts are **in the `.dacpac`**. No
>   extra step in the workflow.

Next: [Secrets in the pipeline, and integration tests](/learn/ci-cd-with-sql-database-projects/secrets-in-the-pipeline).

## Key takeaways

- The deploy step is one action: **`azure/sql-action`** with
  **`action: 'publish'`**.
- It publishes the `.dacpac` that the build step made in the same
  run.
- A stop for possible data loss is a protection. Decide what happens
  to the data, in the project.
- The connection string is a **secret**. That is the next lesson.
