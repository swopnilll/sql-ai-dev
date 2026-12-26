---
title: "Branches, pull requests and merge conflicts"
lede: The branch main has the code that goes to production. If each person commits directly to it, one bad change breaks the deployment for all. This lesson shows the branch, the pull request that brings a change to main, and what to do when two changes conflict.
quiz:
  - q: "Why do you make a branch for a change?"
    options:
      - "A branch is faster to build"
      - "The change is separate from main until it is reviewed and merged"
      - "Git needs one branch for each file"
    answer: 1
    why: "main stays good. The change comes in through a pull request."
  - q: "What is a pull request?"
    options:
      - "A command that downloads the remote repository"
      - "A request to merge the commits of one branch in to a different branch, with review and checks"
      - "A request for access to a repository"
    answer: 1
    why: "Do not mix it with git pull. A pull request is the review step before a merge."
  - q: "When does a merge conflict occur?"
    options:
      - "Two branches changed different files"
      - "Two branches changed the same lines of the same file"
      - "The branch has more than 10 commits"
    answer: 1
    why: "Different places merge automatically. The same lines need a person to select."
  - q: "What do the markers <<<<<<<, ======= and >>>>>>> show in a file?"
    options:
      - "A syntax error of T-SQL"
      - "The two versions of the lines that conflict"
      - "Lines that Git ignores"
    answer: 1
    why: "The first block is one version, the second block is the other, with ======= between them."
  - q: "You resolved a conflict in the editor. What must you do before the pull request can merge?"
    options:
      - "Nothing"
      - "Remove the markers and commit the resolved file"
      - "Delete the branch"
    answer: 1
    why: "The resolution is a new commit. Then the pull request has no conflict."
  - q: "dev is '1 commit ahead of main'. What does it mean?"
    options:
      - "dev has one commit that main does not have"
      - "main has one commit that dev does not have"
      - "dev was made one day before main"
    answer: 0
    why: "Ahead = commits that the other branch does not have. Behind is the opposite."
---

# Branches, Pull Requests and Merge Conflicts

## 1. A branch

> **Branch**: a separate line of commits. The default branch is
> **`main`**. A new branch starts as a copy of the branch that you
> made it from.

```check
{
  "tag": "Predict",
  "q": "You make the branch dev from main. On dev, you add the column IsCurrent to TableTest.sql and you commit. A colleague opens TableTest.sql on main. Does the colleague see IsCurrent?",
  "options": [
    "Yes. A commit is for the repository",
    "No. The commit is on dev. main did not change",
    "Yes, after a git fetch"
  ],
  "answer": 1,
  "hints": ["A commit is for one branch.", null, "fetch downloads commits. It does not move a commit from dev to main."],
  "why": "That is the purpose of a branch: your work does not change main until someone decides that it can."
}
```

![main has the code that is deployed. You make the branch dev from main and commit on dev, so dev is two commits ahead of main. Then you open a pull request from dev to main: persons review and checks run. When it is approved, it is merged and main gets the two commits.](cicd-13-branch-pr.svg)

## 2. A pull request

> **Pull request**: a request to merge the commits of one branch
> (here `dev`) in to a different branch (here `main`). It shows the
> changes, lets other persons review them, and runs automatic checks.

It is **not** `git pull`. `git pull` downloads commits to your
computer. A pull request is a review step on GitHub.

```check
{
  "tag": "Exam style",
  "q": "A team wants this rule: no change of the database schema arrives in main unless a second person has seen it and the project builds. Which practice gives this?",
  "options": [
    "Each developer commits directly to main and tells the team",
    "Changes are made on a branch and merged with a pull request that needs a review and a successful build",
    "Each developer keeps a copy of main on their computer"
  ],
  "answer": 1,
  "hints": ["Then the change is in main before a person saw it.", null, "That does not control what arrives in main."],
  "why": "The pull request is the gate. It is the place where you put the controls: who must approve, and which checks must pass."
}
```

## 3. A merge conflict

```check
{
  "tag": "Predict",
  "q": "On dev, a developer adds the column DateEntry after IsCurrent in TableTest.sql. On main, at the same line, a different developer adds DateStart. You open a pull request dev → main. Can Git merge it automatically?",
  "options": [
    "Yes. It keeps the newest change",
    "No. The two changed the same lines, and Git cannot know which one is correct",
    "Yes. It always keeps the two"
  ],
  "answer": 1,
  "hints": ["Git does not select by time. It could delete correct work.", null, "The two can be opposite. Git does not guess."],
  "why": "This is a merge conflict. GitHub shows 'This branch has conflicts that must be resolved', and a person must select."
}
```

![On dev the line DateEntry was added, on main the line DateStart was added at the same place. Git writes the two versions in the file with markers: less-than signs and dev, the version of dev, equals signs, the version of main, greater-than signs and main. To resolve: accept current change, accept incoming change, accept both changes, or edit by hand. Then remove the markers and commit.](cicd-14-merge-conflict.svg)

```check
{
  "tag": "Exam style",
  "q": "In the conflict of the picture, the table must have the two columns, DateEntry and DateStart. What do you select?",
  "options": [
    "Accept current change",
    "Accept incoming change",
    "Accept both changes"
  ],
  "answer": 2,
  "hints": ["That keeps only the first block.", "That keeps only the second block.", null],
  "why": "Both keeps the two blocks. Then read the result: it must be valid T-SQL (the commas), and the markers must be gone."
}
```

```check
{
  "tag": "Exam style",
  "q": "A developer resolves a conflict by hand but leaves the line ======= in Customer.sql, and commits. The pull request has a check that builds the SQL project. What happens?",
  "options": [
    "The merge is successful and the table is deployed",
    "The build fails, because the file is not valid T-SQL. The check stops the merge",
    "Git removes the marker automatically"
  ],
  "answer": 1,
  "hints": ["Not if the pull request needs a successful build.", null, "Git does not change the text of a commit."],
  "why": "A marker is only text in the file. The build of the project finds it. This is why a pull request has a build check."
}
```

```check
{
  "q": "Developer A changes Customer.sql on a branch. Developer B changes Orders.sql on a different branch. The two open pull requests to main. Is there a merge conflict?",
  "options": [
    "Yes. Two pull requests at the same time always conflict",
    "No. Different files merge automatically",
    "Yes. The two are .sql files"
  ],
  "answer": 1,
  "hints": ["A conflict is about lines, not about time.", null, "The type of file is not important."],
  "why": "A conflict needs the same lines of the same file. A project with one file for each object has few conflicts."
}
```

> [!WARNING]
> **Exam traps**
>
> - Work on a **branch**. `main` changes only through a **pull
>   request**.
> - **Pull request** ≠ `git pull`. It is a request to **merge**, with
>   review and checks.
> - **Ahead** = commits that the other branch does not have.
> - **Merge conflict** = the **same lines** of the same file changed
>   on the two branches.
> - Markers: `<<<<<<<` first version, `=======`, second version,
>   `>>>>>>>`.
> - Resolve: **current**, **incoming**, **both**, or **edit by hand**.
>   Then **commit**.
> - After a resolution the file must still be valid T-SQL. The build
>   check of the pull request finds an error.

Next: [A pipeline with GitHub Actions](/learn/ci-cd-with-sql-database-projects/deployment-pipeline),
the machine that builds each change.

## Key takeaways

- A **branch** keeps a change away from `main`.
- A **pull request** is the gate to `main`: review and checks, then
  merge.
- A **conflict** is for the same lines only. A person selects, then
  commits.
- One file for each object makes conflicts rare.
