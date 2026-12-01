# OOP and Concurrency: Top 25 interview questions

Generated from the repository's notes by `scripts/sync_skill_assets.py`. Each question has a model
answer and the signals that separate a strong answer from a weak one. Ask them roughly in order:
they run from beginner to experienced.

**1. What is object-oriented programming, and what is the difference between a class and an object?**

OOP structures a program as objects that combine state and the behaviour that operates on it. A class is the definition: the fields and methods every instance will have. An object is a concrete instance created from a class at run time, with its own values for those fields.

*Strong answer signals:* Explains why bundling state with behaviour helps (invariants are enforced in one place) and gives an example beyond "a class is a blueprint".

**2. Explain the four pillars of OOP.**

Encapsulation hides state behind methods that keep it valid. Abstraction exposes a contract and hides the implementation. Inheritance lets a subtype reuse and specialise a supertype. Polymorphism lets one call behave according to the object's actual type.

*Strong answer signals:* Gives a short code-level example of each and states the benefit, not only the definition.

**3. What is the difference between encapsulation and abstraction?**

Encapsulation is an implementation technique: fields are private and can be changed only through methods that enforce rules. Abstraction is a design decision about what the outside world needs to know: callers see an interface describing what is done, not how. A class can be encapsulated yet expose a poor abstraction, for example by offering a getter and setter for every field.

*Strong answer signals:* Avoids treating them as synonyms and points out that getters and setters for everything is not real encapsulation.

**4. What is the difference between method overloading and overriding?**

Overloading is several methods with the same name and different parameter lists; the compiler picks one from the declared argument types. Overriding is a subclass replacing an inherited method with the same signature; the method that runs is chosen at run time from the object's actual type.

*Strong answer signals:* Knows overload resolution uses static types, and that static, private and final methods cannot be overridden.

**5. How does run-time polymorphism work?**

A call to an overridable method is dispatched on the run-time class of the object, not on the type of the variable. Implementations typically give each class a table of method pointers, and the call looks up the method through the object's class. This is what lets code written against a base type call subclass behaviour.

*Strong answer signals:* Distinguishes the declared type from the run-time type and mentions that fields and static methods are not dispatched dynamically.

**6. When would you use an abstract class and when an interface?**

Use an abstract class when related classes share state or part of an implementation and form a clear is-a hierarchy. Use an interface to define a capability that unrelated classes can implement, or when a class needs to take on several roles. A class can implement many interfaces but extend only one class.

*Strong answer signals:* Decides from shared state versus contract, and knows that modern Java interfaces can have default methods but still no instance state.

**7. Why does Java not support multiple inheritance of classes?**

Because of the diamond problem: if two parent classes provide the same method or field, it is ambiguous which the child inherits, and state could be duplicated. Java allows multiple inheritance of type through interfaces instead. When two interfaces provide the same default method, the implementing class must override it to resolve the conflict.

*Strong answer signals:* Explains the ambiguity concretely and covers the default-method conflict rule.

**8. Why is composition often preferred over inheritance?**

Inheritance couples a subclass to its parent's implementation, exposes the entire parent interface whether wanted or not, and is fixed at compile time. Composition depends only on a component's interface, can be changed at run time and is easier to test. Inheritance is still appropriate for a true is-a relationship where the subtype is fully substitutable.

*Strong answer signals:* Mentions the fragile base class problem and gives a case where inheritance is the right choice.

**9. What is the contract between equals and hashCode?**

Objects that are equal according to `equals` must return the same `hashCode`. Unequal objects may share a hash code, though fewer collisions means better performance. If only `equals` is overridden, hash-based collections such as `HashMap` and `HashSet` will fail to find objects that are logically equal.

*Strong answer signals:* Describes the specific failure in a hash map and advises against using mutable fields in the hash of a key.

**10. What is an immutable class and how do you create one?**

An immutable object's state cannot change after construction. Make the class final, make fields private and final, provide no mutators, defensively copy mutable inputs and never return internal mutable objects. Immutable objects are inherently thread-safe and safe to use as map keys or cache entries.

*Strong answer signals:* Remembers defensive copies of collections and dates, not only the `final` keyword.

**11. What are the SOLID principles?**

Single responsibility: one reason to change. Open/closed: add behaviour by adding code, not editing existing code. Liskov substitution: subtypes must honour the supertype's contract. Interface segregation: small, focused interfaces. Dependency inversion: depend on abstractions rather than concrete classes.

*Strong answer signals:* Gives a violation and a fix for each rather than only expanding the acronym.

**12. Give an example of a Liskov substitution violation.**

`Square extends Rectangle` is the standard one. Code that sets a rectangle's width to 5 and height to 4 expects an area of 20, but a square must keep its sides equal, so one setter silently changes the other dimension and the result is 16. The subtype breaks an expectation the supertype established. Another example is a subclass that throws `UnsupportedOperationException` from an inherited method.

*Strong answer signals:* Frames the violation in terms of broken caller expectations, not just "it feels wrong".

**13. What is the difference between dependency inversion and dependency injection?**

Dependency inversion is a design principle: high-level code and low-level code should both depend on an abstraction. Dependency injection is a technique for supplying a concrete implementation of that abstraction from outside, usually through the constructor. A framework can automate injection, but it is not required.

*Strong answer signals:* Separates principle from mechanism and names testability (substituting a fake) as a concrete benefit.

**14. How do you implement a thread-safe singleton, and what are the drawbacks of singletons?**

In Java, a single-element enum or the initialization-on-demand holder idiom gives lazy, thread-safe creation without explicit locking. Double-checked locking works only if the instance field is volatile. The drawbacks are hidden global state, tight coupling to a concrete class and difficulty substituting a fake in tests; injecting a single shared instance is often a better design.

*Strong answer signals:* Explains why naive lazy initialisation is broken under concurrency and acknowledges the testing cost.

**15. What is the difference between the Factory and Builder patterns?**

A factory decides *which* class to instantiate and hides that choice behind a method returning an interface type. A builder deals with *how* to construct one complex object step by step, especially when there are many optional parameters, and usually produces an immutable result. Use a factory to decouple callers from concrete types and a builder to avoid long, error-prone constructor parameter lists.

*Strong answer signals:* States the problem each solves and does not present them as interchangeable.

**16. Explain the Strategy pattern with an example.**

Strategy puts each variant of an algorithm behind a common interface and lets the context object hold one of them. A checkout that accepts a `DiscountStrategy` can apply no discount, a percentage or a seasonal rule without changing its own code. It replaces conditional chains and follows the open/closed principle.

*Strong answer signals:* Identifies it as composition, and notes that in languages with first-class functions a strategy can be a lambda.

**17. Explain the Observer pattern and where it is used.**

A subject keeps a list of observers and notifies them when something happens, without knowing what they do. It is used in user-interface event listeners, in-process event buses and publish-subscribe designs. It decouples the source of an event from the reactions to it.

*Strong answer signals:* Raises practical issues: listeners that are never removed, exceptions in one observer, and whether notification is synchronous.

**18. How is the Decorator pattern different from inheritance?**

A decorator wraps an object that implements the same interface and adds behaviour around the delegated call. Behaviours can be combined at run time in any order, whereas inheritance would need a subclass for every combination. Java's IO streams are built this way.

*Strong answer signals:* Explains the combinatorial explosion of subclasses that the pattern avoids.

**19. Describe the lifecycle of a thread.**

In Java a thread is NEW until `start` is called, then RUNNABLE. It becomes BLOCKED while waiting for a monitor lock, WAITING after an untimed `wait` or `join`, and TIMED_WAITING after `sleep` or a timed wait. It is TERMINATED when `run` returns or throws.

*Strong answer signals:* Distinguishes BLOCKED from WAITING and knows the difference between `start` and `run`, and between `sleep` and `wait`.

**20. What is a race condition and how do you fix one?**

A race condition is a bug where the result depends on thread timing, typically in read-modify-write or check-then-act sequences on shared state. Fixes are to make the sequence atomic with a lock, use an atomic class, confine the data to one thread or make it immutable. `volatile` alone fixes visibility but not atomicity.

*Strong answer signals:* Shows the interleaving that loses an update and explains precisely what `volatile` does and does not guarantee.

**21. What is the difference between synchronized and ReentrantLock?**

Both give mutual exclusion and are reentrant. `synchronized` is simpler and releases the lock automatically. `ReentrantLock` adds `tryLock`, timed and interruptible acquisition, optional fairness and multiple condition variables, but must be released explicitly in a `finally` block.

*Strong answer signals:* Picks `synchronized` by default and reaches for `ReentrantLock` only for a named feature.

**22. What causes a deadlock and how do you prevent it?**

A deadlock needs mutual exclusion, hold and wait, no preemption and circular wait. In code it usually comes from acquiring the same locks in different orders. Prevent it by acquiring locks in a consistent global order, using timed lock attempts with back-off, reducing lock scope and not calling external code while holding a lock.

*Strong answer signals:* Demonstrates lock ordering on a concrete example such as a transfer between two accounts, and knows how to diagnose a deadlock with a thread dump.

**23. Why use a thread pool, and how do you choose its size?**

A pool reuses threads, bounds the number running at once and queues excess work, which avoids the cost and risk of unbounded thread creation. For CPU-bound tasks a size close to the number of cores is appropriate. For IO-bound tasks a larger pool helps because threads spend most of their time waiting. The queue should be bounded and a rejection policy chosen deliberately.

*Strong answer signals:* Separates CPU-bound from IO-bound sizing and explains what happens when the queue is full.

**24. How would you implement the producer-consumer problem?**

Use a bounded blocking queue: producers call `put`, which blocks when full, and consumers call `take`, which blocks when empty. To build it by hand, guard a buffer with a lock and two conditions (not full, not empty), waiting in a `while` loop and signalling after each change. The bounded buffer provides back-pressure so producers cannot outrun consumers indefinitely.

*Strong answer signals:* Explains the need for `while` around the wait, and covers shutdown, for example with a sentinel value or interruption.

**25. What is the difference between optimistic and pessimistic locking?**

Pessimistic locking takes a lock before working on data, so conflicting operations wait. Optimistic locking does not lock; it records a version when reading and makes the write conditional on the version being unchanged, retrying on failure. Optimistic suits low contention and long gaps between read and write; pessimistic suits high contention where retries would be wasteful.

*Strong answer signals:* Gives both an in-memory example (compare-and-swap) and a database example (version column), and chooses based on the expected conflict rate.
