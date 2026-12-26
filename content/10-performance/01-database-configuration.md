---
title: "Database configuration: tiers, compute and backups"
lede: When you make an Azure SQL database, you select a compute tier, a purchasing model, a service tier and a backup redundancy. The exam gives a scenario and asks which one fits. This lesson has only the facts that decide the answer.
quiz:
  - q: "A database is used for one hour each day. For the other hours it has no connections. Which compute tier has the lowest cost?"
    options:
      - "Provisioned"
      - "Serverless"
      - "Business Critical"
    answer: 1
    why: "Serverless pauses the database automatically. While it is paused you pay only for storage."
  - q: "An application needs I/O latency of 1 to 2 ms and a read-only replica for reports at no extra cost. Which service tier?"
    options:
      - "General Purpose"
      - "Business Critical"
      - "Hyperscale"
    answer: 1
    why: "Business Critical uses local SSD (1 to 2 ms) and includes one read-only replica. General Purpose has 5 to 10 ms."
  - q: "A database will grow to 60 TB. Which service tier?"
    options:
      - "General Purpose"
      - "Business Critical"
      - "Hyperscale"
    answer: 2
    why: "General Purpose and Business Critical stop at about 4 TB. Hyperscale goes to 100 TB or more."
  - q: "You enable change data capture on a Standard S1 database and it fails. Why?"
    options:
      - "CDC needs the vCore model"
      - "S1 has less than 1 vCore. CDC needs S3 or higher"
      - "CDC needs Business Critical"
    answer: 1
    why: "Basic, S0, S1 and S2 have less than 1 vCore and cannot use CDC. S3 or higher, or a vCore tier, can."
  - q: "The law says that all data, with the backups, must stay in the region. You left the backup storage redundancy at the default. Is that correct?"
    options:
      - "Yes. The default is locally redundant"
      - "No. The default is geo-redundant. Change it to locally redundant or zone-redundant"
      - "No. Change it to geo-zone-redundant"
    answer: 1
    why: "The two geo options copy the backups to a second region. Geo-redundant is the default, so you must change it."
  - q: "Which statement about the DTU model is true?"
    options:
      - "You select compute and storage separately"
      - "It is a bundle of compute, memory and I/O that you cannot separate"
      - "It can use Azure Hybrid Benefit"
    answer: 1
    why: "DTU is one bundle. Separate selection and Azure Hybrid Benefit are for the vCore model."
---

# Database Configuration: Tiers, Compute and Backups

## 1. The map: four choices, in order

You already have a **logical server**. It is only a name, and it can
hold **many databases**. So the first choice is not "one database or
many". For each database you make these four choices:

| # | Choice | The question |
|---|---|---|
| 1 | **Single database** or **elastic pool** | Does this database get its own resources, or share them? |
| 2 | **vCore** or **DTU** | How do you buy the resources? |
| 3 | **Service tier** | Which class of storage and availability? |
| 4 | **Provisioned** or **serverless** | Is the compute always on, or on only when used? |

The choices are not independent. Each one limits the next.

![Four choices in order. A single database with vCore can be General Purpose or Hyperscale (provisioned or serverless) or Business Critical (provisioned only). A single database with DTU is Basic, Standard or Premium, provisioned only. An elastic pool, with vCore or DTU, is provisioned only. Serverless is possible only for a single database, with vCore, in General Purpose or Hyperscale.](perf-0-four-choices.svg)

In the portal, choices 2 and 3 are one list: you select a service tier,
and the tier tells the model. Basic, Standard, Premium are DTU. General
Purpose, Business Critical, Hyperscale are vCore.

If you know AWS, these are near (not exact) equivalents:

| Azure SQL Database | Nearest thing in AWS |
|---|---|
| Logical server | No equivalent. It is a name, not an instance |
| Single database, provisioned | One RDS instance with an instance class |
| Serverless | Aurora Serverless: compute scales, and can pause |
| Elastic pool | Many databases that share one RDS instance |
| vCore | You select the vCPUs and the storage, as with an instance class |
| DTU | No equivalent. One number for CPU, memory and I/O together |
| General Purpose | RDS with EBS (network) storage |
| Business Critical | Local NVMe storage and a readable standby |
| Hyperscale | Aurora: storage is separate and grows |

```check
{
  "q": "Your logical server has dp-800 as a single database. You add an elastic pool with 5 more databases. Do you need a second logical server?",
  "options": [
    "Yes. A server is for single databases or for a pool, not the two",
    "No. One logical server can have single databases and pools together",
    "Yes. Each database needs its own server"
  ],
  "answer": 1,
  "hints": ["The server is only a name. It does not hold the resources.", null, "A logical server can hold many databases."],
  "why": "The logical server is a name. The resources belong to each single database, or to each pool. One server can have many of the two."
}
```

```check
{
  "tag": "Exam style",
  "q": "Which TWO configurations are NOT possible? Use the picture.",
  "options": [
    "Single database, vCore, General Purpose, serverless",
    "Elastic pool, vCore, General Purpose, serverless",
    "Single database, vCore, Business Critical, serverless",
    "Elastic pool, DTU, Standard, provisioned"
  ],
  "answer": [1, 2],
  "hints": ["This is the usual serverless path.", null, null, "A pool with DTU is permitted, and a pool is always provisioned."],
  "why": "Serverless needs a single database, vCore, and General Purpose or Hyperscale. A pool is always provisioned. Business Critical is always provisioned. DTU is always provisioned."
}
```

## 2. Choice 1: single database or elastic pool

- **Single database**: the database has its own resources.
- **Elastic pool**: many databases **share** one set of resources.

```check
{
  "tag": "Exam style",
  "q": "A company has 20 databases, one for each customer. Each database is busy at a different time of the day. Most of the time each one does almost nothing. What has the lowest cost?",
  "options": [
    "20 single databases, each with the size for its peak",
    "One elastic pool for the 20 databases",
    "One Hyperscale database"
  ],
  "answer": 1,
  "hints": ["Then you pay for 20 peaks, and each one is used for a short time only.", null, "Hyperscale is for very large data. The problem here is peaks at different times."],
  "why": "The key words are 'peaks at different times'. In a pool, the database that is busy uses the resources that the others do not use."
}
```

## 3. Choices 2 and 3: vCore or DTU, and the service tier

```check
{
  "tag": "Predict",
  "q": "One model lets you add compute and not add storage. The other model sells one bundle. Which is which?",
  "options": [
    "vCore: one bundle. DTU: separate",
    "vCore: separate. DTU: one bundle",
    "The two are bundles"
  ],
  "answer": 1,
  "hints": ["It is the opposite. DTU = database transaction unit, one number for all.", null, "One of them lets you select the number of cores and the size of the data separately."],
  "why": "vCore: you select compute and storage separately. DTU: a bundle of compute, memory and I/O. You cannot get more of one only."
}
```

![Two purchasing models. vCore, where you select compute and storage separately, has General Purpose (remote storage, 5 to 10 ms), Business Critical (local SSD, 1 to 2 ms, one free read-only replica) and Hyperscale (more than 4 TB, a database made there cannot leave). DTU is one bundle, with Basic, Standard and Premium. Basic, S0, S1 and S2 have less than 1 vCore and cannot use change data capture.](perf-1-service-tiers.svg)

### Which application uses which tier

**vCore**

| Service tier | Select it when | Example application |
|---|---|---|
| **General Purpose** | A usual business workload. 5 to 10 ms is acceptable. Cost is important | The back end of a company website, an HR system, an internal CRM |
| **Business Critical** | Many writes, latency of 1 to 2 ms, fast recovery from a failure, reports on a read-only replica | A payment system, the checkout of an online shop, a booking system for flights |
| **Hyperscale** | The data is more than 4 TB, or grows fast and you do not know the limit | Years of IoT sensor data, the logs of a SaaS product, a very large product catalog with its history |

**DTU**

| Service tier | Select it when | Example application |
|---|---|---|
| **Basic** | Very small data (2 GB or less), few users at one time | A demo, a proof of concept, a database for one developer |
| **Standard** | A small or medium workload with a fixed, simple price | The website of a small company, a team tool, a test environment |
| **Premium** | Intensive I/O and many users at one time. The DTU model must stay | An order system with many transactions that was made on DTU years ago |

The two lists are parallel. **Standard is near General Purpose.
Premium is near Business Critical**: it also has fast local storage
and a read-only replica. DTU has no tier for very large data. For that
you must use vCore and Hyperscale.

For a **new** application, the usual answer is vCore. DTU is the
answer when the scenario wants the lowest, simplest price for a small
database, or when it names a DTU tier.

```check
{
  "tag": "Exam style",
  "q": "Match the application to the tier. A SaaS product keeps the click events of all its customers. The table is 9 TB now and it adds 300 GB each month. Which service tier?",
  "options": ["General Purpose", "Business Critical", "Hyperscale", "Premium (DTU)"],
  "answer": 2,
  "hints": ["General Purpose stops at about 4 TB.", "It is fast, but it also stops at about 4 TB.", null, "Premium stops at 4 TB, and DTU has no tier for very large data."],
  "why": "The key word is the size. More than 4 TB, and it grows: only Hyperscale."
}
```

```check
{
  "tag": "Exam style",
  "q": "A developer needs a database for a demo next week. The data is 500 MB and three persons use it. The cost must be the lowest and easy to predict. Which service tier?",
  "options": ["Basic (DTU)", "Business Critical", "Hyperscale", "Premium (DTU)"],
  "answer": 0,
  "hints": [null, "It is the tier with a high cost, for low latency and high resiliency. A demo does not need that.", "500 MB is not very large data.", "Premium is for intensive I/O."],
  "why": "Small data (2 GB or less), few users, lowest fixed price: Basic."
}
```

```check
{
  "tag": "Exam style",
  "q": "An order system has many updates and long transactions. It needs I/O latency below 2 ms. Reports must read from a different replica, at no extra cost. Which service tier?",
  "options": ["General Purpose", "Business Critical", "Hyperscale", "Standard (DTU)"],
  "answer": 1,
  "hints": ["General Purpose uses remote storage: 5 to 10 ms.", null, "Hyperscale is the answer when the key word is the size of the data.", "DTU Standard does not give this latency or a free replica."],
  "why": "Low latency (1 to 2 ms, local SSD), many updates, high resiliency and one free read-only replica: Business Critical."
}
```

The reports use the read-only replica when the connection string has
`ApplicationIntent=ReadOnly`.

```check
{
  "tag": "Exam style",
  "q": "You must enable change data capture (CDC). The database is DTU Standard S2. What is the smallest change that works?",
  "options": [
    "No change. All tiers can use CDC",
    "Change to S3",
    "Change to Hyperscale"
  ],
  "answer": 1,
  "hints": ["Look at the red box in the picture.", null, "It works, but it is not the smallest change, and you cannot always come back."],
  "why": "Basic, S0, S1 and S2 have less than 1 vCore: no CDC. S3 or higher can use it."
}
```

```check
{
  "tag": "Exam style",
  "q": "A team made a new database in Hyperscale. The data is only 200 GB, and they want to change it to General Purpose. What happens?",
  "options": [
    "It changes on demand, the same as other tiers",
    "It cannot change. A database made in Hyperscale stays in Hyperscale",
    "It changes, but only to DTU"
  ],
  "answer": 1,
  "hints": ["That is true between the other tiers. Hyperscale is the exception.", null, "DTU is not a way out."],
  "why": "You can change tiers on demand, but not out of Hyperscale. (A database that was moved in to Hyperscale has a short time to go back. A database made there has none.)"
}
```

A change of tier ends with a short drop of the connections. Open
transactions roll back. **Do not change the tier while a long job
runs.**

## 4. Choice 4: provisioned or serverless

You get this choice only for a **single database** with **vCore**, in
**General Purpose** or **Hyperscale**. All other paths are provisioned.

| Compute tier | Use it for | You pay for |
|---|---|---|
| **Provisioned** | Regular use, all the time | The compute that you reserved, each hour, used or not |
| **Serverless** | Use that starts and stops, low average | The compute that you used, each second |

Serverless can **pause automatically** when there are no connections.
While the database is paused, you pay for **storage only**.

```check
{
  "tag": "Exam style",
  "q": "A test database is serverless with auto-pause. On Monday morning the first connection from the application fails or is very slow. The second connection is fine. Why?",
  "options": [
    "The database was deleted when it paused",
    "The database was paused. The first connection starts it again, and that takes time",
    "Serverless permits only one connection"
  ],
  "answer": 1,
  "hints": ["A pause keeps the data. You pay for storage while it is paused.", null, "There is no such limit."],
  "why": "A paused database must resume. The application needs retry logic for the first connection. If this delay is not acceptable, use provisioned."
}
```

## 5. Two ways to pay less

The two are for **vCore** only, and for **provisioned** compute.

| Option | What it is |
|---|---|
| **Azure Hybrid Benefit** | You use SQL Server licenses that you own |
| **Reserved capacity** | You commit for 1 or 3 years and get a discount |

```check
{
  "q": "A company moves from SQL Server on its own machines to Azure SQL Database. It owns SQL Server licenses with Software Assurance. What decreases the cost?",
  "options": [
    "The DTU model",
    "Azure Hybrid Benefit, on the vCore model",
    "Geo-redundant backup storage"
  ],
  "answer": 1,
  "hints": ["DTU cannot use licenses that you own.", null, "That is the redundancy of the backups, and it is the option with the higher cost."],
  "why": "Key words 'licenses that you own': Azure Hybrid Benefit. It needs vCore."
}
```

## 6. Backup storage redundancy

This choice is separate from the four above. All paths have it.

![Four options. Locally redundant: three copies in one building, lowest cost, data stays in the region. Zone-redundant: three buildings in one region, data stays in the region. Geo-redundant, the default: a second region, data leaves the region. Geo-zone-redundant: three buildings and a second region, highest cost, data leaves the region.](perf-2-backup-redundancy.svg)

```check
{
  "tag": "Exam style",
  "q": "A database is in Australia East. The law says that no copy of the data can leave the region. The backups must stay available if one datacenter burns. You left all the settings at the default. What must you do?",
  "options": [
    "Nothing. The default keeps the backups in the region",
    "Change the backup storage redundancy to zone-redundant",
    "Change it to locally redundant",
    "Change it to geo-zone-redundant"
  ],
  "answer": 1,
  "hints": ["The default is geo-redundant. It copies the backups to a second region.", null, "The data stays in the region, but all the copies are in one building.", "It has zones, but it also copies to a second region."],
  "why": "Stay in the region: local or zone. Survive the loss of one building: zone. The default (geo-redundant) breaks the law here."
}
```

> [!WARNING]
> **Exam traps**
>
> - **Serverless** needs a **single database + vCore + General
>   Purpose or Hyperscale**. Not in a pool, not Business Critical, not
>   DTU.
> - **Serverless**: pauses automatically, **storage only** while
>   paused, compute each second. The first connection after a pause is
>   slow or fails.
> - **Elastic pool**: many databases, peaks at **different times**.
> - **General Purpose**: 5 to 10 ms, remote storage. **Business
>   Critical**: 1 to 2 ms, local SSD, **one free read-only replica**.
> - **Hyperscale**: more than 4 TB. A database made there **cannot
>   leave**.
> - **DTU** is a bundle: you cannot add compute only.
> - **Basic, S0, S1, S2**: less than 1 vCore, **no CDC**.
> - **Azure Hybrid Benefit** and **reserved capacity**: vCore only.
> - Backup default is **geo-redundant**: the backups leave the region.
>   Data residency: **locally redundant** or **zone-redundant**.

Next: [Automatic tuning and database settings](/learn/performance/tuning-and-scoped-configurations),
the settings inside the database.

## Key takeaways

- Use that starts and stops: **serverless**. Regular use:
  **provisioned**.
- Many databases, different peaks: **elastic pool**.
- Most workloads: **General Purpose**. Low latency and a read replica:
  **Business Critical**. Very large: **Hyperscale**.
- **vCore** separates compute and storage. **DTU** does not.
- Data must stay in the region: **do not** use a geo option for the
  backups.
