---
title: "Microsoft Entra authentication: the database never gets your password"
lede: With Microsoft Entra authentication you sign in to Microsoft Entra ID, not to the database. The database gets a token. This lesson shows the token on its way, and why this method is the recommended one.
quiz:
  - q: "With Microsoft Entra authentication, what does the database get from you?"
    options:
      - Your password
      - A token from Microsoft Entra ID
      - Your user name only
    answer: 1
    why: You prove who you are to Microsoft Entra ID. It gives a token, and the database trusts the token.
  - q: "Why did the query editor in the Azure portal not ask for a password?"
    options:
      - You were already signed in to Azure, and that identity was used
      - The query editor has no security
      - It used the password of the server admin
    answer: 0
    why: You gave your credentials when you signed in to Azure. The same identity is used for the database.
  - q: "Which is possible with Microsoft Entra authentication and not with SQL authentication?"
    options:
      - Multi-factor authentication (MFA)
      - A connection with TLS
      - A user in a database
    answer: 0
    why: MFA, for example a prompt in a mobile app or a text message, is a feature of Microsoft Entra ID.
  - q: "Twenty analysts need the same access to a database. What is the recommended way?"
    options:
      - Twenty logins with twenty passwords
      - One Microsoft Entra group, with access given to the group
      - One shared login for all of them
    answer: 1
    why: Give permissions to a group, not to each person. To add a person, you add them to the group.
  - q: "What does conditional access do?"
    options:
      - It sets more conditions that must be true before access is given
      - It encrypts a column
      - It hides rows from some users
    answer: 0
    why: For example, a sign-in is accepted only from a managed device, or only with MFA.
  - q: "An employee leaves the organisation. With Microsoft Entra authentication, how do you remove their access to all the databases?"
    options:
      - Change the password on each server
      - Disable the one account in Microsoft Entra ID
      - Delete each database
    answer: 1
    why: The identity is in one central place. Without it, no new token is given.
---

# Microsoft Entra Authentication: the Database Never Gets Your Password

In [SQL authentication](/learn/security-and-compliance/sql-authentication)
the database server keeps the password and checks it. Microsoft Entra
authentication moves that work **out of the database**.

```check
{
  "tag": "Predict",
  "q": "A different service checks your password. Then it tells the database who you are. What secret must the database keep about you?",
  "options": ["A hash of your password", "None", "A copy of your phone number"],
  "answer": 1,
  "hints": ["The database does not check the password. So why would it keep one?", null, "The second check is also done by the other service."],
  "why": "The database checks nothing secret. It only has to trust the message from the other service. That message is a token."
}
```

## The idea

A hotel. You show your passport at the reception desk, one time. You
get a key card. The door of your room reads the card. It never sees
your passport.

| Hotel | Azure |
|---|---|
| The reception desk | Microsoft Entra ID |
| Your passport | Your credentials |
| The key card | A **token** |
| The door of the room | The database |

![Two panels. SQL authentication: you send a name and a password to the database server, and the server keeps the password as a hash. Microsoft Entra authentication: you sign in to Microsoft Entra ID, get a token, and send the token to the database. The database never gets the password.](sec-9-who-keeps-the-password.svg)

> **Token**: a small signed message from Microsoft Entra ID that says
> who you are. It is good for a short time.

## The token on its way

Play it. Then answer.

```flow
{
  "title": "A sign-in with Microsoft Entra authentication",
  "actors": [
    { "id": "you", "label": "You", "icon": "user" },
    { "id": "entra", "label": "Microsoft Entra ID", "icon": "cloud" },
    { "id": "db", "label": "Database", "icon": "database" }
  ],
  "steps": [
    {
      "title": "You sign in to Microsoft Entra ID",
      "text": "With your password, and a second check if your organisation requires it.",
      "from": "you", "to": "entra", "label": "sign in + MFA",
      "status": { "entra": { "text": "Checks who you are", "tone": "info" } }
    },
    {
      "title": "Microsoft Entra ID gives a token",
      "text": "The token says who you are. It is signed, and it is good for a short time.",
      "from": "entra", "to": "you", "label": "token",
      "status": { "you": { "text": "Has a token", "tone": "ok" }, "entra": { "text": "Identity confirmed", "tone": "ok" } }
    },
    {
      "title": "Your tool sends the token to the database",
      "text": "No password goes to the database.",
      "from": "you", "to": "db", "label": "token",
      "status": { "db": { "text": "Checks the signature", "tone": "info" } }
    },
    {
      "title": "The database trusts the token",
      "text": "It finds the database user for that identity. Authentication is done. Authorization starts.",
      "focus": "db",
      "status": { "db": { "text": "Connected as you", "tone": "ok" } }
    }
  ]
}
```

```check
{
  "q": "In the flow, who saw your password?",
  "options": ["Microsoft Entra ID and the database", "Only Microsoft Entra ID", "Only the database"],
  "answer": 1,
  "hints": ["Look at the third step again. What goes to the database?", null, "The database gets a token. Who gave the token?"],
  "why": "The password goes only to Microsoft Entra ID. A person who steals a copy of the database finds no password in it."
}
```

```check
{
  "q": "A person copies your token from a log file and tries it three days later. Does it work?",
  "options": ["Yes. A token is the same as a password", "No. A token is good for a short time"],
  "answer": 1,
  "hints": ["That is the difference. A password is good until you change it. And a token?", null],
  "why": "A token has an end time. That is one reason why a token is safer than a password in a file."
}
```

## What Microsoft Entra ID adds

![Microsoft Entra ID in the centre, with six things that it adds: groups, multi-factor authentication, conditional access, one central place, managed identities and Azure Policy.](sec-14-what-entra-adds.svg)

> **Multi-factor authentication (MFA)**: a sign-in that needs two
> different proofs. Something you know (a password) and something you
> have (your phone).
>
> **Conditional access**: more conditions that must be true before a
> sign-in is accepted. For example: only from a managed device.

```check
{
  "tag": "Exam style",
  "q": "A bank has two rules. (1) Each sign-in needs a second proof from a phone. (2) A sign-in is accepted only from a laptop that the bank manages. Which two features do this?",
  "options": ["Groups", "Multi-factor authentication", "Conditional access", "Azure Policy"],
  "answer": [1, 2],
  "why": "The second proof is MFA. A condition on the sign-in, such as the device or the location, is conditional access. Azure Policy is about the configuration of resources, not about one sign-in."
}
```

```check
{
  "tag": "Exam style",
  "q": "A rule for the full subscription: 'Each SQL server must have Entra-only authentication. A server that does not is reported.' Which feature does this?",
  "options": ["Conditional access", "Azure Policy", "Multi-factor authentication"],
  "answer": 1,
  "hints": ["Conditional access is a rule about a sign-in of a person. This is a rule about how a resource is configured.", null, "MFA is a second proof at a sign-in."],
  "why": "Azure Policy sets rules for the configuration of Azure resources, on all the servers at the same time."
}
```

## Groups

```check
{
  "tag": "Predict",
  "q": "Twenty analysts need the same access to dp-800. A new analyst starts each month. Which is the least work for the database?",
  "options": [
    "Twenty users, and a new CREATE USER each month",
    "One shared account. All of them use the same password",
    "One user for a group. A new analyst is added to the group"
  ],
  "answer": 2,
  "hints": ["It works, but it is work each month, in each database.", "Then you cannot see who did what, and the password is with twenty people.", null],
  "why": "With a group, the database has one user and one set of permissions. The list of members is in Microsoft Entra ID."
}
```

![Three analysts are members of the group Sales Analysts in Microsoft Entra ID. The database has one user for the group. A new analyst is added to the group, and nothing changes in the database.](sec-18-groups.svg)

```check
{
  "q": "Dana is added to the group Sales Analysts in Microsoft Entra ID. Which T-SQL statement must you run in dp-800?",
  "options": ["CREATE USER [dana@contoso.com] FROM EXTERNAL PROVIDER;", "GRANT SELECT TO [dana@contoso.com];", "None"],
  "answer": 2,
  "hints": ["The database already has a user for the group. Dana is a member of the group.", "The permissions were given to the group.", null],
  "why": "The group is the user in the database. Dana gets the access of the group with her next token."
}
```

## Side by side

| | SQL authentication | Microsoft Entra authentication |
|---|---|---|
| Who checks the password | The database server | Microsoft Entra ID |
| The database gets | Name + password | A token |
| MFA, conditional access | No | Yes |
| Groups | No | Yes |
| Accounts | For each server | One, for all of Azure |
| Passwordless | No | Yes |

> [!WARNING]
> **Exam traps**
>
> - "More secure" and "recommended" in a question point to
>   **Microsoft Entra authentication**.
> - **Conditional access**: a rule for a sign-in. **Azure Policy**: a
>   rule for the configuration of resources.
> - Permissions go to a **group**, not to each person.
> - SQL authentication has **no MFA**.

Next: [Passwordless](/learn/security-and-compliance/passwordless).

## Key takeaways

- You sign in to **Microsoft Entra ID**. The database gets a
  **token**, not a password.
- It is the **recommended** method.
- It adds **groups**, **MFA**, **conditional access**, **one central
  place**, **managed identities** and **Azure Policy**.
