---
title: "Approvals and code owners"
lede: The ruleset says that a pull request is necessary. Now the detail. How many persons must approve, what happens to an approval when the code changes, and how the correct person becomes a reviewer automatically. The exam gives a problem with a review and asks for the option.
quiz:
  - q: "A pull request was approved. Then the author pushed a new commit to it. The old approval must not count. Which option?"
    options:
      - "Required approvals"
      - "Dismiss stale pull request approvals when new commits are pushed"
      - "Require conversation resolution before merging"
    answer: 1
    why: "Stale = old. A new commit removes the approvals, so the new code needs a new review."
  - q: "What is the name of the file that sets code owners?"
    options:
      - "CODEOWNERS"
      - "owners.yml"
      - ".gitignore"
    answer: 0
    why: "CODEOWNERS, with no extension, in .github/, the root, or docs/."
  - q: "In a CODEOWNERS file, two patterns match the changed file. Which line decides the owner?"
    options:
      - "The first line that matches"
      - "The last line that matches"
      - "The two lines together"
    answer: 1
    why: "The last match has priority. Put general patterns first, specific patterns last."
  - q: "A line has two owners. How many of them must approve?"
    options:
      - "One"
      - "The two"
    answer: 0
    why: "The approval of one of the owners is sufficient."
  - q: "A CODEOWNERS file adds the DBA team as a reviewer. Can the pull request still merge with no approval of the DBA team?"
    options:
      - "No, never"
      - "Yes, unless the ruleset has 'Require review from Code Owners'"
    answer: 1
    why: "The file only requests the review. The ruleset option makes the approval mandatory."
  - q: "What can a reviewer do on a pull request?"
    options:
      - "Comment, approve, or request changes"
      - "Only approve"
      - "Change the ruleset"
    answer: 0
    why: "Three answers of a review: comment, approve, request changes."
---

# Approvals and Code Owners

## 1. The options of "Require a pull request before merging"

A **reviewer** is a person who reads the change of a pull request and
gives one of three answers: **comment**, **approve**, or **request
changes**.

```check
{
  "tag": "Predict",
  "q": "The rule needs 1 approval. A reviewer approves a pull request that adds one column. Then the author pushes a second commit that drops a table, and merges. Did a person review the DROP TABLE?",
  "options": [
    "Yes. The pull request was approved",
    "No. The approval was for the code before the second commit",
    "Yes. GitHub asks again automatically"
  ],
  "answer": 1,
  "hints": ["When was it approved, and when was the DROP added?", null, "Not by default. That needs an option."],
  "why": "An approval stays when new commits arrive, unless you turn on 'Dismiss stale pull request approvals when new commits are pushed'."
}
```

![Five options and the problem that each one stops. Required approvals: a merge that nobody reviewed. Dismiss stale approvals when new commits are pushed: code changed after the approval. Require review from Code Owners: an approval by a person who does not know that code. Require approval of the most recent reviewable push: a person approves their own last change. Require conversation resolution before merging: a merge with open questions.](cicd-23-pr-approval-options.svg)

```check
{
  "tag": "Exam style",
  "q": "Each schema change must be approved by two persons. If the author changes the code after the approvals, the approvals must be given again. Which TWO options?",
  "options": [
    "Required approvals: 2",
    "Dismiss stale pull request approvals when new commits are pushed",
    "Require conversation resolution before merging",
    "Require linear history"
  ],
  "answer": [0, 1],
  "hints": [null, null, "That is about review comments, not about the number or the age of approvals.", "That is about merge commits."],
  "why": "The number of persons: Required approvals. Approvals that go away after a change: Dismiss stale approvals."
}
```

```check
{
  "tag": "Exam style",
  "q": "A reviewer asked 'Does this DROP COLUMN lose data?' in a comment. Nobody answered, a different reviewer approved, and the change was merged. Which option stops this?",
  "options": [
    "Require conversation resolution before merging",
    "Required approvals: 1",
    "Block force pushes"
  ],
  "answer": 0,
  "hints": [null, "There was one approval. The problem is the open question.", "That is about the history of the branch."],
  "why": "With this option, each review conversation must be marked as resolved before the merge button works."
}
```

```check
{
  "tag": "Exam style",
  "q": "Developer A opens a pull request. Developer B pushes the last commit to it, and then B approves the pull request. The team wants that the last change is always approved by a person who did not push it. Which option?",
  "options": [
    "Dismiss stale pull request approvals",
    "Require approval of the most recent reviewable push",
    "Require signed commits"
  ],
  "answer": 1,
  "hints": ["That removes old approvals. B approved after the push, so the approval is not old.", null, "A signature proves the author. It is not a second person."],
  "why": "The most recent push must be approved by someone other than the person who pushed it."
}
```

## 2. Code owners

Who must review a change of a `.sql` file? Not a person that the
author selects. The **CODEOWNERS** file says who owns which files,
and GitHub adds the owners as reviewers **automatically**.

![Each line has a pattern and then the owners. All files: dev-team. All .sql files: dba-team. The folder .github/workflows: devops-team. The CODEOWNERS file itself: two named persons. A pull request changes dbo/Tables/Customer.sql, which matches line 1 and line 2. The last match decides, so dba-team is added as a reviewer automatically.](cicd-24-codeowners.svg)

```text
# .github/CODEOWNERS
*                      @contoso/dev-team
*.sql                  @contoso/dba-team
/.github/workflows/    @contoso/devops-team
/.github/CODEOWNERS    @maria @ben
```

| Pattern | Matches |
|---|---|
| `*` | All files |
| `*.sql` | All `.sql` files, in all folders |
| `/docs/` | All in the folder `docs` at the root, **with** its subfolders |
| `docs/*` | The files directly in a folder `docs`, **not** in its subfolders |

```check
{
  "tag": "Exam style",
  "q": "Use the file above. A pull request changes only .github/workflows/build.yml. Who is added as a reviewer?",
  "options": [
    "@contoso/dev-team, because * matches all files",
    "@contoso/devops-team, because it is the last line that matches",
    "The two teams"
  ],
  "answer": 1,
  "hints": ["* matches, but it is not the last match.", null, "Only one line decides."],
  "why": "The file matches line 1 and line 3. The last match has priority: devops-team."
}
```

```check
{
  "tag": "Exam style",
  "q": "A team writes the CODEOWNERS file in this order: line 1 is *.sql @contoso/dba-team, line 2 is * @contoso/dev-team. A pull request changes Customer.sql. Who is the owner?",
  "options": [
    "@contoso/dba-team",
    "@contoso/dev-team",
    "Nobody"
  ],
  "answer": 1,
  "hints": ["It matches line 1, but is that the last match?", null, "Two lines match."],
  "why": "* is the last line that matches, so it wins and the DBA team is never asked. Put the general pattern first and the specific pattern last."
}
```

```check
{
  "tag": "Exam style",
  "q": "The CODEOWNERS file adds the DBA team as a reviewer of each .sql change. A pull request with a .sql change was merged with the approval of a different developer only. What is missing?",
  "options": [
    "The file must be in the folder docs",
    "The ruleset option 'Require review from Code Owners'",
    "The DBA team must be in the bypass list"
  ],
  "answer": 1,
  "hints": ["The file worked: the team was added as a reviewer.", null, "The bypass list exempts from rules. It is the opposite."],
  "why": "CODEOWNERS requests a review. Only the ruleset option makes the approval of an owner mandatory."
}
```

## 3. Who can do what

The pipeline and the persons need permissions, and only the
permissions for their task.

| Who | Can |
|---|---|
| Organization **owner** | Manage all the organization |
| Organization **member** | What their repository role permits. With **write** access: push a branch and open a pull request |
| Role **CI/CD admin** | Manage Actions policies, secrets, variables and runners |
| The **pipeline** | Connect to the database with an identity (for example a managed identity) that has only the permissions to deploy |

> [!WARNING]
> **Exam traps**
>
> - Reviewer: **comment**, **approve**, **request changes**.
> - Code changed after the approval → **Dismiss stale pull request
>   approvals when new commits are pushed**.
> - Open review comments → **Require conversation resolution before
>   merging**.
> - A person approves their own last push → **Require approval of the
>   most recent reviewable push**.
> - **CODEOWNERS**: no extension. In **`.github/`**, the **root**, or
>   **`docs/`** (first found in that order).
> - Line = **pattern + owners**. Owner = `@user`, `@org/team`, or an
>   email.
> - The **last** line that matches decides.
> - Many owners on a line: **one** approval is sufficient.
> - CODEOWNERS **requests** a review. **Require review from Code
>   Owners** makes it **mandatory**.
> - Give the CODEOWNERS file an owner.

## Key takeaways

- The pull request rule has options for the **number**, the **age**
  and the **source** of approvals.
- **CODEOWNERS** adds the correct reviewers automatically, from the
  files that changed.
- Order in the file: general first, specific last.
- A request is not a control. The **ruleset** makes it mandatory.
