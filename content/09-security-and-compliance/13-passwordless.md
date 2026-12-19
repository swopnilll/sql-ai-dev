---
title: "Passwordless: the ways to sign in"
lede: Microsoft Entra authentication is not one method. It is a list of methods, some for a person and some for a service. This lesson shows the list, and which of them have no password to keep.
quiz:
  - q: "What does passwordless mean for an application?"
    options:
      - The application has no password or secret in its code or its configuration
      - The database has no security
      - The password is empty
    answer: 0
    why: The identity is still checked. But there is no secret that a developer must store, rotate or can leak.
  - q: "An Azure Function must read from Azure SQL Database. Which authentication method is recommended?"
    options:
      - SQL authentication with a strong password
      - A service principal with a client secret
      - A managed identity
    answer: 2
    why: Azure makes and keeps the credential of a managed identity. There is no secret in the function.
  - q: "Why is a service principal with a client secret not recommended?"
    options:
      - A client secret is a password. You must store it and rotate it
      - A service principal cannot connect to a database
      - It works only on Windows
    answer: 0
    why: The secret has the same problems as a password. A managed identity has none to keep.
  - q: "Which method extends your Windows sign-in to the database?"
    options:
      - Microsoft Entra MFA
      - Microsoft Entra Integrated
      - Microsoft Entra Service Principal
    answer: 1
    why: Integrated uses the Windows credentials that you are already signed in with.
  - q: "Which method asks a person for a second check, for example a prompt in a mobile app?"
    options:
      - Microsoft Entra MFA
      - Microsoft Entra Password
      - Microsoft Entra Managed Identity
    answer: 0
    why: MFA is multi-factor authentication. It is the usual method for a person.
  - q: "What does Microsoft Entra Default use?"
    options:
      - The password of the server admin
      - Credentials that are already available, for example a sign-in that is cached on the computer
      - A new password that it makes each time
    answer: 1
    why: Default tries the ways that need no password in the connection. A person and a service can use it.
  - q: "Which two methods can a service (a workload identity) use?"
    options:
      - Microsoft Entra MFA and Microsoft Entra Integrated
      - Microsoft Entra Managed Identity and Microsoft Entra Service Principal
      - Microsoft Entra Password and Microsoft Entra MFA
    answer: 1
    why: A service has no phone and no Windows desktop. It uses a managed identity, a service principal, or Default.
---

# Passwordless: the Ways to Sign In

In [Microsoft Entra authentication](/learn/security-and-compliance/microsoft-entra-authentication)
the database gets a token. One question is left: **how do you get the
token?** The answer depends on **who** signs in.

```check
{
  "tag": "Predict",
  "q": "A web application queries the database at 3 o'clock in the night. No person is there. What can the application do to sign in?",
  "options": [
    "Answer a prompt on a phone",
    "Type a password in a sign-in window",
    "Neither of these. It needs a method that asks no question"
  ],
  "answer": 2,
  "hints": ["An application has no phone and no hands.", "There is no window and nobody to type.", null],
  "why": "A person can be asked. A service cannot. So there are two lists of methods."
}
```

## Two types of identity

| | A person | A service |
|---|---|---|
| Example | You, in SSMS | A web application, an Azure Function |
| Can answer a question | Yes | No |
| Name in Azure | User identity | **Workload identity** |

![Two lists. For a person: Microsoft Entra MFA, Integrated, Password and Default. For a service: Managed Identity, which is passwordless; Service Principal, which has a secret; and Default.](sec-10-the-methods.svg)

## For a person

| Method in SSMS | How it works |
|---|---|
| **Microsoft Entra MFA** | A sign-in window, then a second check. The usual one. |
| **Microsoft Entra Integrated** | Uses your **Windows sign-in**. No window, no password. |
| **Microsoft Entra Password** | You type a name and a password. Microsoft Entra ID checks them. |
| **Microsoft Entra Default** | Uses credentials that are **cached on your computer**. |

```check
{
  "q": "You work on a Windows laptop of your company. You are signed in to Windows with your work account. SSMS must connect with no window and no password. Which method?",
  "options": ["Microsoft Entra MFA", "Microsoft Entra Integrated", "Microsoft Entra Password"],
  "answer": 1,
  "hints": ["MFA opens a sign-in window and asks for a second check.", null, "With this one you type a password."],
  "why": "Integrated extends the Windows sign-in to the database."
}
```

```check
{
  "tag": "Exam style",
  "q": "You connect with Microsoft Entra Password. You type a name and a password. Is this SQL authentication?",
  "options": ["Yes. A password is typed, so it is SQL authentication", "No. Microsoft Entra ID checks the password, and the database gets a token"],
  "answer": 1,
  "hints": ["The question is not 'is there a password?'. The question is 'who checks it?'.", null],
  "why": "SQL authentication: the database server checks the password. Microsoft Entra Password: Microsoft Entra ID checks it."
}
```

## For a service

```check
{
  "tag": "Predict",
  "q": "A service principal signs in with an application ID and a 'client secret'. The client secret is a long text in the configuration of the application. What is a client secret?",
  "options": ["A token", "A password, with a different name", "A certificate that Azure keeps for you"],
  "answer": 1,
  "hints": ["A token is given after the sign-in, and it is good for a short time. The secret is used for the sign-in.", null, "You make it, you copy it, you put it in the configuration. Azure does not keep it for you."],
  "why": "A secret that you store and send to prove who you are is a password. It has the same problems."
}
```

![Two ways for a service to sign in. A service principal keeps a client secret in the configuration. A managed identity keeps no secret: Azure makes and keeps the credential.](sec-15-secret-or-no-secret.svg)

> **Managed identity**: an identity that Azure makes for an Azure
> resource, for example an App Service or a Function. Azure makes the
> credential, keeps it and changes it. You never see it.
>
> **Service principal**: an identity for an application, with an
> application (client) ID and a **client secret**.

```check
{
  "tag": "Exam style",
  "q": "An App Service connects to Azure SQL Database with a service principal. On Sunday the client secret expired and the site stopped. Which change removes this problem?",
  "options": [
    "Make a new client secret that is good for two years",
    "Change to SQL authentication with a strong password",
    "Use the managed identity of the App Service"
  ],
  "answer": 2,
  "hints": ["In two years the site stops again. The secret is still there.", "A password is also a secret that you must store and change.", null],
  "why": "With a managed identity there is no secret that can expire or leak. Azure changes the credential itself."
}
```

## What passwordless means

> **Passwordless**: there is no password and no secret in the code or
> the configuration of the application.

The method is a keyword in the connection string. `Active Directory`
is the old name of Microsoft Entra.

| Method | `Authentication=` |
|---|---|
| MFA | `Active Directory Interactive` |
| Integrated | `Active Directory Integrated` |
| Password | `Active Directory Password` |
| Managed identity | `Active Directory Managed Identity` |
| Service principal | `Active Directory Service Principal` |
| Default | `Active Directory Default` |

```check
{
  "q": "Which connection string is passwordless?",
  "options": [
    "Server=…; Database=dp-800; User ID=AppLogin; Password=Blue-Sky-7;",
    "Server=…; Database=dp-800; Authentication=Active Directory Service Principal; User ID=<app id>; Password=<client secret>;",
    "Server=…; Database=dp-800; Authentication=Active Directory Managed Identity;"
  ],
  "answer": 2,
  "hints": ["This is SQL authentication. The password is in the text.", "Look at the last part. The client secret is in the text.", null],
  "why": "It has nothing to steal. You can put it in source control."
}
```

## Which one

```mermaid
flowchart TD
  A{Who signs in?} -->|A person| B{Windows sign-in<br/>with a work account?}
  A -->|A service| C{Does it run<br/>in Azure?}
  B -->|Yes| D[Integrated]
  B -->|No| E[MFA<br/>the usual one]
  C -->|Yes| F[Managed identity<br/>passwordless]
  C -->|No| G[Service principal<br/>a secret to keep]
```

```check
{
  "tag": "Exam style",
  "q": "Which two are passwordless?",
  "options": [
    "A managed identity",
    "A service principal with a client secret",
    "SQL authentication with a password of 128 characters",
    "Default, with a sign-in that is cached on the computer"
  ],
  "answer": [0, 3],
  "why": "The two have no secret in the code or the configuration. A client secret is a password. A long password is a password."
}
```

> [!WARNING]
> **Exam traps**
>
> - A service in Azure that connects to Azure SQL Database: the answer
>   is a **managed identity**.
> - A **service principal with a client secret is not passwordless**.
> - **Microsoft Entra Password** is not SQL authentication.
> - **Integrated** = the Windows sign-in. **Default** = cached
>   credentials. **Interactive** = MFA.

Managed identities have more detail (system-assigned and
user-assigned). That is in the section on Azure integration.

## Key takeaways

- A **person**: **MFA**, **Integrated**, **Password** or **Default**.
- A **service** (workload identity): **managed identity**, **service
  principal** or **Default**.
- **Managed identity**: Azure keeps the credential. No password.
- **Service principal**: a client secret. A secret is a password.
  Not recommended.
- **Passwordless** = no secret in the code or the configuration.
