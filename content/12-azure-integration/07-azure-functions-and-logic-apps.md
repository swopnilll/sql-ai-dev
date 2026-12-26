---
title: "React with Azure Functions or Logic Apps"
lede: The database can tell you that a row changed. Now an action must run because of it. Two Azure services do that from outside the database. One with code, one with no code. The exam asks what each one needs in the table, and which one fits a team.
quiz:
  - q: "What must be enabled on a table for an Azure Function with a SQL trigger binding?"
    options:
      - "Change tracking"
      - "Change data capture"
      - "A vector index"
    answer: 0
    why: "The SQL trigger binding uses change tracking to find the changes."
  - q: "Which column type helps a logic app to detect a modified row?"
    options:
      - "rowversion"
      - "vector"
      - "uniqueidentifier"
    answer: 0
    why: "The value of a rowversion column changes automatically each time the row changes."
  - q: "A team has no developers. They must run a stored procedure when a row changes, and configure it in a graphical designer. Which service?"
    options:
      - "Azure Logic Apps"
      - "Azure Functions"
    answer: 0
    why: "Logic Apps: a designer, no code. Power Automate has the same functions."
  - q: "Which service gives the widest range of automated responses?"
    options:
      - "Azure Functions, because you write the code"
      - "Azure Logic Apps"
    answer: 0
    why: "Code can do anything. The cost: you must write and maintain it."
  - q: "Which Logic Apps hosting option is pay-for-what-you-use, with one workflow in each logic app?"
    options:
      - "Consumption"
      - "Standard"
    answer: 0
    why: "Standard has more connectors and control, and many workflows."
  - q: "Is change data capture necessary for the SQL trigger binding of Azure Functions?"
    options:
      - "No"
      - "Yes"
    answer: 0
    why: "It needs change tracking. CDC can be on, but it is not used."
---

# React with Azure Functions or Logic Apps

## 1. Two services, one purpose

```check
{
  "tag": "Predict",
  "q": "Change tracking tells that product 9 changed. Now an embedding must be made by a service outside the database, and an email must go to the catalog manager. Change tracking only keeps a list. What is missing?",
  "options": [
    "Nothing. Change tracking sends emails",
    "A thing that watches for the changes and runs an action",
    "A second change tracking table"
  ],
  "answer": 1,
  "hints": ["It records keys and versions. It runs nothing.", null, "A second list is still only a list."],
  "why": "A method to detect a change, and a service to react. Azure has two services for the reaction: Azure Functions (code) and Azure Logic Apps (no code)."
}
```

![An animated picture. Lane 1: the table has change tracking. An Azure Function with a SQL trigger binding sees the changes and runs your code, which can do any action. Lane 2: the table has a rowversion column. A logic app with the SQL Server connector polls on an interval, sees a modified row, and runs actions that you configure in a designer with no code.](chg-7-functions-logic-apps.svg)

| | **Azure Functions** + SQL trigger binding | **Azure Logic Apps** + SQL Server connector |
|---|---|---|
| You make the action with | **Code**: C#, Java, JavaScript, PowerShell, Python | A **graphical designer**. No code |
| The table needs | **Change tracking** enabled | A **`rowversion`** column (for "modified") |
| Sees a change | When change tracking has one | When it **polls**, on an interval that you set |
| Range of actions | The **widest**: all that code can do | The connectors and actions that exist |
| Good for | Developers. Complex logic | Administrators and analysts. Simple workflows |
| Same idea in | – | **Power Automate** |

## 2. Azure Functions with a SQL trigger binding

The function runs when a row is **created, updated or deleted** in a
table that it monitors.

```sql
ALTER DATABASE CURRENT SET CHANGE_TRACKING = ON;
ALTER TABLE dbo.Products ENABLE CHANGE_TRACKING;     -- necessary
```

You write the function in the Azure portal, or in Visual Studio
Code with the **SQL Bindings** extension.

```check
{
  "tag": "Exam style",
  "q": "An Azure Function with a SQL trigger binding for dbo.Orders is deployed. It never runs when rows change. Change data capture is enabled on the table. What is missing?",
  "options": [
    "Change tracking on the database and on the table",
    "A rowversion column",
    "A full-text index"
  ],
  "answer": 0,
  "hints": [null, "That is what a logic app uses.", "That is for searches of words."],
  "why": "The SQL trigger binding reads change tracking. CDC does not replace it."
}
```

```check
{
  "tag": "Exam style",
  "q": "When a product description changes, custom logic must run: clean the HTML, divide the text in to chunks by sentence, call two different models, and write the results to two tables. The team has Python developers. Which service?",
  "options": [
    "Azure Functions with a SQL trigger binding",
    "Azure Logic Apps, Consumption plan",
    "Change data capture only"
  ],
  "answer": 0,
  "hints": [null, "A designer is good for simple steps. This is custom logic.", "CDC records the change. It runs no code."],
  "why": "Complex, custom logic and a team that writes code: Azure Functions gives the widest range."
}
```

## 3. Azure Logic Apps

A logic app is a **workflow**: one **trigger**, then one or more
**actions**.

| Part | For SQL |
|---|---|
| Trigger | SQL Server connector: **When an item is created**, or **When an item is modified** |
| The help it needs | A column that shows a change. For "modified": a **`rowversion`** column |
| Interval | How frequently it examines the table. Not too short for daily use |
| Action | For example **Execute stored procedure**, insert a row, delete a row, or an action of a different service |
| Connection | Server, database, and authentication. An **on-premises data gateway** for a SQL Server that is not in Azure |

```sql
ALTER TABLE dbo.Products ADD rowver rowversion;      -- the name is free, the TYPE is the point
```

SQL Server changes the value of a `rowversion` column
**automatically** each time the row is inserted or updated.

**Hosting options:**

| | **Consumption** | **Standard** |
|---|---|---|
| Price | Pay for what you use | A plan |
| Workflows in one logic app | **One** | Many |
| Connectors and control | Basic | More built-in connectors, more control and tuning |
| Runs in | Multitenant Azure | Single-tenant, an App Service Environment, or your own infrastructure (hybrid) |

```check
{
  "tag": "Exam style",
  "q": "A logic app has the trigger 'When an item is modified' on dbo.Customers. Rows are updated, but the logic app never runs. The table has only an int key and text columns. What do you add?",
  "options": [
    "A column of the type rowversion",
    "A vector column",
    "A second primary key"
  ],
  "answer": 0,
  "hints": [null, "A vector holds an embedding.", "A table has one primary key."],
  "why": "The connector must see that a row changed. A rowversion value changes with each update of the row."
}
```

```check
{
  "tag": "Exam style",
  "q": "A logic app has a polling interval of 5 minutes. A row changes at 10:01. When does the action run, at the latest?",
  "options": [
    "Immediately, at 10:01",
    "At the next poll, a maximum of approximately 5 minutes later",
    "At midnight"
  ],
  "answer": 1,
  "hints": ["A logic app does not get a push from the database. It asks.", null, "The interval is 5 minutes."],
  "why": "Polling is not real time. A shorter interval reacts faster, but runs more frequently and costs more."
}
```

## 4. In a real application

The ordering app uses the two, for different people:

| Need | Service | Why |
|---|---|---|
| Make a new embedding with custom chunk logic when a description changes | **Azure Functions** | Custom code. The developers own it |
| Email the catalog manager when a price changes | **Logic Apps** | The operations team makes it in the designer |
| A business user wants an approval step in Microsoft Teams | **Power Automate** | The same functions, in the Power Platform |

```check
{
  "tag": "Exam style",
  "q": "A small company has a database administrator and no programmers. When a row of dbo.Returns is modified, a stored procedure must run, and then an email must be sent. Cost must follow the use. What do you recommend?",
  "options": [
    "Azure Logic Apps on the Consumption plan, with the SQL Server trigger and two actions",
    "Azure Functions in C#",
    "Change event streaming with a custom consumer"
  ],
  "answer": 0,
  "hints": [null, "That needs a programmer.", "A custom consumer is code too, and an event hub is more than this need."],
  "why": "No code, a designer, pay for use, one simple workflow: a Consumption logic app."
}
```

> [!WARNING]
> **Exam traps**
>
> - **Azure Functions** + **SQL trigger binding** → needs **change
>   tracking**. CDC is **not** necessary.
> - Languages: **C#, Java, JavaScript, PowerShell, Python**.
> - Functions = **code** = **widest range** of actions.
> - **Logic Apps** = **no code**, a designer. Also **Power
>   Automate**.
> - SQL Server triggers of a logic app: **When an item is created**,
>   **When an item is modified**.
> - "Modified" needs a **`rowversion`** column.
> - A logic app **polls** on an interval: not immediate.
> - **Consumption**: pay per use, **one workflow**. **Standard**:
>   more connectors and control, single-tenant, ASE or hybrid.
> - On-premises SQL Server from a logic app → a **data gateway**.

Next: [Table triggers, and how to select an embedding maintenance method](/learn/azure-integration/triggers-and-embedding-maintenance).

## Key takeaways

- A change method tells you. A service reacts.
- Code and the widest range: Azure Functions, with change tracking.
- No code and a designer: Logic Apps, with a rowversion column.
- Select from the team and the complexity of the action.
