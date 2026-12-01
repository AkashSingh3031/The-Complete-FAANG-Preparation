# Operating Systems: Top 25 interview questions

Generated from the repository's notes by `scripts/sync_skill_assets.py`. Each question has a model
answer and the signals that separate a strong answer from a weak one. Ask them roughly in order:
they run from beginner to experienced.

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
