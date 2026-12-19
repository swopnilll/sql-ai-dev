---
title: "Authentication and authorization"
lede: Two words that look the same and are not. Authentication is the proof of who you are. Authorization is what you are permitted to do. Azure SQL Database has two ways to do the first one.
quiz:
  - q: "You type a user name and a password, and the server accepts them. What is this?"
    options:
      - Authentication
      - Authorization
      - Encryption
    answer: 0
    why: Authentication is the proof of who you are.
  - q: "You are connected. You run SELECT on a table and the server says that the permission was denied. Which step refused you?"
    options:
      - Authentication
      - Authorization
    answer: 1
    why: The server knows who you are. It refused because of what you are permitted to do. That is authorization.
  - q: "Which comes first?"
    options:
      - Authorization, then authentication
      - Authentication, then authorization
      - They occur at the same time
    answer: 1
    why: The server must know who you are before it can look up your permissions.
  - q: "What are the two authentication methods of Azure SQL Database?"
    options:
      - SQL authentication and Microsoft Entra authentication
      - TDE and TLS
      - Deterministic and randomized
    answer: 0
    why: SQL authentication uses a user name and a password that the database server keeps. Microsoft Entra authentication uses an identity in Microsoft Entra ID.
  - q: "What is the old name of Microsoft Entra ID?"
    options:
      - Azure Key Vault
      - Azure Active Directory
      - Windows Hello
    answer: 1
    why: Microsoft Entra ID was Azure Active Directory (Azure AD). Old documents and some connection strings still use the old name.
  - q: "On the server you select 'Support only Microsoft Entra authentication for this server'. What is the effect?"
    options:
      - SQL authentication is disabled
      - Microsoft Entra authentication is disabled
      - The two methods stay on
    answer: 0
    why: Entra-only authentication turns SQL authentication off. A user name with a password in the database server no longer works.
---

# Authentication and Authorization

In [Logins and users](/learn/security-and-compliance/logins-and-users-from-the-start)
a connection passed three checks. This lesson gives them their exact
names.

```check
{
  "tag": "Predict",
  "q": "Maria connects to the database with a name and a password. It works. Then she runs a SELECT and the server says 'permission denied'. How many different checks did the server do?",
  "options": ["One check, and it failed", "Two checks. The first one passed and the second one failed", "No check. It is a network error"],
  "answer": 1,
  "hints": ["If the one check had failed, she could not connect. But she is connected.", null, "The server answered with a clear message about permission. The network is good."],
  "why": "The server first checked who she is. Then, for the SELECT, it checked what she is permitted to do. These are the two steps of this lesson."
}
```

## Two steps at the door

![Two steps. Authentication: who are you? You prove your identity, like a card at the door of a building. Authorization: what can you do? The server checks your permissions, like a card that opens some rooms and not others.](sec-7-two-steps.svg)

> **Authentication**: the proof of **who you are**.
>
> **Authorization**: the check of **what you are permitted to do**.

> [!TIP]
> Authe**n**tication: ide**n**tity. Autho**r**ization: **r**ights.

```check
{
  "q": "An application gets this error: Login failed for user 'maria'. Which step refused her?",
  "options": ["Authentication", "Authorization"],
  "answer": 0,
  "hints": [null, "Authorization comes after you are connected. 'Login failed' means that she is not connected."],
  "why": "'Login failed' means that the server did not accept the proof of who she is. She never got to the second step."
}
```

```check
{
  "tag": "Exam style",
  "q": "Which two of these are authorization?",
  "options": [
    "GRANT SELECT on a table to a user",
    "A password that you type when you connect",
    "A prompt on your phone when you sign in",
    "A user is refused when they try to DELETE a row"
  ],
  "answer": [0, 3],
  "why": "A permission that is given, and a permission that is missing, are the two sides of authorization. A password and a phone prompt prove who you are: authentication."
}
```

## Two ways to prove who you are

| | SQL authentication | Microsoft Entra authentication |
|---|---|---|
| You give | A user name and a password | Your Microsoft Entra identity |
| Who checks the password | The database server | Microsoft Entra ID. Not the database. |

> **Microsoft Entra ID**: the identity service of Microsoft Azure. Its
> old name is **Azure Active Directory** (Azure AD).

```check
{
  "q": "You are signed in to the Azure portal. You open the query editor of dp-800. It connects, and you typed no password for the database. Which method was used?",
  "options": ["SQL authentication with an empty password", "Microsoft Entra authentication", "No authentication. The portal is trusted"],
  "answer": 1,
  "hints": ["There is no empty password. Some service did check who you are. Which one did you sign in to?", null, "Each connection is authenticated. Which service already knows who you are?"],
  "why": "You gave your credentials when you signed in to Azure. That identity, from Microsoft Entra ID, was used for the database."
}
```

## One server, three settings

The setting is on the **server**: **Settings > Microsoft Entra ID**.
There is a checkbox: **Support only Microsoft Entra authentication for
this server**.

```check
{
  "tag": "Predict",
  "q": "You select that checkbox. The server admin has a login with a name and a strong password. What happens to it?",
  "options": ["It continues to work. The admin is an exception", "It can no longer connect", "It is changed into a Microsoft Entra identity"],
  "answer": 1,
  "hints": ["There is no exception. Read the name of the checkbox again: ONLY Microsoft Entra.", null, "Nothing is changed for you. A name with a password stays a name with a password."],
  "why": "Entra-only disables SQL authentication for all, also the server admin."
}
```

![One server, three settings. With no Microsoft Entra admin, only SQL authentication works. With a Microsoft Entra admin, the two methods work. With Entra-only selected, only Microsoft Entra authentication works.](sec-12-the-switch.svg)

The checkbox is the same as **Use Microsoft Entra-only authentication**
on the page where you make a new server.

```check
{
  "tag": "Exam style",
  "q": "A company rule says: 'No person and no application can connect to the server with a name and a password.' What is the smallest change that makes this true?",
  "options": [
    "Set a Microsoft Entra admin on the server",
    "Select 'Support only Microsoft Entra authentication for this server'",
    "Make all the passwords 128 characters long"
  ],
  "answer": 1,
  "hints": ["With an admin set, the two doors are open. A name with a password still connects.", null, "A long password is still a password."],
  "why": "Only Entra-only closes the SQL door. To set a Microsoft Entra admin opens the second door, but it does not close the first one."
}
```

> [!WARNING]
> **Exam traps**
>
> - "Entra-only" **removes** a method. It does not add one.
> - A Microsoft Entra admin on the server does **not** disable SQL
>   authentication. The two methods work.
> - "Permission denied" is authorization. "Login failed" is
>   authentication.
> - Azure Active Directory and Microsoft Entra ID are the same
>   service.

Next: [SQL authentication](/learn/security-and-compliance/sql-authentication).

## Key takeaways

- **Authentication**: who are you? **Authorization**: what can you do?
  Authentication is first.
- Two methods: **SQL authentication** and **Microsoft Entra
  authentication**.
- The setting is on the **server**, in Settings > Microsoft Entra ID.
- **Entra-only authentication** disables SQL authentication.
