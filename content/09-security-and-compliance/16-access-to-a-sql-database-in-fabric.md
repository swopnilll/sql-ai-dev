---
title: "Access to a SQL database in Fabric: a role or a share"
lede: Fabric has no logins, so you do not start with CREATE LOGIN. There are two ways to let a person in. A workspace role is for all the items of the workspace. A share is for one database, and it can give less.
quiz:
  - q: "What are the two ways to give a person access to a SQL database in Fabric?"
    options:
      - "A login and a user"
      - "A workspace role, or a share of the database"
      - "A firewall rule and a password"
    answer: 1
    why: "A workspace role is for all the items of the workspace. A share is for one item."
  - q: "Maria has the workspace role Viewer. She runs an INSERT in the SQL database. What happens?"
    options:
      - "The row is added"
      - "The INSERT permission is denied"
    answer: 1
    why: "Viewer can connect and read. To write, the role must be Contributor or higher."
  - q: "Which workspace roles can share an item?"
    options:
      - "All four"
      - "Member and Admin"
      - "Only Admin"
    answer: 1
    why: "Viewer and Contributor cannot share. Member and Admin can."
  - q: "You share the database with Maria and you select no additional permission. What can she do?"
    options:
      - "Read all the tables"
      - "Connect to the database, and read no data"
      - "Nothing. She cannot connect"
    answer: 1
    why: "The default of a share is to connect only. She can see the schemas and can read no table."
  - q: "The database was shared with Maria. She has no workspace role. Where does she find the database?"
    options:
      - "In Workspaces"
      - "In the OneLake catalog"
    answer: 1
    why: "She cannot see the workspace. The OneLake catalog shows the items that she has access to. A link in the email of the share also works."
  - q: "Maria must read all the tables of one SQL database and must see no other item of the workspace. What do you do?"
    options:
      - "Give her the workspace role Viewer"
      - "Share the database, with 'Read all data using SQL database'"
      - "Give her the workspace role Contributor"
    answer: 1
    why: "A role is for all the items. A share is for one item, and the additional permission lets her read the data."
---

# Access to a SQL Database in Fabric: a Role or a Share

In [What is Microsoft Fabric?](/learn/security-and-compliance/what-is-microsoft-fabric)
you saw: no server, no login, only Microsoft Entra authentication.
Your SQL database is an item in the workspace `DP-800`.

Maria has a Microsoft Entra account. She signs in to Fabric.

```check
{
  "tag": "Predict",
  "q": "Nobody gave Maria access. She opens Workspaces in Fabric. Does she see the workspace DP-800?",
  "options": ["Yes. All the people of the organisation see all the workspaces", "No"],
  "answer": 1,
  "hints": ["To sign in is authentication. What says that she can use this workspace?", null],
  "why": "She is authenticated, and she is not authorized for this workspace. You are the only person with access."
}
```

## Way 1: a workspace role

**The workspace > Manage access > Add people or groups.** You select
Maria and one of four roles.

![The four workspace roles. Viewer can connect and read. Contributor can also write, with full access to the data. Member and Admin can also share the item.](sec-32-workspace-roles.svg)

```check
{
  "q": "You give Maria the role Viewer. She runs: SELECT * FROM SalesLT.Address; What happens?",
  "options": ["Permission denied", "She gets the rows"],
  "answer": 1,
  "hints": ["Look at the first row of the picture.", null],
  "why": "Viewer can connect to the database and read all its data."
}
```

```check
{
  "q": "Maria, a Viewer, runs: INSERT INTO SalesLT.Address … What happens?",
  "options": ["The row is added", "The INSERT permission is denied", "She is removed from the workspace"],
  "answer": 1,
  "hints": ["Viewer reads. Which role is the first that writes?", null, "A refused statement changes no role."],
  "why": "Viewer cannot write. For that she must be a Contributor or higher."
}
```

```check
{
  "tag": "Exam style",
  "q": "Ben must write data in the SQL database. He must not be able to share it with other people. Which role is the smallest that does this?",
  "options": ["Viewer", "Contributor", "Member", "Admin"],
  "answer": 1,
  "hints": ["Viewer cannot write.", null, "Member can share.", "Admin can share."],
  "why": "Contributor writes and cannot share. Member and Admin can share."
}
```

## The problem with a role

```check
{
  "tag": "Predict",
  "q": "The workspace DP-800 has a SQL database, a lakehouse and ten reports. Maria is a Viewer. What can she see?",
  "options": ["Only the SQL database", "All the items of the workspace", "Only the reports"],
  "answer": 1,
  "hints": ["The role is on the workspace, not on one item.", null, "The role is on the workspace, not on one type of item."],
  "why": "A workspace role is for all the items. And in the SQL database, Viewer reads all the tables. That can be too much."
}
```

## Way 2: share the database

**The database > … > Share.** You must be a Member or an Admin of the
workspace. You select Maria. Then there is a list of additional
permissions.

| Additional permission | Maria can |
|---|---|
| None selected | **Connect only. No data.** |
| Read all data using SQL database | Read all the tables with T-SQL |
| Read all data using SQL analytics endpoint | Read the data through the analytics endpoint |
| Read all data using Apache Spark | Read the data in OneLake directly |
| Build reports on the default dataset | Make reports |

```check
{
  "q": "You share the database with Maria and select no additional permission. She runs: SELECT * FROM SalesLT.Address; What happens?",
  "options": [
    "She gets the rows",
    "She is connected, and she has no access to the table",
    "She cannot connect"
  ],
  "answer": 1,
  "hints": ["Look at the first row of the table.", null, "The share itself lets her connect."],
  "why": "The default share is to connect only. She sees the schemas and no table. You saw this before: she is in, and she has no permission."
}
```

```check
{
  "tag": "Predict",
  "q": "The database was shared with Maria. She has no workspace role. She opens Workspaces. Is DP-800 there?",
  "options": ["Yes", "No. She must find the database in a different place"],
  "answer": 1,
  "hints": ["She has access to one item, not to the workspace.", null],
  "why": "She opens the OneLake catalog. It shows the items that she has access to. A link in the email of the share also opens the database."
}
```

![Two ways. A workspace role is for all the items of the workspace, the smallest role Viewer reads all the data, and Maria finds the database in Workspaces. A share is for one item only, the default is to connect with no data, and Maria finds the database in the OneLake catalog.](sec-33-role-or-share.svg)

```check
{
  "tag": "Exam style",
  "q": "Maria must read all the tables of the SQL database. She must not see the lakehouse or the reports of the workspace. What do you do?",
  "options": [
    "Give her the workspace role Viewer",
    "Share the database, and select 'Read all data using SQL database'",
    "Share the database, with no additional permission"
  ],
  "answer": 1,
  "hints": ["A Viewer sees all the items of the workspace.", null, "Then she can connect, and she can read no table."],
  "why": "A share is for one item. The additional permission gives her the data of that item."
}
```

```check
{
  "tag": "Exam style",
  "q": "You are a Contributor of the workspace. You open Share on the database. What happens?",
  "options": ["You can share it", "You cannot. Only a Member or an Admin can share"],
  "answer": 1,
  "hints": ["Look at the last column of the picture of the four roles.", null],
  "why": "Share is a permission of Member and Admin."
}
```

A share with **connect only** is the start for small permissions: Maria
is in, and you then give her a permission on one table with T-SQL. The
permissions on objects are in a later lesson.

> [!WARNING]
> **Exam traps**
>
> - Two ways: a **workspace role** or a **share**. Not a login.
> - **Viewer** reads all the data and **cannot write**.
> - **Contributor** writes and **cannot share**. **Member** and
>   **Admin** can share.
> - A share with no additional permission: **connect only, no data**.
> - Shared item, no role: find it in the **OneLake catalog**, not in
>   Workspaces.
> - "Only this database, not the other items": **share**.

Next: [GRANT, DENY, REVOKE](/learn/security-and-compliance/grant-deny-revoke), the permissions on objects.

## Key takeaways

- **Workspace role**: all the items. Viewer, Contributor, Member,
  Admin.
- **Share**: one item. The default is connect only.
- To share, you must be a **Member** or an **Admin**.
- A person with a share and no role uses the **OneLake catalog**.
