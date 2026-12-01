# DBMS and SQL

Database rounds test whether you can model data correctly, reason about what happens when many transactions run at once, and explain why a query is fast or slow. For SDE-1/SDE-2 roles expect keys, joins, normalization, ACID, isolation levels and indexing. Senior rounds add locking vs MVCC, query plans, replication, sharding and the trade-offs between SQL and NoSQL stores.

**How to use this page:** *Beginner* - read sections 1 to 3 and questions 1 to 8, then practise queries in [sql/practice](sql/practice/README.md). *Intermediate* - add sections 4 to 8 (transactions, isolation, locking, indexing, joins) and questions 9 to 20. *Experienced* - focus on sections 6 to 10 and questions 21 to 25, and be ready to defend each trade-off.

## Contents

1. [Relational model and keys](#1-relational-model-and-keys)
2. [ER modelling](#2-er-modelling)
3. [Normalization](#3-normalization)
4. [Transactions and ACID](#4-transactions-and-acid)
5. [Isolation levels and anomalies](#5-isolation-levels-and-anomalies)
6. [Locking and MVCC](#6-locking-and-mvcc)
7. [Indexing](#7-indexing)
8. [Query execution and joins](#8-query-execution-and-joins)
9. [SQL vs NoSQL and the CAP theorem](#9-sql-vs-nosql-and-the-cap-theorem)
10. [Replication and sharding](#10-replication-and-sharding)
11. [Top 25 Interview Questions](#top-25-interview-questions)
12. [Further reading in this folder](#further-reading-in-this-folder)

## 1. Relational model and keys

A **database** is an organised collection of data. A **DBMS** is the software that stores it and provides querying, concurrency control, recovery and access control. Compared with plain files, a DBMS gives you a declarative query language, enforced integrity constraints, safe concurrent access and crash recovery.

In the **relational model** data lives in **relations** (tables). Each row (tuple) is one fact, each column (attribute) has a domain, and rows are identified by key values rather than by position. The **schema** is the structure; the **instance** is the data at a point in time.

| Key | Definition | Example for `students(roll_no, email, name, dept_id)` |
| --- | --- | --- |
| Super key | Any set of columns that uniquely identifies a row | `{roll_no}`, `{roll_no, name}`, `{email}` |
| Candidate key | A minimal super key: no column can be removed | `{roll_no}`, `{email}` |
| Primary key | The candidate key chosen as the main identifier; unique and not null | `roll_no` |
| Alternate key | A candidate key that was not chosen as primary | `email` |
| Composite key | A key made of more than one column | `(order_id, product_id)` in an order-items table |
| Foreign key | Column(s) referring to a candidate key (usually the primary key) of another table | `dept_id` referring to `departments(dept_id)` |
| Surrogate key | A system-generated identifier with no business meaning | An auto-incremented `id` |

**Integrity constraints** to know: `NOT NULL`, `UNIQUE`, `PRIMARY KEY`, `FOREIGN KEY` (referential integrity), `CHECK` and `DEFAULT`. A foreign key can specify what happens when the referenced row is deleted, for example `ON DELETE CASCADE`, `SET NULL` or `RESTRICT`.

| Command | Category | Removes | `WHERE` allowed | Notes |
| --- | --- | --- | --- | --- |
| `DELETE` | DML | Selected rows | Yes | Logged row by row, fires row triggers, can be rolled back |
| `TRUNCATE` | DDL | All rows | No | Deallocates storage instead of deleting row by row; whether it can be rolled back depends on the engine |
| `DROP` | DDL | The table itself, including structure and indexes | No | The table no longer exists afterwards |

## 2. ER modelling

An **entity-relationship (ER) model** is a design-time picture of the data before tables are created.

- **Entity** - a thing you store facts about (Customer, Order). A **weak entity** cannot be identified without its owner (an order item needs its order).
- **Attribute** - a property of an entity. Attributes can be simple, composite (address made of street and city), multi-valued (several phone numbers) or derived (age from date of birth).
- **Relationship** - an association between entities, with a **cardinality**: one-to-one, one-to-many or many-to-many.

Mapping rules from ER to tables:

- Each entity becomes a table; its identifier becomes the primary key.
- A one-to-many relationship becomes a foreign key on the "many" side.
- A many-to-many relationship becomes a separate junction table whose key combines both foreign keys.
- A multi-valued attribute becomes its own table.

```mermaid
erDiagram
    CUSTOMER ||--o{ ORDERS : places
    ORDERS ||--|{ ORDER_ITEM : contains
    PRODUCT ||--o{ ORDER_ITEM : "is listed in"
    CUSTOMER {
        int customer_id PK
        string name
        string city
    }
    ORDERS {
        int order_id PK
        int customer_id FK
        date order_date
    }
    ORDER_ITEM {
        int order_id FK
        int product_id FK
        int quantity
    }
    PRODUCT {
        int product_id PK
        string name
        decimal price
    }
```

Here Customer to Orders is one-to-many, and Orders to Product is many-to-many, resolved through the `ORDER_ITEM` junction table.

## 3. Normalization

Normalization organises columns into tables so that each fact is stored once. It removes three kinds of anomaly:

- **Update anomaly** - the same fact is stored in several rows and they can disagree after a partial update.
- **Insert anomaly** - a fact cannot be recorded without an unrelated fact (a product cannot be added until someone orders it).
- **Delete anomaly** - deleting one fact unintentionally removes another (deleting the last order of a customer loses the customer's city).

A **functional dependency** `X -> Y` means that rows that agree on `X` must agree on `Y`. A **prime attribute** is a column that is part of some candidate key.

| Normal form | Requirement | Removes |
| --- | --- | --- |
| 1NF | Every column holds a single atomic value; no repeating groups | Lists inside a cell |
| 2NF | 1NF, and no non-prime attribute depends on only part of a candidate key | Partial dependencies |
| 3NF | 2NF, and no non-prime attribute depends on another non-key attribute | Transitive dependencies |
| BCNF | For every non-trivial dependency `X -> Y`, `X` is a super key | Remaining dependencies whose left side is not a key |

### Worked example

**Start (not in 1NF).** One row per order with a list of products in one cell:

| order_id | customer_id | customer_name | customer_city | products |
| --- | --- | --- | --- | --- |
| 101 | 7 | Asha | Pune | Pen x 2, Notebook x 1 |

**1NF.** Make every value atomic: one row per order and product. The key is `(order_id, product_id)`.

| order_id | product_id | product_name | quantity | customer_id | customer_name | customer_city |
| --- | --- | --- | --- | --- | --- | --- |
| 101 | 1 | Pen | 2 | 7 | Asha | Pune |
| 101 | 2 | Notebook | 1 | 7 | Asha | Pune |

**2NF.** `product_name` depends only on `product_id`, and the customer columns depend only on `order_id`. These are partial dependencies on the composite key, so split:

- `order_items(order_id, product_id, quantity)`
- `products(product_id, product_name)`
- `orders(order_id, customer_id, customer_name, customer_city)`

**3NF.** In `orders`, `order_id -> customer_id` and `customer_id -> customer_name, customer_city`. That is a transitive dependency, so split again:

- `orders(order_id, customer_id)`
- `customers(customer_id, customer_name, customer_city)`

The result matches the ER diagram in section 2.

**BCNF.** Take `enrolment(student, course, instructor)` with the rules: each instructor teaches exactly one course (`instructor -> course`), and a student has one instructor per course (`student, course -> instructor`). The candidate keys are `(student, course)` and `(student, instructor)`. The table is in 3NF because `course` is a prime attribute, but it is not in BCNF because `instructor` is not a super key. Decompose into `teaches(instructor, course)` and `assigned(student, instructor)`. The price is that the rule `student, course -> instructor` can no longer be enforced by a key on a single table.

**Denormalization** deliberately reintroduces redundancy (duplicated columns, precomputed aggregates) to avoid expensive joins on read-heavy paths. The cost is extra work and risk on every write.

## 4. Transactions and ACID

A **transaction** is a group of operations that the database treats as one unit of work: either all of it takes effect or none of it does.

| Property | Meaning | Typical mechanism |
| --- | --- | --- |
| Atomicity | All operations happen or none do | Undo information or the write-ahead log is used to roll back |
| Consistency | A transaction moves the database from one valid state to another | Constraints, triggers and correct application logic |
| Isolation | Concurrent transactions do not interfere beyond what the isolation level allows | Locks or multi-version concurrency control |
| Durability | Once committed, changes survive a crash | Write-ahead log flushed to stable storage at commit |

```mermaid
stateDiagram-v2
    [*] --> Active
    Active --> PartiallyCommitted: last statement executed
    PartiallyCommitted --> Committed: log flushed to disk
    Active --> Failed: error or abort
    PartiallyCommitted --> Failed: crash before commit record is durable
    Failed --> Aborted: changes rolled back
    Committed --> [*]
    Aborted --> [*]
```

**Write-ahead logging (WAL).** Before a changed data page is written to disk, the log record describing the change is written first. At commit the log is flushed. After a crash the database replays the log to redo committed changes that had not reached the data files and undoes changes of transactions that never committed. Writing the log is sequential, which is much cheaper than writing scattered data pages at every commit.

## 5. Isolation levels and anomalies

Running transactions strictly one after another is always correct but slow. Isolation levels trade some correctness for concurrency.

- **Dirty read** - reading data written by a transaction that has not committed (and may roll back).
- **Non-repeatable read** - reading the same row twice in one transaction and getting different values because another transaction committed an update in between.
- **Phantom read** - running the same range query twice and getting a different set of rows because another transaction committed an insert or delete.
- **Lost update** - two transactions read the same value, both compute a new value from it and both write; the first write is overwritten.

```mermaid
sequenceDiagram
    participant T1 as Transaction 1
    participant DB as Database
    participant T2 as Transaction 2
    T1->>DB: read balance, gets 100
    T2->>DB: read balance, gets 100
    T1->>DB: write balance 70 after withdrawing 30
    T2->>DB: write balance 80 after withdrawing 20
    Note over DB: Final balance is 80. The withdrawal of 30 is lost.
```

The SQL standard defines four levels by which of the first three phenomena they permit:

| Isolation level | Dirty read | Non-repeatable read | Phantom read |
| --- | --- | --- | --- |
| Read Uncommitted | Possible | Possible | Possible |
| Read Committed | Prevented | Possible | Possible |
| Repeatable Read | Prevented | Prevented | Possible |
| Serializable | Prevented | Prevented | Prevented |

Points that separate a good answer from a memorised table:

- The standard states the minimum each level must prevent. Real engines often prevent more. PostgreSQL's Repeatable Read is snapshot isolation and does not show phantoms, and its Read Uncommitted behaves like Read Committed.
- Defaults differ: PostgreSQL defaults to Read Committed, MySQL InnoDB to Repeatable Read.
- Snapshot isolation still allows **write skew**: two transactions read overlapping data, each makes a change that is valid on its own, and together they break a rule (two doctors both going off call when at least one must remain).
- A lost update in a read-modify-write cycle can be avoided with an atomic statement (`UPDATE accounts SET balance = balance - 30 ...`), an explicit row lock (`SELECT ... FOR UPDATE`), or an optimistic version check.

Reference: [PostgreSQL documentation, Transaction Isolation](https://www.postgresql.org/docs/current/transaction-iso.html).

## 6. Locking and MVCC

**Lock modes.** A **shared (S)** lock allows other shared locks but no exclusive lock; it is taken for reads. An **exclusive (X)** lock allows no other lock; it is taken for writes. Locks can be held at different granularities: row, page or table.

**Two-phase locking (2PL).** A transaction has a growing phase in which it only acquires locks and a shrinking phase in which it only releases them. 2PL guarantees conflict-serializable schedules. **Strict 2PL** holds exclusive locks until commit or abort, which also prevents other transactions from reading uncommitted data. 2PL does not prevent deadlocks; databases detect a cycle in the wait-for graph and abort one transaction, or use lock timeouts.

**Multi-version concurrency control (MVCC).** Instead of overwriting a row, a write creates a new version. Each transaction reads from a consistent snapshot and sees only versions committed before its snapshot. Readers therefore do not block writers and writers do not block readers. Writers still conflict with other writers on the same row. Old versions that no snapshot can see must be cleaned up (vacuum in PostgreSQL, purge of undo records in InnoDB).

| Aspect | Lock-based (2PL) | MVCC |
| --- | --- | --- |
| Reader vs writer | Block each other | Do not block each other |
| Writer vs writer | Block each other | Still conflict on the same row |
| What a reader sees | The latest committed value, after waiting if needed | A snapshot as of a point in time |
| Extra cost | Lock waits and deadlocks | Storage for old versions and background cleanup |

| Aspect | Pessimistic concurrency | Optimistic concurrency |
| --- | --- | --- |
| Assumption | Conflicts are likely | Conflicts are rare |
| Method | Lock before reading or writing | Read without locking, check a version at write time |
| On conflict | The second transaction waits | The second transaction fails and retries |
| Good for | High contention, short transactions | Low contention, long think time between read and write |

## 7. Indexing

An **index** is an auxiliary structure that lets the database find rows without scanning the whole table. It speeds up reads that filter, join or sort on the indexed columns, and slows down writes because every insert, update of an indexed column and delete must also maintain the index.

### B+ tree

The default index in most relational databases is a B+ tree:

- It is balanced: every leaf is at the same depth.
- Internal nodes hold only keys and child pointers, so each node has a high fan-out and the tree stays shallow even for very large tables.
- All entries are in the leaves, and the leaves are linked in key order, which makes range scans and `ORDER BY` efficient.
- Search, insert and delete take time proportional to the height, which grows logarithmically with the number of rows.

```mermaid
flowchart TD
    Root["Root: keys 30 and 60"] --> I1["Internal: key 20"]
    Root --> I2["Internal: key 50"]
    Root --> I3["Internal: key 80"]
    I1 --> L1["Leaf: 1 to 19"]
    I1 --> L2["Leaf: 20 to 29"]
    I2 --> L3["Leaf: 30 to 49"]
    I2 --> L4["Leaf: 50 to 59"]
    I3 --> L5["Leaf: 60 to 79"]
    I3 --> L6["Leaf: 80 and above"]
    L1 -.-> L2
    L2 -.-> L3
    L3 -.-> L4
    L4 -.-> L5
    L5 -.-> L6
```

The dotted arrows are the leaf-level links used by range scans.

| Aspect | B+ tree index | Hash index |
| --- | --- | --- |
| Equality lookup | Yes | Yes |
| Range query and `ORDER BY` | Yes | No |
| Prefix match such as `LIKE 'abc%'` | Yes | No |
| Lookup cost | Logarithmic in the number of rows | Constant on average |
| Typical use | Default general-purpose index | Pure equality lookups, in-memory tables |

### Clustered and non-clustered indexes

| Aspect | Clustered index | Non-clustered (secondary) index |
| --- | --- | --- |
| What the leaf holds | The table rows themselves | The key plus a reference to the row |
| Number per table | At most one, since rows can be stored in only one order | Many |
| Range scan on the key | Very efficient, rows are physically adjacent | Needs an extra lookup per row unless the index covers the query |
| Extra lookup | None | Yes, to fetch columns not in the index |

Engines differ here. In MySQL InnoDB the primary key is the clustered index and every secondary index stores the primary-key value as its row reference. PostgreSQL stores rows in an unordered heap and all of its indexes are secondary structures pointing into that heap.

### Composite and covering indexes

- A **composite index** on `(a, b, c)` is sorted by `a`, then `b`, then `c`. It can serve conditions on `a`, on `a, b` or on `a, b, c` (the **leftmost prefix rule**), but not efficiently a condition on `b` alone.
- Place columns used with equality before columns used with a range. After the first range condition, later columns can no longer narrow the scan.
- A **covering index** contains every column the query needs, so the query is answered from the index alone without visiting the table (an index-only scan).
- **Selectivity** matters: an index on a column with few distinct values, such as a boolean flag, rarely helps because too many rows match.

Common reasons an index is not used: a function or cast is applied to the indexed column (`WHERE LOWER(email) = ...` without a matching expression index), a leading wildcard (`LIKE '%abc'`), a condition that skips the leading column of a composite index, or a predicate that matches so much of the table that a sequential scan is cheaper.

## 8. Query execution and joins

SQL is declarative: you state what you want and the database decides how to get it.

```mermaid
flowchart LR
    SQL["SQL text"] --> Parser["Parser: syntax check and parse tree"]
    Parser --> Rewriter["Analyzer: resolve names and types"]
    Rewriter --> Optimizer["Optimizer: choose cheapest plan using statistics"]
    Optimizer --> Executor["Executor: run plan operators"]
    Executor --> Storage["Storage engine: indexes, pages, buffer cache"]
    Storage --> Result["Result rows"]
```

`EXPLAIN` shows the chosen plan; `EXPLAIN ANALYZE` (PostgreSQL and recent MySQL versions) also runs the query and reports actual row counts and timings. The optimizer relies on table statistics, so stale statistics can lead to poor plans.

**Logical order of evaluation** of a `SELECT`: `FROM` and `JOIN`, then `WHERE`, `GROUP BY`, `HAVING`, `SELECT` (including window functions), `DISTINCT`, `ORDER BY`, and finally `LIMIT`. This is why `WHERE` cannot reference an aggregate or a column alias defined in `SELECT`, while `HAVING` can filter on aggregates.

**Join types:**

- `INNER JOIN` - only rows with a match on both sides.
- `LEFT JOIN` - all rows from the left table, with `NULL`s where the right side has no match.
- `RIGHT JOIN` - the mirror image of a left join.
- `FULL OUTER JOIN` - all rows from both sides, matched where possible.
- `CROSS JOIN` - every combination of rows.
- Self join - a table joined to itself, for example employees to their managers.

| Join algorithm | How it works | Best when |
| --- | --- | --- |
| Nested loop | For each row of the outer input, look up matching rows in the inner input | The outer input is small and the inner side has an index on the join key |
| Hash join | Build a hash table on the smaller input, then probe it with each row of the larger one | Equality joins on large inputs without useful indexes |
| Sort-merge join | Sort both inputs on the join key and merge them | Inputs are already sorted, or the result must be sorted on the key |

## 9. SQL vs NoSQL and the CAP theorem

| Aspect | Relational (SQL) | NoSQL |
| --- | --- | --- |
| Data model | Tables with a fixed schema | Key-value, document, wide-column or graph; flexible schema |
| Query | SQL with joins and aggregates | Model-specific APIs; joins limited or absent |
| Transactions | Multi-row ACID transactions are standard | Varies by product: often single-item atomicity, sometimes full transactions |
| Scaling | Vertical first; horizontal needs replication and sharding work | Usually designed for horizontal scaling from the start |
| Consistency | Strong by default on a single node | Often tunable, frequently eventual by default |
| Good fit | Related data, complex queries, strict integrity | Very large volume, simple access patterns, evolving structure |

NoSQL families and typical uses: **key-value** for caches and sessions, **document** for self-contained records such as product catalogues, **wide-column** for write-heavy time-ordered data, **graph** for relationship traversal.

### CAP theorem

A distributed data store cannot provide all three of the following at the same time:

- **Consistency** - every read sees the most recent successful write (this is linearizability, not the C in ACID).
- **Availability** - every request to a non-failed node receives a non-error response.
- **Partition tolerance** - the system keeps working when network messages between nodes are lost or delayed.

Network partitions cannot be ruled out, so the real choice is what to do **during a partition**: refuse some requests to stay consistent (CP) or answer with possibly stale data to stay available (AP). When there is no partition a system can provide both, and the remaining trade-off is between latency and consistency.

**BASE** (basically available, soft state, eventually consistent) describes systems that choose availability: replicas may disagree temporarily but converge once updates stop.

## 10. Replication and sharding

**Replication** keeps copies of the same data on several nodes for availability and read scaling. **Sharding** (horizontal partitioning) splits the data so each node holds a different subset, which scales writes and storage.

```mermaid
flowchart TD
    Client["Application"] -->|"writes"| Leader["Leader"]
    Client -->|"reads"| F1["Follower 1"]
    Client -->|"reads"| F2["Follower 2"]
    Leader -->|"replication log"| F1
    Leader -->|"replication log"| F2
```

| Aspect | Synchronous replication | Asynchronous replication |
| --- | --- | --- |
| Commit acknowledged | After the follower confirms it has the change | As soon as the leader has written it |
| Data loss if the leader fails | None for acknowledged writes | Recent writes can be lost |
| Write latency | Higher | Lower |
| Follower outage | Can block writes | Does not affect writes |

- **Replication lag** means a follower can return stale data. If a user must see their own update immediately, read from the leader for that request (read-your-writes).
- **Multi-leader** and **leaderless** designs accept writes on several nodes and must resolve conflicting writes. Leaderless systems use quorums: with `N` replicas, a write acknowledged by `W` nodes and a read from `R` nodes overlap on at least one up-to-date node when `W + R > N`.

**Sharding strategies:**

- **Range-based** - contiguous key ranges per shard. Range queries are efficient, but skewed keys such as timestamps create hot shards.
- **Hash-based** - shard chosen by a hash of the key. Load is even, but range queries must contact every shard.
- **Directory-based** - a lookup service maps keys to shards. Flexible, at the cost of an extra component that must be highly available.

**Consistent hashing** limits how many keys move when a shard is added or removed. The costs of sharding are cross-shard joins and transactions, rebalancing, and hot keys. A good shard key has high cardinality, spreads load evenly and appears in most queries so they can be routed to a single shard.

## Top 25 Interview Questions

**1. What is a DBMS and why use one instead of files?**

A DBMS is software that stores data and manages access to it. Compared with files it provides a query language, integrity constraints, concurrency control so that many users can work safely at once, crash recovery and access control. With plain files, every application would have to implement these itself and would likely get concurrency and recovery wrong.

*Strong answer signals:* Lists concrete capabilities (concurrency, recovery, constraints) instead of only saying "it is more organised".

**2. Explain super key, candidate key, primary key and foreign key.**

A super key is any column set that uniquely identifies a row. A candidate key is a minimal super key. The primary key is the candidate key chosen as the main identifier and cannot be null. A foreign key is a column set that references a candidate key of another table and enforces referential integrity.

*Strong answer signals:* Explains minimality, states that a table can have several candidate keys but one primary key, and gives an example.

**3. What is the difference between DELETE, TRUNCATE and DROP?**

`DELETE` removes selected rows, accepts a `WHERE` clause, is logged per row and can be rolled back. `TRUNCATE` removes all rows by deallocating storage, which is faster. `DROP` removes the table definition together with its data and indexes. Whether `TRUNCATE` can be rolled back depends on the database.

*Strong answer signals:* Classifies each as DML or DDL and notes that rollback and trigger behaviour of `TRUNCATE` is engine-specific instead of stating one rule for all.

**4. Explain the different types of joins.**

An inner join returns rows that match in both tables. A left join returns all left rows with nulls for missing right matches; a right join is the mirror. A full outer join returns all rows from both sides. A cross join returns every combination. A self join joins a table to itself using aliases.

*Strong answer signals:* Can state how many rows result in a small example and knows how to find non-matching rows with `LEFT JOIN ... WHERE right.key IS NULL`.

**5. What is the difference between WHERE and HAVING?**

`WHERE` filters individual rows before grouping and cannot use aggregate functions. `HAVING` filters groups after `GROUP BY` and can use aggregates. Filtering in `WHERE` when possible is better because fewer rows reach the grouping step.

*Strong answer signals:* Ties the answer to the logical evaluation order of a query rather than treating it as a syntax rule.

**6. What is normalization? Explain 1NF, 2NF and 3NF.**

Normalization structures tables so each fact is stored once, which removes update, insert and delete anomalies. 1NF requires atomic values. 2NF additionally removes dependencies of non-key columns on part of a composite key. 3NF additionally removes dependencies of non-key columns on other non-key columns.

*Strong answer signals:* Explains each form through functional dependencies and walks through a concrete table decomposition.

**7. What is the difference between 3NF and BCNF?**

BCNF requires that the left side of every non-trivial functional dependency is a super key. 3NF relaxes this when the right side is a prime attribute. A table is in 3NF but not BCNF when it has overlapping candidate keys and a dependency whose left side is not a key, as in the student, course, instructor example. A lossless decomposition into BCNF always exists, but it may not preserve every dependency.

*Strong answer signals:* Produces an example with overlapping candidate keys and mentions the dependency-preservation trade-off.

**8. When would you denormalize?**

When a read-heavy path is dominated by joins or aggregations that are too slow even with good indexes, and the data changes far less often than it is read. Typical forms are duplicating a column to avoid a join, storing precomputed counts and maintaining summary tables. The cost is more complex writes and the risk that copies diverge.

*Strong answer signals:* Starts from a measured problem, names the write-side cost, and says how the duplicated data will be kept in sync.

**9. What are the ACID properties?**

Atomicity: a transaction is all or nothing. Consistency: it takes the database from one valid state to another, respecting constraints. Isolation: concurrent transactions do not see each other's intermediate states beyond what the isolation level allows. Durability: committed data survives crashes.

*Strong answer signals:* Says how each is achieved (logging, constraints, locking or MVCC) and notes that isolation comes in levels, not all or nothing.

**10. How does a database implement atomicity and durability?**

With a write-ahead log. Every change is recorded in the log before the data page is written, and the log is flushed to disk at commit. After a crash, recovery redoes logged changes of committed transactions and undoes changes of transactions that did not commit. Sequential log writes make commits cheap compared with flushing data pages.

*Strong answer signals:* States the write-ahead rule correctly and explains both redo and undo during recovery.

**11. What are dirty reads, non-repeatable reads and phantom reads?**

A dirty read sees uncommitted data from another transaction. A non-repeatable read gets different values for the same row within one transaction because another transaction committed an update. A phantom read gets a different set of rows for the same range query because another transaction committed an insert or delete.

*Strong answer signals:* Distinguishes non-repeatable (same row changed) from phantom (set of rows changed) with a timeline.

**12. Explain the four SQL isolation levels.**

Read Uncommitted permits dirty reads. Read Committed prevents dirty reads but allows non-repeatable and phantom reads. Repeatable Read also prevents non-repeatable reads, with phantoms still possible under the standard. Serializable guarantees a result equivalent to some serial order. Higher levels reduce concurrency or increase the number of aborted transactions.

*Strong answer signals:* Knows that implementations differ from the standard, can name the default of a database they have used, and mentions write skew under snapshot isolation.

**13. What is a lost update and how do you prevent it?**

Two transactions read the same value, each computes a new value and writes it; the later write silently overwrites the earlier one. Prevention options are an atomic update statement, locking the row with `SELECT ... FOR UPDATE`, an optimistic check on a version column in the `UPDATE`'s `WHERE` clause with a retry on zero rows affected, or a higher isolation level that detects the conflict.

*Strong answer signals:* Offers more than one fix and chooses between them based on contention.

**14. What are shared and exclusive locks, and what is two-phase locking?**

A shared lock allows concurrent readers; an exclusive lock allows a single writer and no readers. In two-phase locking a transaction first only acquires locks and then only releases them, which guarantees conflict-serializability. Strict 2PL keeps exclusive locks until the transaction ends so others never read uncommitted data.

*Strong answer signals:* States that 2PL guarantees serializability but not freedom from deadlock, and explains what "strict" adds.

**15. What is MVCC and why is it used?**

Multi-version concurrency control keeps several versions of a row. Each transaction reads from a snapshot and sees only versions committed before it, so reads do not block writes and writes do not block reads. Writers to the same row still conflict. The cost is storage for old versions and background cleanup.

*Strong answer signals:* Says precisely what does and does not block, and mentions version cleanup and the effect of long-running transactions on it.

**16. How do databases handle deadlocks?**

Most databases detect them by finding a cycle in the wait-for graph of transactions and aborting one victim, whose client receives an error and should retry. Some rely on lock timeouts. Applications reduce deadlocks by touching rows and tables in a consistent order, keeping transactions short and indexing so that statements lock fewer rows.

*Strong answer signals:* Covers both what the database does and what the application should do, including retrying the aborted transaction.

**17. What is an index and why do databases use B+ trees?**

An index is a sorted auxiliary structure that maps key values to rows so the database can avoid a full scan. B+ trees stay balanced, have high fan-out so only a few pages are read per lookup, and link their leaves so range scans and ordered output are efficient. A binary search tree would be far deeper, and a hash index cannot serve range queries.

*Strong answer signals:* Relates node size to disk pages and fan-out, and compares against a hash index and a binary tree.

**18. What is the difference between a clustered and a non-clustered index?**

A clustered index defines the physical order of rows; its leaves are the rows, so there can be only one per table. A non-clustered index is a separate structure whose leaves hold the key and a reference to the row, so reading other columns needs an extra lookup. Range scans on the clustering key are fast because the rows are adjacent.

*Strong answer signals:* Explains the extra lookup and knows how at least one real engine stores rows (InnoDB clustered by primary key, PostgreSQL heap).

**19. What are composite and covering indexes?**

A composite index is built on several columns and is ordered by them left to right, so it supports conditions on a leftmost prefix of its columns. A covering index includes every column a query reads, letting the database answer from the index without touching the table. Column order should put equality conditions before range conditions.

*Strong answer signals:* Applies the leftmost-prefix rule to a concrete query and explains why column order matters.

**20. Why not index every column, and when is an index not used?**

Each index consumes space and must be updated on every write, so many indexes slow inserts, updates and deletes. An index may be ignored when the condition wraps the column in a function, uses a leading wildcard, skips the leading column of a composite index, or matches so many rows that a scan is cheaper. Low-selectivity columns rarely benefit.

*Strong answer signals:* Mentions write cost and selectivity, and gives at least two specific reasons an existing index is skipped.

**21. How would you investigate a slow query?**

Reproduce it and read the execution plan with `EXPLAIN`, looking for full scans on large tables, poor join order and large gaps between estimated and actual row counts. Check that suitable indexes exist and that the query is written so they can be used. Refresh statistics if estimates are off, select only needed columns, and consider rewriting the query or adding a composite or covering index. Measure again after each change.

*Strong answer signals:* Follows a method driven by the plan and measurements rather than guessing "add an index".

**22. How does the database execute a join?**

The optimizer chooses among nested loop, hash join and sort-merge join based on table sizes, available indexes and the join condition. Nested loop suits a small outer input with an indexed inner side. Hash join suits large equality joins. Sort-merge suits inputs that are already sorted or when sorted output is needed.

*Strong answer signals:* Explains when each algorithm is chosen and that hash joins require an equality condition.

**23. When would you choose NoSQL over a relational database?**

When the data is very large and must be scaled horizontally, access patterns are simple and known in advance (mostly lookups by key), the structure varies between records, or availability and low latency matter more than cross-record transactions. A relational database remains the better default when data is highly related, queries are ad hoc, or strict integrity is required.

*Strong answer signals:* Decides from access patterns and consistency needs, names the type of NoSQL store, and does not claim that NoSQL is simply "faster".

**24. Explain the CAP theorem.**

In a distributed store, when a network partition occurs the system must choose between consistency and availability: either some nodes refuse requests so that no stale data is returned, or all nodes answer and some answers may be stale. Partition tolerance is not optional in practice. The C in CAP means linearizability, which is different from consistency in ACID.

*Strong answer signals:* Frames it as a choice made during a partition, not "pick any two", and separates CAP consistency from ACID consistency.

**25. What is the difference between replication and sharding, and how do you choose a shard key?**

Replication copies the same data to several nodes for availability and read scaling; sharding splits data across nodes to scale writes and storage. They are usually combined, with each shard replicated. A shard key should have high cardinality, distribute load evenly, and be present in most queries so they hit one shard. A poor key causes hot shards and cross-shard queries.

*Strong answer signals:* Discusses replication lag, hot keys, rebalancing and the difficulty of cross-shard transactions without prompting.

## Further reading in this folder

- [SQL notes](sql/README.md) - SQL command categories (DDL, DML, DCL) and syntax reference
- [SQL practice set](sql/practice/README.md) - runnable schema, seed data and queries with expected output
- [Top 50 DBMS questions and answers](interview-questions/01-top-50-dbms-question-and-answers.md) - additional question bank
- [DBMS and SQL notes (PDF)](dbms-and-sql-notes.pdf) - longer course-style notes
- [DBMS tutorial (PDF)](dbms-tutorialspoint.pdf) - reference tutorial

Related pages: [Operating systems](../operating-systems/README.md), [Computer networks](../computer-networks/README.md), [OOP and concurrency](../oops-and-concurrency/README.md).
