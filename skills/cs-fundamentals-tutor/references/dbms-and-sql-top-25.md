# DBMS and SQL: Top 25 interview questions

Generated from the repository's notes by `scripts/sync_skill_assets.py`. Each question has a model
answer and the signals that separate a strong answer from a weak one. Ask them roughly in order:
they run from beginner to experienced.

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
