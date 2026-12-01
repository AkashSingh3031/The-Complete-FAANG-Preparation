# Operating Systems

Interviewers use operating-system questions to check whether you understand what actually happens underneath your code: how a program becomes a process, how the CPU and memory are shared, and why concurrent code breaks. For SDE-1/SDE-2 roles the focus is on processes vs threads, scheduling, synchronization, deadlock and virtual memory. Senior rounds push further into trade-offs: why a design choice costs what it costs, and how you would diagnose a misbehaving system.

**How to use this page:** *Beginner* - read sections 1 to 4 and questions 1 to 9. *Intermediate* - add sections 5 to 8 (synchronization, deadlock, memory) and questions 10 to 21. *Experienced* - skim the tables, then work through sections 9 and 10 and questions 22 to 25, practising the trade-off explanations aloud.

## Contents

1. [What an operating system does](#1-what-an-operating-system-does)
2. [Processes, threads and the PCB](#2-processes-threads-and-the-pcb)
3. [System calls and user vs kernel mode](#3-system-calls-and-user-vs-kernel-mode)
4. [CPU scheduling](#4-cpu-scheduling)
5. [Synchronization](#5-synchronization)
6. [Classic synchronization problems](#6-classic-synchronization-problems)
7. [Deadlock](#7-deadlock)
8. [Memory management and virtual memory](#8-memory-management-and-virtual-memory)
9. [File systems and inodes](#9-file-systems-and-inodes)
10. [Inter-process communication](#10-inter-process-communication)
11. [Top 25 Interview Questions](#top-25-interview-questions)
12. [Further reading in this folder](#further-reading-in-this-folder)

## 1. What an operating system does

An operating system is the software layer between hardware and applications. It has two jobs:

- **Resource manager** - it decides which program gets the CPU, memory, disk and network, and for how long.
- **Abstraction provider** - it hides raw hardware behind simpler concepts: a *process* instead of a CPU, an *address space* instead of physical RAM, a *file* instead of disk blocks, a *socket* instead of a network card.

The **kernel** is the part of the OS that runs with full hardware privileges. Everything else (shells, libraries, daemons) runs as ordinary user programs and must ask the kernel for services through system calls.

## 2. Processes, threads and the PCB

A **program** is a passive file on disk. A **process** is a running instance of a program: its own virtual address space (code, data, heap, stack), open files and at least one thread of execution. A **thread** is a single flow of execution inside a process. Threads of the same process share the code, heap, global data and open files, but each has its own stack, registers and program counter.

| Aspect | Process | Thread |
| --- | --- | --- |
| Address space | Own, isolated from other processes | Shared with other threads of the same process |
| Private to each | Everything | Stack, registers, program counter, thread-local storage |
| Creation and switch cost | Higher (new address space, page tables) | Lower (same address space) |
| Communication | Needs IPC (pipes, sockets, shared memory) | Direct access to shared memory |
| Failure isolation | A crash normally affects only that process | An invalid memory access in one thread kills the whole process |
| Main risk | IPC overhead | Race conditions on shared data |

### Process control block (PCB)

The kernel keeps one PCB per process (Linux calls it `task_struct`). It stores everything needed to stop a process and resume it later:

- Process id, parent id, owner and current state
- Saved CPU context: program counter, stack pointer, general registers
- Scheduling information: priority, time used
- Memory-management information: pointer to the page tables
- Open file descriptors, signal handlers and accounting data

### Process states

```mermaid
stateDiagram-v2
    [*] --> New
    New --> Ready: admitted
    Ready --> Running: dispatched by scheduler
    Running --> Ready: time slice expired
    Running --> Waiting: blocks on IO or lock
    Waiting --> Ready: event completed
    Running --> Terminated: exit
    Terminated --> [*]
```

A process never moves directly from Waiting to Running: when its event completes it rejoins the ready queue and waits to be scheduled.

### Process creation on Unix

- `fork()` creates a child that is a copy of the parent. It returns the child's pid in the parent and `0` in the child.
- **Copy-on-write** makes `fork()` cheap: parent and child share the same physical pages marked read-only, and a page is copied only when one of them writes to it.
- `exec()` replaces the current process image with a new program. The pid stays the same.
- `wait()` lets a parent collect a child's exit status.
- A **zombie** is a child that has exited but whose parent has not yet called `wait()`; only its process-table entry remains. An **orphan** is a child whose parent exited first; it is adopted by `init` (pid 1) or a designated subreaper, which reaps it.

### Context switch

A context switch is the act of saving the state of the running thread and loading the state of another.

1. An interrupt, system call or timer tick transfers control to the kernel.
2. The kernel saves the CPU registers of the current thread into its PCB / thread structure.
3. The scheduler picks the next thread.
4. If the next thread belongs to a different process, the kernel switches the address space (loads a new page-table base).
5. The kernel restores the saved registers of the next thread and returns to user mode.

The direct cost is the save and restore. The larger, indirect cost is that CPU caches and the TLB now hold entries for the old thread, so the new one starts with many misses. Switching between threads of the same process skips step 4, which is why it is cheaper.

## 3. System calls and user vs kernel mode

The CPU runs in at least two privilege levels. In **user mode** a program cannot execute privileged instructions or touch hardware or other processes' memory. In **kernel mode** all instructions are allowed. A **system call** is the controlled gate from user mode into the kernel.

```mermaid
sequenceDiagram
    participant App as User program
    participant Lib as C library wrapper
    participant Kernel as Kernel
    participant Dev as Device
    App->>Lib: read(fd, buf, n)
    Lib->>Kernel: trap instruction with syscall number
    Note over Kernel: CPU switches to kernel mode
    Kernel->>Kernel: validate arguments and permissions
    Kernel->>Dev: start IO if data is not cached
    Dev-->>Kernel: interrupt when data is ready
    Kernel-->>Lib: copy data to user buffer and return
    Note over Kernel: CPU switches back to user mode
    Lib-->>App: number of bytes read
```

| Aspect | User mode | Kernel mode |
| --- | --- | --- |
| Privileged instructions | Not allowed (cause a trap) | Allowed |
| Memory access | Own address space only | All memory |
| Effect of a crash | The process is killed | The whole system can go down |
| How code gets there | Default for applications | System call, interrupt or exception |

Three events enter the kernel: a **system call** (requested by the program), an **exception** (caused by the program, such as a page fault or divide by zero) and an **interrupt** (asynchronous, from hardware such as a timer or disk). A system call is a mode switch, not necessarily a context switch: the same process usually continues after the call returns.

## 4. CPU scheduling

The scheduler chooses which ready thread runs next. Scheduling is **non-preemptive** when a thread keeps the CPU until it blocks or exits, and **preemptive** when the OS can take the CPU away, usually on a timer interrupt.

Metrics to name in an interview:

- **Turnaround time** = completion time - arrival time
- **Waiting time** = turnaround time - CPU burst time
- **Response time** = time of first run - arrival time
- **Throughput** = jobs completed per unit time

| Algorithm | Preemptive | Idea | Strength | Weakness |
| --- | --- | --- | --- | --- |
| FCFS | No | Run in arrival order | Simple, no starvation | Convoy effect: short jobs wait behind a long one |
| SJF | No | Shortest CPU burst first | Minimum average waiting time when all jobs are available together | Needs burst-length prediction; long jobs can starve |
| SRTF | Yes | Shortest remaining time first | Better response for short jobs | Same prediction and starvation problems |
| Round Robin | Yes | Each thread gets a time quantum in turn | Good response time, no starvation | Quantum too small wastes time on switches; too large behaves like FCFS |
| Priority | Either | Highest priority first | Expresses importance | Low priority can starve; fix with aging |
| MLFQ | Yes | Several queues with different priorities and quanta | Favors interactive jobs without knowing burst lengths | More parameters to tune |

**Worked example.** Three jobs arrive at time 0 with bursts P1 = 24, P2 = 3, P3 = 3.

- FCFS in order P1, P2, P3: waiting times are 0, 24, 27, average **17**.
- SJF in order P2, P3, P1: waiting times are 0, 3, 6, average **3**.

The difference is the convoy effect.

### Multilevel feedback queue

MLFQ learns about a job from its behaviour. A job that uses its whole quantum is assumed to be CPU-bound and is moved down. A job that gives up the CPU early (typical of interactive or IO-bound work) keeps its high priority. A periodic priority boost moves every job back to the top queue so that long jobs do not starve.

```mermaid
flowchart TD
    New["New job"] --> Q0["Queue 0: highest priority, short quantum"]
    Q0 -->|"used full quantum"| Q1["Queue 1: medium priority, longer quantum"]
    Q1 -->|"used full quantum"| Q2["Queue 2: lowest priority, longest quantum"]
    Q0 -->|"blocked before quantum ended"| Q0
    Q1 -->|"blocked before quantum ended"| Q1
    Q2 -->|"periodic priority boost"| Q0
```

## 5. Synchronization

A **race condition** exists when the result depends on the timing of threads that access shared data, and at least one of them writes. `counter++` is the standard example: it is a read, an add and a write, and two threads can interleave so that one update is lost.

A **critical section** is code that accesses shared state and must not be executed by more than one thread at a time. A correct solution provides:

1. **Mutual exclusion** - at most one thread is in the critical section.
2. **Progress** - if no thread is inside, one of the threads that wants to enter is allowed to, without indefinite postponement of the decision.
3. **Bounded waiting** - there is a limit on how many times others can enter before a waiting thread gets its turn.

### Tools

- **Mutex** - a lock with an owner. Only the thread that locked it may unlock it.
- **Semaphore** - an integer counter with two atomic operations: `wait` (also `P` or `down`) decrements and blocks if the result would be negative, `signal` (also `V` or `up`) increments and wakes a waiter. A counting semaphore guards N identical resources; a binary semaphore takes only 0 and 1.
- **Monitor** - a language-level construct that bundles shared data, a mutex and condition variables. Java `synchronized` with `wait`/`notify` is a monitor.
- **Condition variable** - lets a thread sleep until some condition holds, releasing the mutex while it sleeps. Always re-check the condition in a `while` loop after waking, because wakeups can be spurious and another thread may have changed the state first.
- **Spinlock** - a lock that busy-waits instead of sleeping. Useful only when the critical section is very short and on multiprocessor systems.
- **Atomic operations** - hardware instructions such as compare-and-swap that update a value without a lock.

| Aspect | Mutex | Semaphore | Monitor |
| --- | --- | --- | --- |
| What it is | Lock with ownership | Counter with atomic wait and signal | Lock plus condition variables wrapped around data |
| Who can release | Only the owner | Any thread | Released automatically on leaving the monitor |
| Typical use | Mutual exclusion | Limiting access to N resources, signalling between threads | Structured mutual exclusion in a language |
| Common bug | Forgetting to unlock | Mismatched wait and signal | Using `if` instead of `while` around `wait` |

| Aspect | Spinlock | Blocking mutex |
| --- | --- | --- |
| While waiting | Burns CPU in a loop | Thread sleeps and gives up the CPU |
| Cost when uncontended | Very low | Low |
| Good for | Very short critical sections, kernel code that cannot sleep | Longer critical sections, anything that may block on IO |
| Bad for | Single-core systems, long holds | Sections much shorter than a context switch |

## 6. Classic synchronization problems

**Producer-consumer (bounded buffer).** Producers add items to a buffer of size N, consumers remove them. Use three semaphores: `empty = N`, `full = 0`, `mutex = 1`.

```text
producer:                 consumer:
  wait(empty)               wait(full)
  wait(mutex)               wait(mutex)
  add item                  remove item
  signal(mutex)             signal(mutex)
  signal(full)              signal(empty)
```

The order of the two `wait` calls matters. If a producer takes `mutex` first and then blocks on `empty` because the buffer is full, no consumer can take `mutex` to remove an item, and the system deadlocks.

**Readers-writers.** Many readers may read at once, but a writer needs exclusive access. A reader-preference solution can starve writers; a writer-preference solution can starve readers. Fair versions queue requests in arrival order.

**Dining philosophers.** Five philosophers share five forks and each needs two to eat. If everyone picks up the left fork first, all hold one fork and wait forever. Standard fixes: impose a global order on forks and always pick up the lower-numbered one first, allow at most four philosophers to sit at once, or pick up both forks atomically inside a critical section.

## 7. Deadlock

A deadlock is a set of threads in which each is waiting for a resource held by another member of the set, so none can ever proceed. Four conditions (the Coffman conditions) must **all** hold:

1. **Mutual exclusion** - a resource can be held by only one thread at a time.
2. **Hold and wait** - a thread holds one resource while waiting for another.
3. **No preemption** - a resource cannot be taken away; it must be released voluntarily.
4. **Circular wait** - there is a cycle of threads, each waiting for the next.

```mermaid
flowchart LR
    T1["Thread 1"] -->|"waits for"| LockB["Lock B"]
    LockB -->|"held by"| T2["Thread 2"]
    T2 -->|"waits for"| LockA["Lock A"]
    LockA -->|"held by"| T1
```

| Strategy | Idea | How | Cost |
| --- | --- | --- | --- |
| Prevention | Make one of the four conditions impossible | Lock ordering (breaks circular wait), acquire all locks at once (breaks hold and wait), `tryLock` with back-off (breaks no preemption) | Restricts how code may acquire resources |
| Avoidance | Grant a request only if the system stays in a safe state | Banker's algorithm | Must know maximum needs in advance; a check on every request |
| Detection and recovery | Let deadlocks happen, find and break them | Search the wait-for graph for a cycle, then abort or roll back a victim | Work is lost when a victim is killed |
| Ignore | Assume deadlocks are rare | Nothing in the OS; left to the application | A stuck application must be restarted |

General-purpose operating systems mostly leave application-level deadlocks to the application. Databases use detection: they find a cycle among waiting transactions and abort one.

### Banker's algorithm in one example

A state is **safe** if there is some order in which every process can obtain its maximum need and finish. The Banker's algorithm grants a request only if the resulting state is still safe.

Twelve identical resource units exist. Current allocation:

| Process | Maximum need | Currently holds | Still needs |
| --- | --- | --- | --- |
| P0 | 10 | 5 | 5 |
| P1 | 4 | 2 | 2 |
| P2 | 9 | 2 | 7 |

Free units = 12 - 9 = 3. The state is safe with order P1, P0, P2: P1 takes 2 and finishes (free becomes 5), P0 takes 5 and finishes (free becomes 10), P2 takes 7 and finishes.

If P2 now requests one more unit and it is granted, free becomes 2. P1 can still finish (free becomes 4), but then P0 needs 5 and P2 needs 6, and neither fits. The state is unsafe, so the Banker's algorithm would make P2 wait. Unsafe does not mean deadlocked; it means deadlock can no longer be ruled out.

**Related terms.** *Starvation*: a thread is runnable but never gets the resource because others keep being chosen. *Livelock*: threads keep changing state in response to each other but make no progress, like two people repeatedly stepping aside in a corridor.

## 8. Memory management and virtual memory

Each process sees its own **virtual address space**. The memory-management unit (MMU) translates every virtual address to a physical address using tables maintained by the OS. This gives isolation between processes, lets the OS place a process anywhere in RAM, and allows a process to use more address space than there is physical memory.

### Paging and segmentation

**Paging** splits virtual memory into fixed-size *pages* and physical memory into *frames* of the same size. A virtual address is a page number plus an offset; the page table maps the page number to a frame number and the offset is unchanged. **Segmentation** splits a program into variable-size logical units such as code, stack and heap, each with a base and a limit.

| Aspect | Paging | Segmentation |
| --- | --- | --- |
| Unit size | Fixed | Variable |
| Visible to the programmer | No | Yes, segments match logical units |
| Fragmentation | Internal (last page of a region may be partly unused) | External (free memory broken into unusable holes) |
| Address | Page number + offset | Segment number + offset |
| Table entry | Frame number plus protection bits | Base, limit and protection bits |

Because a flat page table for a large address space would be huge, real systems use **multi-level page tables**: only the parts of the table that are actually used are allocated.

### Address translation and the TLB

The **translation lookaside buffer** is a small hardware cache of recent page-to-frame translations. Without it, every memory access would need extra memory accesses to walk the page table.

```mermaid
flowchart TD
    VA["CPU issues virtual address"] --> TLB{"Translation in TLB"}
    TLB -->|"hit"| PA["Form physical address"]
    TLB -->|"miss"| PT{"Page table entry valid"}
    PT -->|"yes"| Upd["Load translation into TLB"]
    Upd --> PA
    PT -->|"no"| PF["Page fault: trap to kernel"]
    PF --> Load["Find free frame or evict a page, then read page from disk"]
    Load --> Fix["Update page table and restart instruction"]
    Fix --> TLB
    PA --> Mem["Access memory"]
```

With a single-level page table, TLB lookup time `t`, memory access time `m` and TLB hit ratio `h`, the effective access time is `h * (t + m) + (1 - h) * (t + 2m)`: a miss costs one extra memory access to read the page table.

### Demand paging and page faults

With **demand paging** a page is loaded into RAM only when it is first touched. Accessing a page that is not in memory raises a **page fault**:

1. The MMU traps to the kernel.
2. The kernel checks that the address is legal. If not, the process gets a segmentation fault.
3. The kernel finds a free frame. If none is free, it picks a victim page using the replacement policy and writes it to disk first if it is dirty.
4. The required page is read from disk into the frame.
5. The page table is updated and the faulting instruction is restarted.

### Page replacement

| Algorithm | Evicts | Notes |
| --- | --- | --- |
| FIFO | The page loaded earliest | Simple; can show Belady's anomaly (more frames, more faults) |
| Optimal | The page whose next use is farthest in the future | Fewest faults possible; not implementable, used as a benchmark |
| LRU | The page not used for the longest time | Good approximation of Optimal; exact LRU is expensive to track |
| Clock (second chance) | First page found with reference bit 0, clearing bits as the hand moves | Practical approximation of LRU using one bit per page |

**Worked example.** Reference string `7 0 1 2 0 3 0 4 2 3 0 3 2 1 2 0 1 7 0 1` with 3 frames gives 15 faults with FIFO, 12 with LRU and 9 with Optimal. LRU and Optimal never show Belady's anomaly.

### Thrashing

Thrashing happens when processes together need more frames than exist. Each process keeps faulting, the faults evict pages that another process needs immediately, and the system spends most of its time moving pages to and from disk while CPU utilisation falls. Remedies are to reduce the number of active processes, give each process enough frames for its **working set** (the pages it has used recently), or add memory.

## 9. File systems and inodes

A file system turns a block device into named files and directories. In Unix-style file systems every file has an **inode** holding its metadata:

- File type and permission bits, owner and group
- Size and timestamps
- Link count (number of directory entries pointing to this inode)
- Pointers to the data blocks

The inode does **not** contain the file name. A **directory** is a file whose content is a list of (name, inode number) pairs.

```mermaid
flowchart LR
    Dir["Directory entry: name to inode number"] --> Inode["Inode: metadata and block pointers"]
    Inode --> Direct["Direct pointers"]
    Inode --> Single["Single indirect pointer"]
    Inode --> Double["Double indirect pointer"]
    Direct --> D1["Data blocks"]
    Single --> I1["Block of pointers"]
    I1 --> D2["Data blocks"]
    Double --> I2["Block of pointers to pointer blocks"]
    I2 --> D3["Data blocks"]
```

Direct pointers make small files fast; indirect blocks let the same fixed-size inode address very large files. Many modern file systems use extents (start block plus length) instead of per-block pointers.

| Aspect | Hard link | Symbolic (soft) link |
| --- | --- | --- |
| What it is | Another directory entry for the same inode | A separate file that stores a path |
| Own inode | No, shares the target's inode | Yes |
| Across file systems | No | Yes |
| If the original name is deleted | Data stays until the link count reaches zero | Link dangles |
| Can point to a directory | Normally not allowed | Yes |

When a process opens a file it gets a **file descriptor**, a small integer index into its per-process table. That entry points to a kernel open-file entry holding the current offset and access mode, which in turn points to the inode. A **journaling** file system writes intended metadata changes to a log before applying them, so that after a crash it can replay or discard the log instead of scanning the whole disk.

## 10. Inter-process communication

Processes have separate address spaces, so they need kernel-provided channels to exchange data.

| Mechanism | Direction | Related processes only | Notes |
| --- | --- | --- | --- |
| Pipe | One-way byte stream | Yes (shared through `fork`) | What a shell uses for `a \| b` |
| Named pipe (FIFO) | One-way byte stream | No | Has a name in the file system |
| Message queue | Discrete messages | No | Kernel preserves message boundaries |
| Shared memory | Both ways | No | Fastest, no copy through the kernel; needs explicit synchronization |
| Socket | Both ways | No | Works across machines as well as locally |
| Signal | Asynchronous notification | No | Carries almost no data; used for events such as termination |

Shared memory is the fastest because, once mapped, reads and writes are ordinary memory accesses with no system call. The price is that the processes must coordinate access themselves, typically with a semaphore or a mutex placed in the shared region.

## Top 25 Interview Questions

**1. What is an operating system and what is the kernel?**

An operating system manages hardware resources and gives programs simpler abstractions to work with: processes, virtual memory, files and sockets. The kernel is the core that runs in privileged mode and implements scheduling, memory management, file systems, device drivers and system calls. Shells, libraries and utilities are part of the OS distribution but run in user mode.

*Strong answer signals:* Names both roles (resource manager and abstraction layer) and separates kernel from user-space parts, instead of listing OS brand names.

**2. What is the difference between a program, a process and a thread?**

A program is an executable file on disk. A process is a running instance of it, with its own address space and resources. A thread is a unit of execution inside a process; threads share the process's code, heap and open files but each has its own stack and registers. One program can be run as many processes, and one process can contain many threads.

*Strong answer signals:* States precisely what is shared and what is private per thread, and mentions the consequence: easy sharing but risk of races and no fault isolation.

**3. What states can a process be in, and what causes each transition?**

New, Ready, Running, Waiting (blocked) and Terminated. The scheduler moves Ready to Running. A timer interrupt moves Running back to Ready. A blocking request such as IO or a lock moves Running to Waiting. Completion of that event moves Waiting to Ready, not directly to Running.

*Strong answer signals:* Gets the Waiting to Ready detail right and ties each transition to a concrete cause such as a timer interrupt or IO completion.

**4. What is stored in a PCB and what happens during a context switch?**

The PCB holds the process id, state, saved registers and program counter, scheduling data, memory-management pointers and open files. On a context switch the kernel saves the current thread's CPU state, selects the next thread, switches the address space if the process changes, and restores the next thread's state. The switch itself is fast; the lasting cost is cold CPU caches and TLB misses afterwards.

*Strong answer signals:* Mentions the indirect cache and TLB cost and explains why a switch between threads of one process is cheaper.

**5. What is the difference between user mode and kernel mode, and how does a system call work?**

User mode restricts a program to its own memory and non-privileged instructions; kernel mode has full access. A system call places a call number and arguments in agreed registers and executes a trap instruction. The CPU switches to kernel mode and jumps to a kernel handler, which validates the arguments, does the work and returns the result, switching back to user mode.

*Strong answer signals:* Distinguishes a mode switch from a context switch and can name the three ways into the kernel: system call, exception and interrupt.

**6. What do fork and exec do, and what is copy-on-write?**

`fork` creates a child process that is a duplicate of the parent and returns twice: the child's pid in the parent and zero in the child. `exec` replaces the calling process's memory image with a new program while keeping the pid and open descriptors. Copy-on-write lets parent and child share physical pages read-only until one writes, at which point only that page is copied. This makes the common fork-then-exec sequence cheap.

*Strong answer signals:* Explains why the two calls are separate (the child can adjust descriptors or environment before exec) and how copy-on-write avoids copying memory that is about to be discarded.

**7. What are zombie and orphan processes?**

A zombie has finished executing but still has a process-table entry because its parent has not read its exit status with `wait`. It uses no memory or CPU, but many zombies can exhaust process ids. An orphan is still running after its parent has exited; it is re-parented to init or a subreaper, which will reap it when it ends.

*Strong answer signals:* Knows a zombie cannot be killed because it is already dead, and that the fix is for the parent to call `wait` or for the parent itself to exit.

**8. Compare FCFS, SJF, Round Robin and priority scheduling.**

FCFS is simple but suffers the convoy effect. SJF gives the minimum average waiting time for a set of jobs available at the same time, but needs burst lengths and can starve long jobs. Round Robin gives each thread a quantum, which is good for response time at the cost of more switches. Priority scheduling runs the most important job first and can starve low-priority jobs unless aging raises their priority over time.

*Strong answer signals:* Picks an algorithm for a stated goal (throughput vs response time) and brings up starvation and aging without being prompted.

**9. How do you choose the time quantum for Round Robin?**

If the quantum is too small, a large share of CPU time goes to context switching. If it is too large, short interactive jobs wait behind long ones and behaviour approaches FCFS. A reasonable quantum is large compared with the cost of a context switch and long enough that most interactive CPU bursts finish within one quantum.

*Strong answer signals:* Describes both failure modes and relates the quantum to context-switch cost and typical burst length rather than quoting a fixed number.

**10. What is a race condition and what must a critical-section solution guarantee?**

A race condition is when correctness depends on the relative timing of threads accessing shared data with at least one writer. A critical-section solution must give mutual exclusion, progress and bounded waiting. In practice you protect the shared state with a lock, use an atomic operation, or avoid sharing by confining data to one thread or making it immutable.

*Strong answer signals:* Gives a concrete interleaving, for example two threads losing an increment, and lists all three requirements.

**11. What is the difference between a mutex and a semaphore?**

A mutex is a lock with ownership: the thread that locks it must unlock it, and it protects a critical section. A semaphore is a counter with no owner: any thread can signal it. A counting semaphore limits concurrent access to N resources, and a semaphore can also be used purely for signalling, such as "an item is available". A binary semaphore can imitate a mutex but lacks ownership.

*Strong answer signals:* Brings up ownership and signalling as the real difference, not just "a mutex is a binary semaphore".

**12. When would you use a spinlock instead of a mutex?**

A spinlock busy-waits, so it avoids the cost of putting a thread to sleep and waking it. It is appropriate when the lock is held for a very short time and there are multiple cores, so the holder can release it while the waiter spins. It is also used in kernel code that is not allowed to sleep. On a single core, or for long critical sections, spinning only wastes CPU.

*Strong answer signals:* Compares hold time against context-switch time and notes that spinning on a single core cannot help.

**13. How do you solve the producer-consumer problem?**

Use a bounded buffer protected by a mutex, plus two counting semaphores: `empty` initialised to the capacity and `full` initialised to zero. A producer waits on `empty`, locks, inserts, unlocks and signals `full`; a consumer does the mirror image. With a monitor, use one lock and two conditions, waiting in a `while` loop while the buffer is full or empty.

*Strong answer signals:* Explains why the semaphore must be acquired before the mutex and why `while` is required around a condition wait.

**14. What are the necessary conditions for deadlock?**

Mutual exclusion, hold and wait, no preemption and circular wait. All four must hold at once, so removing any one prevents deadlock. The most common practical fix is to break circular wait by always acquiring locks in a fixed global order.

*Strong answer signals:* Names all four, states that they are jointly necessary, and gives a concrete prevention technique for at least one.

**15. Compare deadlock prevention, avoidance and detection.**

Prevention designs the system so one of the four conditions can never hold, for example lock ordering. Avoidance examines each request at run time and grants it only if the system stays in a safe state, as in the Banker's algorithm, which requires knowing maximum needs in advance. Detection lets deadlocks occur, finds cycles in the wait-for graph and recovers by aborting a victim. Databases rely on detection or timeouts; general-purpose kernels mostly leave application deadlocks alone.

*Strong answer signals:* Explains why the Banker's algorithm is rarely used in general-purpose systems and where detection is actually used.

**16. What is the difference between deadlock, livelock and starvation?**

In a deadlock the threads are blocked forever waiting on each other. In a livelock the threads are not blocked; they keep reacting to each other and retrying but never make progress. Starvation is when one thread never gets a resource because others are always preferred, while the system as a whole keeps working.

*Strong answer signals:* Gives an example of each and a remedy: lock ordering, randomised back-off, and fairness or aging.

**17. Compare paging and segmentation. What kinds of fragmentation does each cause?**

Paging uses fixed-size pages, so any free frame fits any page and there is no external fragmentation, but the last page of a region may be partly unused, which is internal fragmentation. Segmentation uses variable-size logical units, which matches how programs are organised and makes protection natural, but free memory becomes scattered holes, which is external fragmentation.

*Strong answer signals:* Defines both fragmentation types correctly and notes that paging is invisible to the program while segments are logical units.

**18. What is virtual memory and what happens on a page fault?**

Virtual memory gives each process its own address space that is mapped onto physical frames on demand, with pages that do not fit kept on disk. On a page fault the kernel checks that the address is valid, finds or frees a frame, reads the page from disk, updates the page table and restarts the instruction. An access to an address that is not mapped at all results in a segmentation fault instead.

*Strong answer signals:* Lists the steps in order, includes writing back a dirty victim page, and separates a valid page fault from an illegal access.

**19. What is the TLB and why is it needed?**

The TLB is a small, fast hardware cache of virtual-page to physical-frame translations. Without it every memory reference would require additional memory accesses to walk the page table. On a TLB miss the page table is walked and the translation is cached. On a switch to another process the entries must be flushed or be tagged with an address-space identifier so they are not used by the wrong process.

*Strong answer signals:* Separates a TLB miss (translation not cached) from a page fault (page not in memory) and links the TLB to context-switch cost.

**20. Compare FIFO, LRU and Optimal page replacement. What is Belady's anomaly?**

FIFO evicts the oldest loaded page regardless of use. Optimal evicts the page that will not be needed for the longest time and gives the fewest faults, but needs future knowledge. LRU evicts the least recently used page, using the past as a predictor. Belady's anomaly is that with FIFO, adding frames can increase the number of page faults; LRU and Optimal do not have this problem.

*Strong answer signals:* Knows Optimal is a benchmark only, that exact LRU is costly, and that real systems use approximations such as the clock algorithm.

**21. What is thrashing and how do you deal with it?**

Thrashing is when the system spends most of its time servicing page faults because the combined working sets of active processes exceed physical memory. CPU utilisation drops, and adding more processes makes it worse. Remedies are to reduce the degree of multiprogramming, allocate frames according to each process's working set or page-fault rate, or add RAM.

*Strong answer signals:* Explains the feedback loop (low CPU utilisation tempting the system to admit more work) and uses the working-set idea.

**22. What is an inode, and how do hard links differ from symbolic links?**

An inode stores a file's metadata and the locations of its data blocks, but not its name. Directory entries map names to inode numbers. A hard link is an additional name for the same inode, so the data lives until the link count reaches zero and no process has the file open. A symbolic link is a separate file containing a path; it can cross file systems and can dangle if the target is removed.

*Strong answer signals:* Knows names live in directories, explains link counts, and can say why deleting an open file does not free its space immediately.

**23. Which IPC mechanism would you choose, and why is shared memory the fastest?**

Pipes suit one-way streams between related processes, message queues suit discrete messages, sockets suit communication that may cross machines, and shared memory suits large volumes of data on one host. Shared memory is fastest because after mapping, data is read and written directly without system calls or copying through the kernel. It needs explicit synchronization, which the other mechanisms largely provide for you.

*Strong answer signals:* Matches the mechanism to the requirement and names the cost of shared memory: the application must handle synchronization and data layout.

**24. What is the difference between user-level and kernel-level threads?**

Kernel-level threads are known to the kernel scheduler, so they can run in parallel on multiple cores and one blocking call does not stop the others, but creating and switching them requires entering the kernel. User-level threads are managed by a run-time library; switching is very cheap, but if they are all mapped onto one kernel thread a blocking system call blocks them all and they cannot use several cores. Many run times map many user-level tasks onto a smaller pool of kernel threads to get both benefits.

*Strong answer signals:* Describes the one-to-one and many-to-many mappings and explains what happens on a blocking system call in each.

**25. What is priority inversion and how is it handled?**

Priority inversion occurs when a high-priority thread waits for a lock held by a low-priority thread, and a medium-priority thread preempts the low-priority one, so the high-priority thread is delayed indefinitely by work less important than itself. Priority inheritance fixes this by temporarily raising the lock holder to the priority of the highest waiter until it releases the lock. Priority ceiling is an alternative that assigns each lock a priority at least as high as any thread that may take it.

*Strong answer signals:* Identifies the medium-priority thread as the cause of the unbounded delay and explains inheritance precisely, including when the boost ends.

## Further reading in this folder

- [Operating system notes (PDF)](operating-system-notes.pdf) - longer course-style notes covering the same topics
- [OS quick guide (PDF)](os-quick-guide.pdf) - compact revision guide
- [Bedtime stories on operating systems (PDF)](bedtime-stories-on-operating-systems.pdf) - informal explanations of core ideas

Related pages: [DBMS and SQL](../dbms-and-sql/README.md), [Computer networks](../computer-networks/README.md), [OOP and concurrency](../oops-and-concurrency/README.md).
