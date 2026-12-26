---
title: "A pipeline with GitHub Actions"
lede: The project is on GitHub, and changes arrive through pull requests. Now a machine must build each change, with no person at the keyboard. In GitHub that is a workflow of GitHub Actions. This lesson shows the parts of the workflow file, which is what the exam asks you to read.
quiz:
  - q: "Where is a GitHub Actions workflow file?"
    options:
      - "In the root of the repository"
      - "In the folder .github/workflows"
      - "In the .sqlproj file"
    answer: 1
    why: "A .yml file in .github/workflows. In a different place, GitHub does not run it."
  - q: "Which key of the workflow says WHEN it runs?"
    options:
      - "on"
      - "runs-on"
      - "steps"
    answer: 0
    why: "on = the triggers. runs-on = the runner. The two names are near, the tasks are not."
  - q: "Which trigger lets a person start the workflow by hand?"
    options:
      - "push"
      - "pull_request"
      - "workflow_dispatch"
    answer: 2
    why: "workflow_dispatch adds the button Run workflow in the Actions tab."
  - q: "What is the difference between uses and run in a step?"
    options:
      - "uses runs an action that someone made. run runs a command"
      - "uses is for Windows, run is for Linux"
      - "No difference"
    answer: 0
    why: "uses: actions/checkout@v4 is an action. run: dotnet build is a command."
  - q: "Which command builds the SQL project in the pipeline?"
    options:
      - "dotnet build dp-800.sqlproj"
      - "SqlPackage /Action:Publish"
      - "git push"
    answer: 0
    why: "dotnet build makes the .dacpac. SqlPackage publish is the deployment step."
  - q: "Why is actions/checkout the first step?"
    options:
      - "It installs .NET"
      - "The runner is a new, empty machine. Checkout copies the code of the repository to it"
      - "It makes a branch"
    answer: 1
    why: "With no checkout, there is no .sqlproj on the runner to build."
---

# A Pipeline with GitHub Actions

> **Pipeline**: steps that a machine runs automatically when the code
> changes. Build, then test, then deploy. In GitHub, a pipeline is a
> **workflow** of **GitHub Actions**.

## 1. The workflow file

A workflow is one **YAML** file in the folder **`.github/workflows`**
of the repository.

![The file is YAML in .github/workflows. on says when it runs: push, pull_request, and workflow_dispatch for a manual run. runs-on says on which runner the job runs. steps is the list of steps in order. uses runs an action that someone made, with its inputs below with. run runs a command, here dotnet build.](cicd-15-workflow-anatomy.svg)

```check
{
  "tag": "Exam style",
  "q": "Read the workflow in the picture. A developer pushes a commit to the branch dev, with no pull request. Does the workflow run?",
  "options": [
    "Yes. It runs for each push",
    "No. The push trigger is only for the branch main",
    "Yes, because of workflow_dispatch"
  ],
  "answer": 1,
  "hints": ["Look below push: there is a filter.", null, "workflow_dispatch is the manual start. A push is not manual."],
  "why": "push with branches: [ \"main\" ] runs only for a push to main. When the developer opens a pull request from dev to main, the pull_request trigger starts it."
}
```

```check
{
  "tag": "Exam style",
  "q": "The team wants a button to run the build without a commit. Which line must be in the workflow?",
  "options": [
    "runs-on: manual",
    "workflow_dispatch: below on:",
    "run: start"
  ],
  "answer": 1,
  "hints": ["runs-on selects the machine.", null, "run is a command in a step."],
  "why": "workflow_dispatch is a trigger. It adds Run workflow to the Actions tab."
}
```

## 2. One run

```check
{
  "tag": "Predict",
  "q": "The job starts on a runner. A runner is a new machine that GitHub makes for this run. What is on its disk at the start?",
  "options": [
    "Your repository, built and ready",
    "Nothing of yours. No code, and possibly not the .NET version that you need",
    "The .dacpac of the last run"
  ],
  "answer": 1,
  "hints": ["The machine is new. Who copied the code to it?", null, "Each run starts clean. Nothing stays from the last run."],
  "why": "That is why the first steps are checkout (get the code) and setup-dotnet (install the SDK). Then the build can run."
}
```

![A trigger starts the run. GitHub starts a runner, a new and empty machine. Checkout copies the code. Setup .NET installs the SDK. dotnet build validates the project and makes the .dacpac. A failed step makes the run red. These steps are continuous integration. Continuous deployment adds steps that publish the .dacpac to a database.](cicd-16-pipeline-flow.svg)

```check
{
  "tag": "Exam style",
  "q": "A workflow has these steps in this order: (1) run: dotnet build dp-800.sqlproj, (2) uses: actions/checkout@v4, (3) uses: actions/setup-dotnet@v4. The run fails at step 1. Why?",
  "options": [
    "dotnet build cannot build a .sqlproj file",
    "The steps run in order. At step 1 the code is not on the runner yet",
    "A workflow can have only one step with uses"
  ],
  "answer": 1,
  "hints": ["It can, for an SDK-style project.", null, "There is no such limit."],
  "why": "Steps run from the top. Checkout first, then .NET, then the build."
}
```

### The runner

`runs-on` selects the machine: `ubuntu-latest`, `windows-latest`, or
your own machine (a **self-hosted runner**).

```check
{
  "tag": "Exam style",
  "q": "The project is SDK style (Microsoft.Build.Sql). The team wants to build it on runs-on: ubuntu-latest. Is it possible?",
  "options": [
    "No. A SQL project needs Windows",
    "Yes. SDK-style projects are cross-platform and build with dotnet build",
    "Only with a self-hosted runner"
  ],
  "answer": 1,
  "hints": ["That is true for the original style.", null, "A GitHub-hosted Linux runner can do it."],
  "why": "Cross-platform is one of the reasons for the SDK style. An original-style project needs a Windows runner."
}
```

GitHub-hosted runners have a monthly limit of free minutes for a
private repository. A self-hosted runner does not use those minutes.

## 3. A failed build protects main

```check
{
  "tag": "Exam style",
  "q": "A pull request removes the column Name from Customer.sql. A view in the project still reads Customer.Name. The workflow runs for the pull request. What does the team see?",
  "options": [
    "A green run. The error comes at deployment",
    "A red run: dotnet build fails on the broken reference, before the change is in main",
    "Nothing. A workflow does not run for a pull request"
  ],
  "answer": 1,
  "hints": ["The build validates the references between objects.", null, "The workflow has the trigger pull_request."],
  "why": "This is continuous integration: each change is built automatically, and a broken change is found in the pull request, not in production."
}
```

> [!WARNING]
> **Exam traps**
>
> - A workflow = a **YAML** file in **`.github/workflows`**. The
>   indent is the structure.
> - **`on`** = when (triggers). **`runs-on`** = where (runner).
> - Triggers: **`push`**, **`pull_request`**, **`workflow_dispatch`**
>   (manual).
> - **`uses`** = an action. **`run`** = a command. **`with`** = the
>   inputs of an action.
> - Steps run **in order**. **Checkout first**: the runner is empty.
> - `actions/setup-dotnet` then **`dotnet build <project>.sqlproj`**.
> - SDK-style projects build on **Linux or Windows**.
> - **CI** = build and test each change. **CD** = deploy it.

Next: [Deploy from the pipeline](/learn/ci-cd-with-sql-database-projects/deploy-from-the-pipeline),
from the .dacpac on the runner to the database.

## Key takeaways

- A **workflow** tells GitHub when to run, on which machine, and
  which steps.
- For a SQL project the build pipeline is three steps: **checkout**,
  **setup .NET**, **dotnet build**.
- A failed build in a pull request stops a bad change before `main`.
