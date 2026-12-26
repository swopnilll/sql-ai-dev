---
title: "Unit tests for a database project"
lede: A build tells you that the code is valid. It does not tell you that a stored procedure gives the correct result. A unit test runs the code and examines the result. This lesson has the parts of a SQL Server unit test and the test conditions, which is what the exam asks.
quiz:
  - q: "Which script of a unit test runs the stored procedure that you test?"
    options:
      - "The pre-test script"
      - "The test script"
      - "The post-test script"
    answer: 1
    why: "Pre-test prepares, test runs the code, post-test cleans."
  - q: "A new unit test gives the result 'Inconclusive' and not pass or fail. Why?"
    options:
      - "The database is not connected"
      - "The default Inconclusive test condition is still there"
      - "The procedure returned NULL"
    answer: 1
    why: "Each new test has an Inconclusive condition. Delete it and add a real condition."
  - q: "A procedure must return one value, -555. Which test condition?"
    options:
      - "Row Count"
      - "Scalar Value"
      - "Expected Schema"
    answer: 1
    why: "Scalar Value examines one value: result set, row, column."
  - q: "Which test condition examines that a query completes in 2 seconds?"
    options:
      - "Execution Time"
      - "Data Checksum"
      - "Not Empty ResultSet"
    answer: 0
    why: "Execution Time fails the test when the script takes longer than the limit."
  - q: "Which connection runs the pre-test and post-test scripts?"
    options:
      - "The execution context"
      - "The privileged context"
    answer: 1
    why: "Privileged context: higher permissions, for preparation, cleaning and deployment. The test script uses the execution context."
  - q: "Which tool has SQL Server unit tests for a database project?"
    options:
      - "VS Code with SQL Database Projects"
      - "Visual Studio with SQL Server Data Tools (SSDT)"
    answer: 1
    why: "It is a feature of SSDT in Visual Studio. The extension for VS Code does not have it."
---

# Unit Tests for a Database Project

> **Unit test**: a small test that runs one unit of code (here, one
> stored procedure) and examines that the result is the expected one.

Two facts about the tool, and no more: SQL Server unit tests are a
feature of **Visual Studio with SQL Server Data Tools (SSDT)**, not of
VS Code. And the **target platform** of the project must be the
platform of the database (here, Azure SQL Database).

## 1. The code that we test

```sql
CREATE PROCEDURE [dbo].[procTest]
    @Description NVARCHAR (100)
AS
BEGIN
    INSERT INTO dbo.TableTest (Id, Description)
    VALUES (-555, @Description);

    DECLARE @Id INT;
    SELECT @Id = Id FROM dbo.TableTest WHERE Description = @Description;

    RETURN @Id;
END
```

It adds a row with the `Id` -555, finds it by the description, and
returns the `Id`.

```check
{
  "tag": "Predict",
  "q": "A test calls this procedure and examines that it returns -555. The test passes. You run the same test a second time, and Id is the primary key. What happens if the test does not clean?",
  "options": [
    "It passes again",
    "It fails: the row -555 is there from the first run, so the INSERT gives a primary key error",
    "It returns -556"
  ],
  "answer": 1,
  "hints": ["The first run added a row and nothing removed it.", null, "The value is fixed in the procedure."],
  "why": "A test must give the same result each time. So a test removes its own data, before or after."
}
```

## 2. The parts of a test

![The pre-test script, optional, prepares the data with the privileged context. The test script is T-SQL that runs the code and returns a result set, with the execution context. The test conditions examine the result set and decide pass or fail. The post-test script, optional, removes the test data with the privileged context.](cicd-9-unit-test-steps.svg)

The test script for our procedure:

```sql
DELETE FROM dbo.TableTest WHERE Id = -555;   -- clean an old run

DECLARE @rc INT;
EXEC @rc = dbo.procTest @Description = N'Unit test row';

SELECT @rc;                                  -- the result set to examine
```

You write **T-SQL**. The tool makes a test project (in C#) around it,
but you write no C#.

```check
{
  "tag": "Exam style",
  "q": "A test for a procedure that reads dbo.Orders needs 3 known orders in the table before the procedure runs, and they must be removed after. Where do you put the INSERT and the DELETE?",
  "options": [
    "INSERT in the pre-test script, DELETE in the post-test script",
    "The two in the post-deployment script of the project",
    "INSERT in the test conditions"
  ],
  "answer": 0,
  "hints": [null, "That script runs at a publish and fills reference data. It is not part of a test.", "A test condition examines a result. It has no T-SQL."],
  "why": "Pre-test = prepare. Post-test = clean. The test script then has only the call to the code and the SELECT."
}
```

```check
{
  "tag": "Exam style",
  "q": "The application connects with a user that can only EXECUTE procedures. The pre-test script must INSERT rows directly in tables. The test must run the procedure with the permissions of the application. How do you configure the two connections?",
  "options": [
    "Execution context: the application user. Privileged context: a user with higher permissions",
    "Execution context: a user with higher permissions. Privileged context: the application user",
    "One connection with the server admin for all"
  ],
  "answer": 0,
  "hints": [null, "It is the opposite. The test script is the part that must behave as the application.", "Then the test does not find a missing permission of the application."],
  "why": "Execution context runs the test script, with the permissions of the application. Privileged context runs pre-test, post-test and deployment."
}
```

The two connection strings are in the file `app.config` of the test
project. Do not keep a password there in source control.

## 3. Test conditions

A **test condition** examines the result set of the test script and
gives pass or fail.

![Scalar Value: one value is correct. Row Count: the number of rows is correct. Empty ResultSet: no rows. Not Empty ResultSet: one or more rows. Data Checksum: all the data is the same as a saved result. Expected Schema: the columns and data types are as expected. Execution Time: the script completes in the time limit. Inconclusive: added by default, no pass and no fail.](cicd-10-test-conditions.svg)

For our test: a **Scalar Value** condition on result set 1, row 1,
column 1, with **Expected value** -555 and **Null expected** False.

```check
{
  "tag": "Exam style",
  "q": "You made a unit test and wrote the test script. You run it. The result is not Passed and not Failed, but Inconclusive. What do you do?",
  "options": [
    "Run it a second time",
    "Delete the default Inconclusive condition and add a real test condition",
    "Add a post-test script"
  ],
  "answer": 1,
  "hints": ["The result is the same each time.", null, "A post-test script cleans. It does not decide pass or fail."],
  "why": "Each new test has an Inconclusive condition. It is there to tell you that the test examines nothing yet."
}
```

```check
{
  "tag": "Exam style",
  "q": "Match the condition. A view must return the columns CustomerId (int) and Name (nvarchar), in that order. The values are not important. Which test condition?",
  "options": ["Scalar Value", "Row Count", "Expected Schema", "Data Checksum"],
  "answer": 2,
  "hints": ["That examines one value.", "That examines the number of rows.", null, "That examines the values of all the rows."],
  "why": "Columns and data types, not values: Expected Schema."
}
```

```check
{
  "tag": "Exam style",
  "q": "A developer changes the procedure so that it inserts the Id -556. The unit test has the Scalar Value condition with expected value -555. What does the test run show, and what does that do in a pipeline?",
  "options": [
    "Passed. The row was added",
    "Failed: actual -556, expected -555. The pipeline stops before the deployment to production",
    "Inconclusive"
  ],
  "answer": 1,
  "hints": ["The condition compares the value, not only that a row exists.", null, "There is a real condition, so the result is pass or fail."],
  "why": "That is the purpose of the test: a change that breaks the expected result is found automatically, before it goes to production."
}
```

> [!WARNING]
> **Exam traps**
>
> - SQL Server unit tests: **Visual Studio + SSDT**. You write
>   **T-SQL**.
> - **Pre-test** prepares, **test** runs the code and returns a result
>   set, **post-test** cleans.
> - **Execution context**: the test script, with the permissions of
>   the application. **Privileged context**: pre-test, post-test,
>   deployment.
> - A new test is **Inconclusive** until you delete that condition.
> - **Scalar Value** = one value. **Row Count** = number of rows.
>   **Expected Schema** = columns and types. **Data Checksum** = all
>   the data. **Execution Time** = performance.
> - A test passes only if **all** its conditions are true.
> - A test must clean its data, so it gives the same result each time.

Next: [Source control for a database project](/learn/ci-cd-with-sql-database-projects/source-control),
the start of the pipeline.

## Key takeaways

- A **unit test** runs one unit of code and examines the result.
- Three scripts: **pre-test**, **test**, **post-test**. Two
  connections: **execution** and **privileged**.
- The **test condition** decides pass or fail. Select it from what
  you want to examine: a value, a number of rows, the columns, the
  time.
- In a pipeline, a failed test stops the deployment.
