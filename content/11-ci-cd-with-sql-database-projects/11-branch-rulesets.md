---
title: "Branch rulesets: controls on the pipeline"
lede: A pull request is the gate to main, and a workflow builds each change. But nothing stops a person who pushes directly to main. A branch ruleset makes the controls mandatory. The exam gives a need and asks for the rule.
quiz:
  - q: "You made a ruleset with the rule 'Require a pull request before merging' for main, and left the other settings at the default. A developer pushes directly to main, and it works. Why?"
    options:
      - "The developer is an administrator"
      - "The enforcement status is Disabled by default"
      - "Rulesets are only for dev branches"
    answer: 1
    why: "A new ruleset is Disabled. Change the enforcement status to Active."
  - q: "Which branches does the pattern dev* target?"
    options:
      - "dev, dev2, develop, dev/login"
      - "dev, dev2, develop, but not dev/login"
      - "Only dev"
    answer: 1
    why: "One * matches all characters but not a slash."
  - q: "The build workflow must be green before a change can merge in to main. Which rule?"
    options:
      - "Require status checks to pass"
      - "Require signed commits"
      - "Block force pushes"
    answer: 0
    why: "The workflow run is a status check."
  - q: "Which rule stops merge commits on the branch?"
    options:
      - "Require linear history"
      - "Restrict deletions"
      - "Require deployments to succeed"
    answer: 0
    why: "Linear history: the merge must be a squash or a rebase."
  - q: "The release manager must be able to push an urgent fix to main with no pull request. All other persons must use a pull request. What do you configure?"
    options:
      - "Set the ruleset to Disabled"
      - "Add the release manager role to the bypass list"
      - "Remove main from the target branches"
    answer: 1
    why: "The bypass list is the list of exceptions. The rules stay active for all others."
  - q: "Where do you make a branch ruleset?"
    options:
      - "In the settings of the repository: Rules › Rulesets"
      - "In the workflow file"
      - "In the .sqlproj file"
    answer: 0
    why: "Repository settings, Rules › Rulesets (or Branches › Add branch ruleset)."
---

# Branch Rulesets: Controls on the Pipeline

## 1. Why a ruleset

```check
{
  "tag": "Predict",
  "q": "The team agreed: all changes go to main through a pull request, and the build must be green. There is no ruleset. A developer in a hurry runs git push directly to main with a broken view. What stops the push?",
  "options": [
    "The workflow. It refuses the push",
    "Nothing. The workflow runs after the push and shows red, but the commit is in main",
    "Git refuses a push to main"
  ],
  "answer": 1,
  "hints": ["A workflow starts because of the push. It cannot go back in time.", null, "Git has no such rule."],
  "why": "An agreement is not a control. A ruleset makes GitHub refuse the push, so the rule does not depend on what a person remembers."
}
```

> **Branch ruleset**: a set of rules that GitHub enforces on one or
> more branches. You make it in the settings of the **repository**:
> **Rules › Rulesets**.

## 2. The four parts

![Enforcement status: Disabled by default, or Active. Bypass list: roles, teams and apps for which the rules do not apply. Target branches: the default branch, all branches, or a pattern. Rules: the controls. In a pattern, one star matches all characters but not a slash: dev* matches dev, dev2 and develop but not dev/login. prod/* matches prod/eu but not prod/eu/west.](cicd-21-ruleset-parts.svg)

```check
{
  "tag": "Exam style",
  "q": "A ruleset has the correct rules and targets the default branch. Direct pushes to main still work for all developers. The bypass list is empty. What is the most probable cause?",
  "options": [
    "The ruleset is for the wrong repository",
    "The enforcement status is Disabled",
    "main is not the default branch"
  ],
  "answer": 1,
  "hints": ["The scenario says it is for this repository.", null, "It is, in this repository."],
  "why": "Disabled is the default for a new ruleset. It must be Active to be enforced."
}
```

```check
{
  "tag": "Exam style",
  "q": "A ruleset must protect the release branches: release/1.0, release/2.0. It must not apply to release/2.0/hotfix. Which target pattern?",
  "options": [
    "release*",
    "release/*",
    "release/**"
  ],
  "answer": 1,
  "hints": ["That matches release and release2, but one * does not go through the slash.", null, "Two stars also match the slashes, so release/2.0/hotfix is included."],
  "why": "release/* = release, a slash, then characters with no more slashes."
}
```

A branch can be the target of more than one ruleset. Then **all** the
rules apply together, and the most restrictive one decides.

## 3. The rules

![A second person must approve: Require a pull request before merging. The build and tests must be green: Require status checks to pass. Nobody can rewrite the history: Block force pushes. Nobody can delete the branch or push directly: Restrict deletions and Restrict updates. No merge commits: Require linear history. The change must deploy to staging first: Require deployments to succeed. Each commit must prove who made it: Require signed commits. A security scan must find no problem: Require code scanning results.](cicd-22-branch-rules.svg)

```check
{
  "tag": "Exam style",
  "q": "A change of the database schema must not arrive in main unless (1) a second person approved it and (2) the workflow that builds the SQL project is successful. Which TWO rules?",
  "options": [
    "Require a pull request before merging",
    "Require status checks to pass",
    "Require signed commits",
    "Require linear history"
  ],
  "answer": [0, 1],
  "hints": [null, null, "A signature proves who made a commit. It is not an approval.", "That is about the form of the history."],
  "why": "Approval by a person = pull request. A green workflow = status check. These two are the usual controls on a database pipeline."
}
```

```check
{
  "tag": "Exam style",
  "q": "A schema change must be deployed successfully to the staging database before it can merge in to main. Which rule?",
  "options": [
    "Require status checks to pass",
    "Require deployments to succeed, with the environment staging",
    "Restrict updates"
  ],
  "answer": 1,
  "hints": ["A status check tells that a workflow passed. The need here names a deployment to an environment.", null, "That stops direct pushes."],
  "why": "Key words 'deployed to staging before merging': Require deployments to succeed, and you select the environment."
}
```

```check
{
  "tag": "Exam style",
  "q": "A developer ran git push --force and removed three commits of colleagues from main. Which rule prevents this?",
  "options": [
    "Block force pushes",
    "Require signed commits",
    "Require deployments to succeed"
  ],
  "answer": 0,
  "hints": [null, "The developer can sign a force push.", "That is about deployments."],
  "why": "A force push replaces the history of the branch. The rule refuses it."
}
```

Two options of **Require status checks to pass**:

- **Require branches to be up to date before merging**: the branch
  must have the newest commits of the target, so the check ran on the
  code that will really be in `main`.
- **Do not require status checks on creation**: a new branch can be
  made with no check.

On a private repository of a free account, a ruleset is not enforced.
It needs a paid plan (GitHub Team) or a public repository.

> [!WARNING]
> **Exam traps**
>
> - Ruleset: **repository** settings, **Rules › Rulesets**.
> - Enforcement status is **Disabled by default**. Set **Active**.
> - **Bypass list** = the exceptions. Not "disable the ruleset".
> - Targets: default branch, all branches, or a pattern. One **`*`**
>   does **not** match a **`/`**.
> - A person must approve → **Require a pull request before merging**.
> - Build and tests green → **Require status checks to pass**.
> - Deployed to staging first → **Require deployments to succeed**.
> - No merge commits → **Require linear history** (squash or rebase).
> - History cannot be replaced → **Block force pushes**.
> - Prove the author → **Require signed commits**.

Next: [Approvals and code owners](/learn/ci-cd-with-sql-database-projects/approvals-and-code-owners),
the detail of the pull request rule.

## Key takeaways

- A **ruleset** changes an agreement in to a control that GitHub
  enforces.
- Four parts: **status**, **bypass list**, **targets**, **rules**.
- The two usual controls for a database pipeline: **pull request**
  and **status checks**.
- A new ruleset does nothing until it is **Active**.
