# Resources by Level

A short, curated list. Everything here is either a primary source, a widely used standard text, or a free tool that is actively maintained. Links go straight to the publisher or author: no shortened, affiliate or tracking links.

Use it with the roadmaps: [beginner](../../roadmaps/01-beginner-foundation/README.md), [intermediate](../../roadmaps/02-intermediate-sde/README.md), [experienced](../../roadmaps/03-experienced-senior-ai/README.md).

**Rule of thumb:** one book and one practice site per topic. Collecting resources feels like progress and is not.

## Beginner / Foundation (0-1 YOE)

### Courses (free)

| Course | Covers | Why |
|---|---|---|
| [CS50x](https://cs50.harvard.edu/x/) (Harvard) | Programming fundamentals, C, Python, SQL, web | The best-structured first course; has problem sets with automated checks |
| [The Missing Semester of Your CS Education](https://missing.csail.mit.edu/) (MIT) | Shell, Git, editors, debugging | The practical tooling nobody teaches in class |
| [MIT 6.006 Introduction to Algorithms](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/) | Data structures and algorithms | Lecture videos, notes and problem sets |

### Books

| Book | Author(s) | Use it for |
|---|---|---|
| *Automate the Boring Stuff with Python* ([free to read online](https://automatetheboringstuff.com/)) | Al Sweigart | A first programming book |
| *Head First Java* | Kathy Sierra, Bert Bates, Trisha Gee | Learning Java and object-oriented thinking |
| *Programming: Principles and Practice Using C++* | Bjarne Stroustrup | Learning C++ properly from the start |
| *Grokking Algorithms* | Aditya Bhargava | A gentle, illustrated first pass over algorithms |
| *Pro Git* ([free online](https://git-scm.com/book/en/v2)) | Scott Chacon, Ben Straub | Git, chapters 1-3 |

### Practice and tools

| Tool | Use it for |
|---|---|
| [VisuAlgo](https://visualgo.net/en) | Watching data structures and algorithms run step by step |
| [Python Tutor](https://pythontutor.com/) | Visualising code execution line by line (Python, Java, C, C++, JavaScript) |
| [Learn Git Branching](https://learngitbranching.js.org/) | Interactive Git practice |
| [SQLBolt](https://sqlbolt.com/) | Interactive SQL lessons |
| [HackerRank](https://www.hackerrank.com/) | Language-track practice |
| Cheat sheets in this repository | [`cheat-sheet-by-codewithharry`](cheat-sheet-by-codewithharry) (C, C++, Java, Python, JavaScript, CSS, PHP, MySQL, MongoDB) |

## Intermediate / Job-ready (1-3 YOE)

### DSA and interview practice

| Resource | Use it for |
|---|---|
| [LeetCode](https://leetcode.com/) | The standard interview problem set |
| [NeetCode](https://neetcode.io/) | Blind 75 / NeetCode 150 lists grouped by pattern, with video explanations |
| [Striver's A2Z and SDE sheets](https://takeuforward.org/) | Day-wise sheets popular for Indian product-company interviews |
| [CP-Algorithms](https://cp-algorithms.com/) | Reference implementations and proofs of classic algorithms |
| [USACO Guide](https://usaco.guide/) | A structured path through competitive-programming topics |
| [Codeforces](https://codeforces.com/), [AtCoder](https://atcoder.jp/), [CodeChef](https://www.codechef.com/) | Rated contests |

### Books

| Book | Author(s) | Use it for |
|---|---|---|
| *Cracking the Coding Interview* | Gayle Laakmann McDowell | Interview process and a broad problem set |
| *Elements of Programming Interviews* (C++, Java or Python edition) | Adnan Aziz, Tsung-Hsien Lee, Amit Prakash | Harder problems with rigorous solutions |
| *The Algorithm Design Manual* | Steven Skiena | How to recognise which algorithm a problem needs |
| *Introduction to Algorithms* (CLRS) | Cormen, Leiserson, Rivest, Stein | Reference, not cover-to-cover reading |
| *Operating Systems: Three Easy Pieces* ([free online](https://pages.cs.wisc.edu/~remzi/OSTEP/)) | Remzi and Andrea Arpaci-Dusseau | Operating systems |
| *Computer Networking: A Top-Down Approach* | James Kurose, Keith Ross | Networking |
| *Database System Concepts* | Silberschatz, Korth, Sudarshan | DBMS theory |
| *Head First Design Patterns* | Eric Freeman, Elisabeth Robson | Design patterns for LLD rounds |
| *Clean Code* | Robert C. Martin | Readable code; read critically, not as law |
| *Effective Java* | Joshua Bloch | Idiomatic Java |

### Courses (free)

| Course | Covers |
|---|---|
| [CMU 15-445 Database Systems](https://15445.courses.cs.cmu.edu/) | Storage, indexing, query execution, concurrency control |
| [Teach Yourself Computer Science](https://teachyourselfcs.com/) | A guided list of the best book and lecture series per CS subject |

### PDFs in this repository

- [Cracking the Tech Career](cracking-the-tech-career.pdf)
- [How to Answer the 64 Toughest Interview Questions](how-to-answer-the-64-toughest-interview-questions.pdf)
- Subject notes: [operating systems](../cs-fundamentals/operating-systems/README.md), [DBMS and SQL](../cs-fundamentals/dbms-and-sql/README.md), [networks](../cs-fundamentals/computer-networks/README.md), [OOP](../cs-fundamentals/oops-and-concurrency/README.md)

## Experienced / Senior / AI engineering (3-8+ YOE)

### Books

| Book | Author(s) | Use it for |
|---|---|---|
| *Designing Data-Intensive Applications* | Martin Kleppmann | The single most useful book for system design rounds |
| *System Design Interview* (volumes 1 and 2) | Alex Xu, Sahn Lam | Worked interview-style designs |
| *Site Reliability Engineering* ([free online](https://sre.google/sre-book/table-of-contents/)) | Google | Operating systems at scale: SLOs, error budgets, incident response |
| *Database Internals* | Alex Petrov | Storage engines and distributed databases in depth |
| *Understanding Distributed Systems* | Roberto Vitillo | A compact tour of distributed-systems building blocks |
| *Software Engineering at Google* ([free online](https://abseil.io/resources/swe-book)) | Winters, Manshreck, Wright | Engineering practices at scale |
| *Staff Engineer* | Will Larson | What senior-plus roles actually involve |
| *The Staff Engineer's Path* | Tanya Reilly | Scope, influence and technical leadership |
| *Designing Machine Learning Systems* | Chip Huyen | ML systems in production |
| *AI Engineering* | Chip Huyen | Building applications on foundation models |

### Courses and references (free)

| Resource | Covers |
|---|---|
| [MIT 6.5840 Distributed Systems](https://pdos.csail.mit.edu/6.824/) | Raft, replication, fault tolerance; labs in Go |
| [The System Design Primer](https://github.com/donnemartin/system-design-primer) | A broad index of system-design topics and exercises |
| [Amazon Builders' Library](https://aws.amazon.com/builders-library/) | Articles on timeouts, retries, backoff, load shedding and deployment safety |
| [Jepsen analyses](https://jepsen.io/analyses) | What consistency guarantees real databases deliver under failure |
| [Papers We Love](https://paperswelove.org/) | Curated classic papers |

Papers worth reading in full: *Dynamo: Amazon's Highly Available Key-value Store*, *Bigtable*, *The Google File System*, *MapReduce*, *Spanner*, *Kafka: a Distributed Messaging System for Log Processing*, *In Search of an Understandable Consensus Algorithm (Raft)*, and for AI roles *Attention Is All You Need* and *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*.

### Engineering blogs

Read these for how real systems were built and what went wrong, then compare with the reference designs in [`content/system-design`](../system-design/README.md).

| Blog | Good for |
|---|---|
| [Netflix TechBlog](https://netflixtechblog.com/) | Streaming, resilience, data platforms |
| [Engineering at Meta](https://engineering.fb.com/) | Large-scale infrastructure and data systems |
| [Uber Engineering](https://www.uber.com/blog/engineering/) | Geospatial systems, real-time platforms |
| [Cloudflare Blog](https://blog.cloudflare.com/) | Networking, edge computing, detailed incident reports |
| [Stripe Engineering](https://stripe.com/blog/engineering) | Payments, API design, idempotency |
| [Discord Blog](https://discord.com/blog) | Real-time messaging at scale |
| [GitHub Engineering](https://github.blog/engineering/) | Developer platforms, database operations |
| [Martin Fowler](https://martinfowler.com/) | Architecture patterns and refactoring |
| [Google Research Blog](https://research.google/blog/) | Systems and ML research summaries |

### Tools

| Tool | Use it for |
|---|---|
| [Excalidraw](https://excalidraw.com/) | Whiteboard-style diagrams for design practice |
| [Mermaid](https://mermaid.js.org/) | Diagrams as text; the format used throughout this repository |
| [roadmap.sh](https://roadmap.sh/) | Role-based skill maps |

## Career and behavioral (all levels)

| Resource | Use it for |
|---|---|
| [Behavioral and career guides in this repository](../behavioral-and-career/README.md) | Story frameworks, question bank, resume and negotiation guides |
| [Amazon Leadership Principles](https://www.amazon.jobs/content/en/our-workplace/leadership-principles) | The official wording |
| [levels.fyi](https://www.levels.fyi/) | Self-reported compensation by company and level |
| *The Manager's Path* by Camille Fournier | Understanding what your manager and tech lead are optimising for |

## What was removed from this page

Earlier versions of this page linked to services and contests that no longer exist, and used shortened or affiliate links. Removed: `binarysearch.com` (shut down), Google Code Jam / Kick Start / Hash Code (discontinued in 2023; past problems are in [Google's archive](https://github.com/google/coding-competitions-archive)), all `bit.ly` and affiliate-redirect links, and hot-linked book cover images. Book recommendations are now listed by title and author so you can find them at any library or bookseller.
