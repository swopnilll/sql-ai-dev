---
title: Connect from your computer
lede: A tool such as TablePlus asks for five values. Each one comes from a box of the last lesson. Then the connection must pass three checks.
quiz:
  - q: The server is named dp-800-4821. What do you type in the Host field?
    options:
      - dp-800-4821
      - dp-800-4821.database.windows.net
      - The name of the database
    answer: 1
    why: The host is the full address. It is the server name plus .database.windows.net.
  - q: The error says that the client with your IP address is not allowed to access the server. What is wrong?
    options:
      - The password
      - The database name
      - The firewall of the server has no rule for your IP address
    answer: 2
    why: The firewall is the first check. It stops you before the login and the password are looked at.
  - q: You leave the Database field empty and connect with the admin login. Where are you?
    options:
      - In master
      - In dp-800
      - Nowhere. The connection fails
    answer: 0
    why: With no database name, the admin login lands in master. Your tables are not there, so always fill in the database.
  - q: Yesterday the connection worked. Today, from a café, it does not. What is the most likely cause?
    options:
      - The password ran out
      - Your IP address is different, and the firewall does not know the new one
      - The sample data was removed
    answer: 1
    why: A firewall rule is for an IP address, not for a person or a computer. A different network gives you a different address.
---

# Connect from Your Computer

The database is in Azure. Your tool is on your computer. A connection is the
line between them.

Any tool works: TablePlus, SQL Server Management Studio, Visual Studio Code.
They have different windows, but they all ask for the same five values.

## Five values

![A connection form with five fields. Each field shows where its value comes from.](connect-1-five-values.svg)

| Field | Value | Where it comes from |
|---|---|---|
| **Host** (or *Server*) | `dp-800-4821.database.windows.net` | The **server name**, plus `.database.windows.net` |
| **Port** | `1433` | Always the same for SQL Server |
| **User** | `sqladmin` | The **admin login** of the server |
| **Password** | the password | Set with the admin login |
| **Database** | `dp-800` | The **database name** |

Two of the five are easy to mix up:

- The **server name** says *where to go*. It is an address on the internet.
- The **database name** says *which room to enter* when you are in.

> [!TIP]
> You do not have to build the host name. On the database page in the portal,
> the overview shows **Server name** with the full address and a button to
> copy it.

There is no separate key. With SQL authentication, the **login and the
password** are what prove who you are. Microsoft Entra is the second way: you
sign in with your Microsoft account, and no database password exists. The
security section compares the two.

## Three checks

Press play. The connection must pass three checks, in this order.

```flow
{
  "title": "From Connect to connected",
  "actors": [
    { "id": "you", "label": "Your computer", "icon": "user" },
    { "id": "fw", "label": "Firewall", "icon": "cloud" },
    { "id": "srv", "label": "Server", "icon": "server" },
    { "id": "db", "label": "Database dp-800", "icon": "database" }
  ],
  "steps": [
    { "title": "You press Connect.", "text": "The tool goes to the host, on port 1433.", "from": "you", "to": "fw", "label": "dp-800-4821.database.windows.net",
      "status": { "you": { "text": "Connecting", "tone": "info" } } },
    { "title": "Check 1: is this IP address permitted?", "text": "The firewall has a list of IP addresses. Yours was added when the database was made.", "focus": "fw",
      "status": { "fw": { "text": "IP is in the list", "tone": "ok" } } },
    { "title": "The firewall lets the connection through.", "from": "fw", "to": "srv", "label": "user + password" },
    { "title": "Check 2: who are you?", "text": "The server compares the login and the password with what it has.", "focus": "srv",
      "status": { "srv": { "text": "Login is correct", "tone": "ok" } } },
    { "title": "Check 3: which database?", "text": "The server opens the database that you named.", "from": "srv", "to": "db", "label": "open dp-800",
      "status": { "db": { "text": "Open", "tone": "ok" } } },
    { "title": "You are connected.", "text": "From now on, each query goes to this database.", "from": "db", "to": "you", "label": "connected",
      "status": { "you": { "text": "Connected to dp-800", "tone": "ok" } } }
  ]
}
```

## When it fails

Each check has its own error. The error tells you which value to look at.

| Check | Error | Look at |
|---|---|---|
| 1. Firewall | `Client with IP address '203.0.113.7' is not allowed to access the server` | The firewall rules of the **server** |
| 2. Login | `Login failed for user 'sqladmin'` | **User** and **Password** |
| 3. Database | `Cannot open database "dp800" requested by the login` | **Database**: the spelling of the name |

To add your IP address: open the **server** in the portal, then
**Security → Networking**, and add your client IP address.

> [!WARNING]
> A firewall rule is for an IP address, not for you. At home, at work and in a
> café you have different addresses. Each one needs a rule.

> [!NOTE]
> The free database pauses when nobody uses it. The first connection after a
> pause wakes it, and that can take a minute. If the first try fails with
> "database is not currently available", wait and try again.

## Look around

When you are in, run this:

```sql
SELECT @@SERVERNAME AS ServerName, DB_NAME() AS DatabaseName, SUSER_SNAME() AS LoginName;
```

```text
ServerName    DatabaseName  LoginName
------------  ------------  ---------
dp-800-4821   dp-800        sqladmin
```

These are three of the values you typed. The server knows where you are and
who you are.

Now open the list of tables in your tool. The names have a word in front:
`SalesLT.Product`, `SalesLT.Customer`, `dbo.ErrorLog`. That word is the
**schema**. It is the next box, one level in from the database.

## Key takeaways

- A connection needs five values: **host, port, user, password, database**.
- The **host** is the server name plus `.database.windows.net`. The port is
  `1433`.
- The **server name** says where to go. The **database name** says which
  database to open there.
- With SQL authentication, the **login and the password** prove who you are.
- A connection passes three checks: **firewall, login, database**. Each one
  has its own error.
- A firewall rule is for an IP address. A new network needs a new rule.

Next: [the schema, the box inside the database](03-schemas-and-dbo.md).
