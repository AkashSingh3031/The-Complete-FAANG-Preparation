---
id: cs-fundamentals-revision
title: "CS Fundamentals Quick Revision"
description: "A one-page revision sheet covering the most-asked operating systems, DBMS, networks and OOP interview questions with links to full lessons."
---

Use this sheet the week before interviews. Each line links to the full lesson.

## Operating systems

| Question | Short answer | Lesson |
|---|---|---|
| Process vs thread? | A process has its own address space; threads share memory within a process | [Processes and threads](/docs/os/processes-and-threads) |
| What is a deadlock? | Processes wait on each other's resources forever (4 Coffman conditions) | [Deadlocks](/docs/os/deadlocks) |
| Paging vs segmentation? | Fixed-size pages vs logical variable-size segments | [Memory management](/docs/os/memory-management) |
| Mutex vs semaphore? | Mutex has an owner; semaphore is a counter for signalling | [Synchronization](/docs/os/synchronization) |
| Round Robin? | Pre-emptive scheduling with a time quantum | [CPU scheduling](/docs/os/cpu-scheduling) |

## DBMS

| Question | Short answer | Lesson |
|---|---|---|
| ACID? | Atomicity, Consistency, Isolation, Durability | [Transactions](/docs/dbms/transactions-and-concurrency) |
| 1NF, 2NF, 3NF, BCNF? | Atomic values; no partial deps; no transitive deps; every determinant is a key | [Normalization](/docs/dbms/normalization) |
| WHERE vs HAVING? | Filter rows before grouping vs filter groups after | [Joins and aggregation](/docs/dbms/joins-and-aggregation) |
| Clustered index? | Determines physical row order; one per table | [Transactions and indexing](/docs/dbms/transactions-and-concurrency) |

## Networks

| Question | Short answer | Lesson |
|---|---|---|
| TCP vs UDP? | Reliable ordered stream vs unreliable datagrams | [Transport layer](/docs/networks/transport-layer) |
| What happens when you type a URL? | DNS, TCP, TLS, HTTP, render | [Type a URL](/docs/networks/what-happens-when-you-type-a-url) |
| HTTP vs HTTPS? | HTTPS adds TLS encryption and authentication | [TLS and security](/docs/networks/tls-and-security) |
| Subnet mask /26? | 64 addresses, 62 usable hosts | [IP and routing](/docs/networks/ip-and-routing) |

## OOP and design

| Question | Short answer | Lesson |
|---|---|---|
| Four pillars? | Encapsulation, inheritance, polymorphism, abstraction | [Python OOP](/docs/python-foundation/inheritance-and-polymorphism), [Java OOP](/docs/java/oop) |
| Overloading vs overriding? | Same name different params vs same signature in subclass | [Java OOP](/docs/java/oop) |
| CAP theorem? | In a partition choose consistency or availability | [Databases and sharding](/docs/system-design/databases-and-sharding) |
| How would you design a URL shortener? | Key generation, key-value store, cache, redirects | [Case study](/docs/system-design/design-a-url-shortener) |
