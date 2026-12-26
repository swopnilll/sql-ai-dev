---
title: "Source control for a database project"
lede: The project is a folder of files on your computer. Source control keeps the history of those files and lets a team work on them together. This lesson has the Git words that the exam uses, commit, push, fetch and pull, and what belongs in the repository of a SQL project.
quiz:
  - q: "You ran git commit. Can your team see the change on GitHub?"
    options:
      - "Yes"
      - "No. The commit is in your local repository. You must push"
      - "Only after a build"
    answer: 1
    why: "commit = local. push = sends the commits to the remote."
  - q: "What is the difference between git fetch and git pull?"
    options:
      - "No difference"
      - "fetch downloads the new commits and does not change your files. pull also merges them in to your files"
      - "fetch sends, pull receives"
    answer: 1
    why: "pull = fetch + merge."
  - q: "Which command puts a change in the list for the next commit?"
    options:
      - "git add"
      - "git push"
      - "git init"
    answer: 0
    why: "git add stages the change. git commit then saves the staged changes."
  - q: "Which of these must NOT be in the repository of a SQL database project?"
    options:
      - "The .sqlproj file"
      - "The folder bin with the .dacpac"
      - "The post-deployment script"
    answer: 1
    why: "The .dacpac is the output of the build. The pipeline makes it again from the source."
  - q: "Git is a distributed version control system. What does 'distributed' mean?"
    options:
      - "The files are in many Azure regions"
      - "Each person has a full copy of the repository with its history"
      - "It needs a connection for each commit"
    answer: 1
    why: "You can commit with no connection. The remote (GitHub) is the copy that the team shares."
  - q: "Only persons that you select must see a repository on GitHub. Which type?"
    options:
      - "Public"
      - "Private"
    answer: 1
    why: "Public: all can see it. Private: you select who can."
---

# Source Control for a Database Project

> **CI/CD**: continuous integration and continuous deployment. Each
> change is built, tested and deployed automatically. It starts with
> **source control**: the place where each change arrives.

## 1. What Git gives you

**Git** is a **distributed version control system**.

- **Version control**: it keeps the history of each file. Who changed
  what, when, and why (the message).
- **Distributed**: each person has a full copy of the repository. You
  can commit with no connection.
- You can go back to an earlier version, and many people can work on
  one project.

**GitHub** is a place for the **remote** copy that the team shares. A
repository there is **public** (all can see it) or **private** (you
select who can).

## 2. Four places, four commands

```check
{
  "tag": "Predict",
  "q": "You change TableTest.sql and you commit. Your computer has no network at that moment. Does the commit work?",
  "options": [
    "No. A commit needs GitHub",
    "Yes. The commit goes in the local repository on your computer",
    "Yes, and GitHub gets it later automatically"
  ],
  "answer": 1,
  "hints": ["Git is distributed. Where is the history?", null, "Nothing goes to GitHub until you push."],
  "why": "A commit is local. To send it to the team is a second step: push."
}
```

![The working folder has your changes. git add puts a change in the staging area. git commit saves the staged changes in the local repository. git push sends the commits to the remote repository on GitHub. git fetch downloads the new commits and does not change your files. git pull is fetch plus a merge in to your files.](cicd-11-git-flow.svg)

```bash
git config --global user.name  "Your Name"      # who makes the commits
git config --global user.email "you@example.com"

git init                        # make a repository in this folder
git add .                       # stage all the changes
git commit -m "Add TableTest"   # save them in the local repository
git push                        # send the commits to the remote
```

```check
{
  "tag": "Exam style",
  "q": "A developer added a column in Customer.sql and ran git add and git commit. The pipeline on GitHub did not start, and a colleague does not see the change. What is missing?",
  "options": [
    "git init",
    "git push",
    "git fetch"
  ],
  "answer": 1,
  "hints": ["The repository is there. The commit worked.", null, "fetch downloads from the remote. The change must go the other way."],
  "why": "The commit is only in the local repository. A pipeline starts from a change in the remote repository, so you must push."
}
```

```check
{
  "tag": "Exam style",
  "q": "A colleague pushed changes. You want to see what is new on the remote, but your working files must not change yet. Which command?",
  "options": [
    "git pull",
    "git fetch",
    "git push"
  ],
  "answer": 1,
  "hints": ["pull also merges the changes in to your files.", null, "push sends your commits."],
  "why": "fetch only downloads the new commits. You examine them, and then you merge or pull."
}
```

## 3. What goes in the repository

![Commit the source: the .sqlproj file, the .sql files of the objects, the post-deployment script with the reference data, and the publish profile with no password. Do not commit the folders bin and obj with the .dacpac, or passwords. The file .gitignore lists what Git must not track.](cicd-12-what-to-commit.svg)

```check
{
  "tag": "Exam style",
  "q": "A team commits the file bin/Debug/dp-800.dacpac with each change, and the pipeline deploys that file. Why is this a problem?",
  "options": [
    "A .dacpac cannot be deployed",
    "The .dacpac can be older than the source. The pipeline must build it from the source of the commit",
    "Git cannot keep binary files"
  ],
  "answer": 1,
  "hints": ["It can. That is its purpose.", null, "Git can keep them. It is not a good use."],
  "why": "A developer can forget to build before the commit. Then the deployed schema is not the schema in the .sql files. Source in the repository, build in the pipeline."
}
```

```check
{
  "tag": "Exam style",
  "q": "A publish profile with the password of the server admin was committed and pushed yesterday. Today a developer removes the password from the file and commits again. Is the password safe now?",
  "options": [
    "Yes. The file does not have it",
    "No. The old version of the file is in the history. Change the password",
    "Yes, if the repository is private"
  ],
  "answer": 1,
  "hints": ["Git keeps each earlier version.", null, "All persons with access to the repository can read the history."],
  "why": "Version control keeps the history. A secret that was pushed is exposed: change it, and keep secrets out of the repository."
}
```

> [!WARNING]
> **Exam traps**
>
> - **commit** = local. **push** = to the remote. A pipeline sees only
>   what was pushed.
> - **fetch** = download, change nothing. **pull** = fetch + merge.
> - **add** = stage. Only staged changes go in the commit.
> - Git is **distributed**: each person has the full history.
> - In the repository: `.sqlproj`, `.sql` files, pre- and
>   post-deployment scripts, publish profile **with no secret**.
> - Not in the repository: **`bin/`**, **`obj/`**, the **`.dacpac`**,
>   **passwords**. Use **`.gitignore`**.
> - A secret that was pushed stays in the **history**.

Next: [Branches, pull requests and merge conflicts](/learn/ci-cd-with-sql-database-projects/branches-and-pull-requests).

## Key takeaways

- **Source control** keeps who, what, when and why for each change.
- The path of a change: working folder → **add** → **commit** →
  **push**.
- The repository has the **source**. The pipeline makes the
  **`.dacpac`**.
- No secrets in the repository.
