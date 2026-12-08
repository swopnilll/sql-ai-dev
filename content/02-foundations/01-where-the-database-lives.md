---
title: Where the database lives
lede: Before a query, there is a place. An Azure SQL database sits inside four boxes. Know the boxes, and the names you type later make sense.
quiz:
  - q: Which box is only about billing?
    options:
      - The subscription
      - The resource group
      - The server
    answer: 0
    why: The subscription says who pays. The resource group is a folder. The server is the address and the door.
  - q: You made the server "dp-800-4821". What is it?
    options:
      - A virtual machine that you must patch and restart
      - A name that holds the address, the admin login and the firewall rules for its databases
      - The same thing as the database
    answer: 1
    why: It is a logical server. There is no machine for you to manage. It is a shared front door for one or more databases.
  - q: Why must the server name be different from every other server name in Azure?
    options:
      - Because it becomes a part of an internet address
      - Because Azure sorts servers by name
      - It does not have to be
    answer: 0
    why: The address is the server name plus .database.windows.net. Two servers cannot have the same address.
  - q: You forgot to choose the sample data when you made the database. What now?
    options:
      - Switch it on in the settings of the database
      - Make a new database. The choice is only there at creation
      - Restart the server
    answer: 1
    why: The sample data option is a starting point for a new database. It is not a setting of a database that exists.
---

# Where the Database Lives

You will write hundreds of queries against one database. This lesson is about
where that database is, and what was made when it was made.

## Four boxes

In Azure, a database is the smallest of four boxes, one inside the other.

![Four boxes, one inside the other: the subscription, the resource group, the server and the database.](azure-1-four-boxes.svg)

| Box | What it is | In these notes |
|---|---|---|
| **Subscription** | Who pays | Pay-as-you-go |
| **Resource group** | A folder for things that belong together | `dp-800` |
| **Server** | The address and the door | `dp-800-4821` |
| **Database** | The tables and the data | `dp-800` |

The resource group gets more things later: an AI model, a function, an API.
Delete the resource group, and all of them go in one step.

## The server is not a machine

The word *server* suggests a computer that you look after. This one is not.
It is a **logical server**: a name that holds the things its databases share.

![What you set on the server, and what you set on the database.](azure-2-server-and-database.svg)

- You connect to the **server**. It decides if you can come in.
- You work in the **database**. It holds the data.

One server can have many databases. They share the address, the admin login
and the firewall rules.

> [!NOTE]
> Each server also has a database named `master`. Azure makes it. It holds
> information about the server, not your tables. You will see it in your
> tool. Leave it alone.

## What was chosen at creation

Only five choices matter for the rest of these notes.

| Choice | Value | Why |
|---|---|---|
| **Offer** | Free offer | 100,000 vCore seconds, 32 GB of data and 32 GB of backup storage each month, for up to 10 databases. |
| **Server name** | Unique in all of Azure. Lowercase letters, numbers, hyphens | It becomes the address. |
| **Authentication** | SQL authentication **and** Microsoft Entra | Two ways to prove who you are. The security section compares them. |
| **Networking** | Public endpoint, and *add my current IP address* | If not, your own computer cannot get in. |
| **Data** | Sample | It gives you the `SalesLT` tables to query. |

> [!WARNING]
> The sample data can be chosen **only at creation**. If you did not choose
> it, make a new database.

> [!TIP]
> Do not use `sa`, `admin` or `administrator` as the admin login. They are the
> first names an attacker tries.

When the free amount of a month is used, the database either **pauses until
the next month** (no cost) or **continues with charges**. You chose one of
the two at creation.

## Find your way in the portal

The portal has two pages that look the same: one for the server, one for the
database.

- **Query editor** is on the **database** page. If you cannot find it, you are
  on the server page.
- From the database to the server: click the **server name** on the overview.
- From the server to the database: **Settings → SQL databases**.

## Key takeaways

- A database sits in four boxes: **subscription → resource group → server →
  database**.
- The **subscription** is for billing. The **resource group** is a folder.
- The **server** is a logical server: the address, the admin login and the
  firewall. It is not a machine that you manage.
- The **database** holds the data. One server can have many databases.
- The server name is unique in all of Azure, because it becomes an address.
- The sample data can be chosen only when the database is made.

Next: [use these names to connect from your own computer](02-connect-from-your-computer.md).
