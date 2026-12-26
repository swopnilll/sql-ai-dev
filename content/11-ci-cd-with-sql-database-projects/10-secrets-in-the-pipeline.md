---
title: "Secrets in the pipeline, and integration tests"
lede: The deploy step needs a connection string, and the workflow file is readable by all who have access to the repository. This lesson shows how a secret keeps the value out of the file, and where tests go in the pipeline.
quiz:
  - q: "How does a workflow use the repository secret SQL_CONNECTION_STRING?"
    options:
      - "$SQL_CONNECTION_STRING"
      - "${{ secrets.SQL_CONNECTION_STRING }}"
      - "secrets[SQL_CONNECTION_STRING]"
    answer: 1
    why: "A dollar sign, two curly brackets, secrets, a dot, and the name."
  - q: "You saved a repository secret last month. Can you read its value now in Settings?"
    options:
      - "Yes"
      - "No. You can only replace it or delete it"
      - "Yes, with the role of owner"
    answer: 1
    why: "A secret cannot be read after it is saved."
  - q: "What does the log of a run show in place of the value of a secret?"
    options:
      - "The value"
      - "***"
      - "The name of the secret"
    answer: 1
    why: "GitHub hides the values of secrets in logs."
  - q: "Where do you make a repository secret?"
    options:
      - "Settings › Secrets and variables › Actions"
      - "In the file .gitignore"
      - "In the publish profile"
    answer: 0
    why: "New repository secret, with a name and a value."
  - q: "Where does an integration test step go in the pipeline?"
    options:
      - "Before the build"
      - "After the deployment to a test database"
      - "Before checkout"
    answer: 1
    why: "It runs against a deployed database, so the deployment comes first."
  - q: "What is the difference between a unit test and an integration test?"
    options:
      - "A unit test examines one unit of code alone. An integration test examines the parts together on a real database"
      - "A unit test is in C#, an integration test is in T-SQL"
      - "No difference"
    answer: 0
    why: "Unit = one object. Integration = the parts fit together."
---

# Secrets in the Pipeline, and Integration Tests

## 1. The problem

```check
{
  "tag": "Predict",
  "q": "The workflow file has the connection string with the user name and the password in plain text. The repository is private, with 12 members. Who can read the password of the server admin?",
  "options": [
    "Only the person who wrote the file",
    "All 12 members, and each person who gets access later, because the file and its history stay",
    "Nobody. GitHub hides it"
  ],
  "answer": 1,
  "hints": ["The file is in the repository. All members can open it.", null, "GitHub hides the value of a SECRET in a log. Plain text in a file is not a secret."],
  "why": "Never add, commit or push a password, a key or personal data in plain text. Private only limits who can see the repository. It does not hide a line of a file."
}
```

## 2. A secret

> **Secret**: a value that GitHub keeps encrypted, outside the
> repository. The workflow file has only its **name**.

![The workflow file is in the repository and has only the name of the secret, written as dollar sign, two curly brackets, secrets dot SQL_CONNECTION_STRING. The value is in the secret store of GitHub: encrypted, and after you save it nobody can read it, only replace it. At run time the runner gets the value, and the log shows three stars.](cicd-19-secret-flow.svg)

Make it: **Settings › Secrets and variables › Actions › New
repository secret**. Then use it:

```yaml
      - name: Deploy
        uses: azure/sql-action@v2
        with:
          connection-string: ${{ secrets.SQL_CONNECTION_STRING }}
          path: 'bin/Debug/dp-800.dacpac'
          action: 'publish'
```

```check
{
  "tag": "Exam style",
  "q": "Which line gives the deploy step the value of the repository secret named SQL_CONNECTION_STRING?",
  "options": [
    "connection-string: 'SQL_CONNECTION_STRING'",
    "connection-string: ${{ secrets.SQL_CONNECTION_STRING }}",
    "connection-string: $(SQL_CONNECTION_STRING)"
  ],
  "answer": 1,
  "hints": ["That is the text SQL_CONNECTION_STRING, not its value.", null, "That is not the syntax of GitHub Actions."],
  "why": "${{ ... }} is an expression. secrets.NAME reads the secret with that name."
}
```

```check
{
  "tag": "Exam style",
  "q": "The password was in plain text in the workflow file for two weeks. Today you moved the connection string to a secret and committed the file. What more must you do?",
  "options": [
    "Nothing. The file has no password now",
    "Change the password of the login, and put the new value in the secret",
    "Make the repository public"
  ],
  "answer": 1,
  "hints": ["The old versions of the file are in the history.", null, "Then all the world can read the history."],
  "why": "Git keeps each earlier version. A password that was committed is exposed. Only a new password makes it safe."
}
```

```check
{
  "q": "A colleague asks you for the current value of the secret, to use it on their computer. You open Settings › Secrets and variables › Actions. What can you do there?",
  "options": [
    "Read the value and copy it",
    "Replace the value or delete the secret. You cannot read it",
    "Download all the secrets as a file"
  ],
  "answer": 1,
  "hints": ["Look at the middle card of the picture.", null, "There is no such function."],
  "why": "A secret can go in, and a workflow can use it. No person can read it back."
}
```

Three more facts:

| Fact | Detail |
|---|---|
| **Levels** | A secret can be for a **repository**, for an **environment** (for example production), or for an **organization** |
| **Variables** | For a value that is not sensitive (a server name), use a **variable**: `${{ vars.NAME }}` |
| **No password is better** | The pipeline can connect with a **Microsoft Entra identity** and no password. Then there is nothing to steal |

## 3. Tests in the pipeline

![The pipeline in order: checkout, setup .NET, build to a .dacpac, deploy to a test database, then integration tests with dotnet test against that database. A failed step stops the run. A unit test examines one unit of code alone. An integration test examines the parts together on a real database.](cicd-20-pipeline-with-tests.svg)

```yaml
      - name: Integration tests
        run: dotnet test IntegrationTests.csproj
```

```check
{
  "tag": "Exam style",
  "q": "A workflow has these steps: build, deploy to the test database, integration tests, deploy to production. An integration test fails. What happens to the production database?",
  "options": [
    "It gets the change. Tests only give a report",
    "Nothing. A failed step stops the run, and the later steps do not run",
    "It is rolled back"
  ],
  "answer": 1,
  "hints": ["By default a failed step stops the job.", null, "Production did not change, so there is nothing to roll back."],
  "why": "That is the purpose of the order: a change must pass the tests on a test database before it can go to production."
}
```

```check
{
  "tag": "Exam style",
  "q": "A release renames a column. Each stored procedure passes its unit test. But the application fails, because one of its queries still uses the old name. Which type of test finds this before production?",
  "options": [
    "A unit test of the table",
    "An integration test that runs the application query against the deployed test database",
    "Code analysis on build"
  ],
  "answer": 1,
  "hints": ["A unit test examines one object alone.", null, "Code analysis examines the T-SQL of the project. The query is in the application."],
  "why": "Each part was correct alone. The problem is between two parts. That is what an integration test is for."
}
```

> [!WARNING]
> **Exam traps**
>
> - No password, key or personal data in **plain text** in the
>   repository. A private repository does not change that.
> - **Settings › Secrets and variables › Actions**. Use:
>   **`${{ secrets.NAME }}`**.
> - A secret **cannot be read** after you save it. The log shows
>   **`***`**.
> - A password that was committed is in the **history**: change it.
> - Secret levels: **repository**, **environment**, **organization**.
>   Not sensitive: a **variable**, `${{ vars.NAME }}`.
> - **Unit test** = one unit alone. **Integration test** = the parts
>   together, on a deployed database.
> - Integration tests run **after** the deployment to a test database
>   and **before** production. `run: dotnet test <tests>.csproj`.

Next: [Branch rulesets: controls on the pipeline](/learn/ci-cd-with-sql-database-projects/branch-rulesets).

## Key takeaways

- The workflow file has the **name** of a secret. GitHub keeps the
  **value**.
- Move a value to a secret, **and** change the password that was
  exposed.
- Order of a full pipeline: **build → deploy to test → integration
  tests → production**.
- A failed step stops the run.
