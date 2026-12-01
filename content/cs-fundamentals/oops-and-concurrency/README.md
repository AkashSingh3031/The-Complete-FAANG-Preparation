# OOP and Concurrency

Object-oriented design questions test whether you can structure code so that it is easy to change: where state lives, what depends on what, and which abstraction fits a requirement. Concurrency questions test whether you can reason about shared state when several threads run at once. For SDE-1/SDE-2 roles expect the four pillars, abstract class vs interface, SOLID, a few design patterns, race conditions, locks and deadlock. Senior rounds ask you to justify design choices and to find the bug in concurrent code.

**How to use this page:** *Beginner* - read sections 1 to 3 and questions 1 to 9. *Intermediate* - add sections 4 to 8 (SOLID, patterns, threads, locks, deadlock) and questions 10 to 20. *Experienced* - focus on sections 5 and 7 to 10 and questions 21 to 25, and practise explaining trade-offs rather than definitions.

All code examples are in Java. The ideas apply equally to C++, Python, C# and Kotlin.

## Contents

1. [The four pillars](#1-the-four-pillars)
2. [Overloading, overriding, abstract classes and interfaces](#2-overloading-overriding-abstract-classes-and-interfaces)
3. [Composition vs inheritance](#3-composition-vs-inheritance)
4. [SOLID principles](#4-solid-principles)
5. [Design patterns](#5-design-patterns)
6. [Threads and their lifecycle](#6-threads-and-their-lifecycle)
7. [Race conditions and locks](#7-race-conditions-and-locks)
8. [Deadlock](#8-deadlock)
9. [Thread pools and producer-consumer](#9-thread-pools-and-producer-consumer)
10. [Immutability and optimistic vs pessimistic locking](#10-immutability-and-optimistic-vs-pessimistic-locking)
11. [Top 25 Interview Questions](#top-25-interview-questions)
12. [Further reading in this folder](#further-reading-in-this-folder)

## 1. The four pillars

A **class** is a blueprint that defines state (fields) and behaviour (methods). An **object** is an instance of a class with its own state. Object-oriented programming organises a program as objects that collaborate by calling each other's methods.

### Encapsulation

Keep state private and expose only operations that keep the object valid. Callers cannot put the object into an illegal state, and the internal representation can change without affecting them.

```java
class BankAccount {
    private long balanceInCents;

    void deposit(long amountInCents) {
        if (amountInCents <= 0) {
            throw new IllegalArgumentException("Deposit must be positive");
        }
        balanceInCents += amountInCents;
    }

    long getBalanceInCents() {
        return balanceInCents;
    }
}
```

There is no setter for the balance: the only way to change it is through an operation that enforces the rule.

### Abstraction

Expose *what* an object does and hide *how* it does it. Callers depend on a small contract, not on a concrete implementation.

```java
interface Notifier {
    void send(String recipient, String message);
}

class EmailNotifier implements Notifier {
    @Override
    public void send(String recipient, String message) {
        System.out.println("Email to " + recipient + ": " + message);
    }
}
```

Code that needs to notify a user depends only on `Notifier` and does not change when an SMS implementation is added.

### Inheritance

A subclass reuses and extends the state and behaviour of a superclass. It models an "is-a" relationship: a `Circle` is a `Shape`.

```java
abstract class Shape {
    private final String name;

    Shape(String name) { this.name = name; }

    String getName() { return name; }

    abstract double area();
}

class Circle extends Shape {
    private final double radius;

    Circle(double radius) {
        super("Circle");
        this.radius = radius;
    }

    @Override
    double area() { return Math.PI * radius * radius; }
}

class Rectangle extends Shape {
    private final double width;
    private final double height;

    Rectangle(double width, double height) {
        super("Rectangle");
        this.width = width;
        this.height = height;
    }

    @Override
    double area() { return width * height; }
}
```

Both subclasses inherit `name` and `getName()` and supply their own `area()`.

### Polymorphism

The same call behaves differently depending on the actual type of the object. Code written against the base type works with every subtype, including ones added later.

```java
import java.util.List;

class ShapeDemo {
    public static void main(String[] args) {
        List<Shape> shapes = List.of(new Circle(1.0), new Rectangle(2.0, 3.0));
        for (Shape shape : shapes) {
            System.out.println(shape.getName() + " area = " + shape.area());
        }
    }
}
```

The loop never checks the concrete type; `shape.area()` is dispatched to the right implementation at run time.

```mermaid
classDiagram
    class Shape {
        <<abstract>>
        -String name
        +getName() String
        +area() double
    }
    class Circle {
        -double radius
        +area() double
    }
    class Rectangle {
        -double width
        -double height
        +area() double
    }
    Shape <|-- Circle
    Shape <|-- Rectangle
```

| Pillar | One-line meaning | Main benefit |
| --- | --- | --- |
| Encapsulation | Hide state behind methods that enforce the rules | Objects stay valid; internals can change freely |
| Abstraction | Depend on a contract, not on an implementation | Less coupling, easier substitution and testing |
| Inheritance | A subtype reuses and specialises a supertype | Code reuse and a common base type |
| Polymorphism | One call, behaviour chosen by the object's actual type | New types can be added without changing callers |

Encapsulation and abstraction are often confused. Encapsulation is about *protecting state* inside one class. Abstraction is about *what is exposed* to the outside: the level of detail a caller has to know.

## 2. Overloading, overriding, abstract classes and interfaces

| Aspect | Overloading | Overriding |
| --- | --- | --- |
| Definition | Same method name, different parameter list, in the same class | Subclass provides a new implementation of an inherited method with the same signature |
| Resolved | At compile time, from the declared types of the arguments | At run time, from the actual type of the object |
| Return type | Can differ, but a different return type alone is not enough | Same type or a subtype (covariant return) |
| Access level | Any | Cannot be more restrictive than the overridden method |
| Kind of polymorphism | Compile-time (static) | Run-time (dynamic) |

In Java, `static`, `private` and `final` methods cannot be overridden. A static method with the same signature in a subclass *hides* the parent's method; which one runs depends on the declared type, not the object.

| Aspect | Abstract class | Interface |
| --- | --- | --- |
| Purpose | Shared base for closely related classes | A capability that unrelated classes can provide |
| Instance state | Can have fields of any kind | No instance fields; only constants |
| Constructors | Yes | No |
| Method bodies | Abstract and concrete methods | Abstract methods, plus `default`, `static` and `private` methods in modern Java |
| How many per class | A class extends one | A class implements many |
| Choose when | Subclasses share state or a partial implementation | You need a contract, or a type must play several roles |

Java does not allow a class to extend two classes. This avoids the **diamond problem**: if two parents define the same method or field, it is ambiguous which one the child inherits. A class may implement several interfaces; if two of them supply the same default method, the class must override it and choose explicitly.

## 3. Composition vs inheritance

**Inheritance** expresses "is-a": a `Manager` is an `Employee`. **Composition** expresses "has-a": a `Car` has an `Engine`, held as a field and used through its interface.

| Aspect | Inheritance | Composition |
| --- | --- | --- |
| Relationship | Is-a | Has-a |
| Coupling | Tight: the subclass depends on the parent's implementation details | Loose: depends only on the component's interface |
| Decided | At compile time, fixed for the class | At run time; the component can be swapped |
| Reuse | Inherits everything, wanted or not | Uses only what it delegates to |
| Testing | Harder to isolate from the parent | Easy to substitute a fake component |
| Risk | Fragile base class: a change in the parent can break subclasses | More small classes and delegation code |

"Favor composition over inheritance" is the default advice. Use inheritance only when the subtype can stand in for the supertype everywhere (see Liskov substitution below) and the base class was designed to be extended. The Strategy and Decorator patterns in section 5 are both composition in practice.

Two related terms from UML: **aggregation** is a has-a relationship in which the part can exist without the whole (a team and its players), and **composition** in the strict UML sense is one in which the part's lifetime is bound to the whole (a house and its rooms).

## 4. SOLID principles

| Principle | Statement | Violation | Fix |
| --- | --- | --- | --- |
| Single responsibility | A class should have one reason to change | An `Invoice` class that calculates totals, saves itself to the database and formats a PDF | Split into `Invoice`, `InvoiceRepository` and `InvoicePrinter` |
| Open/closed | Open for extension, closed for modification | A `switch` on shape type inside `areaOf` that must be edited for each new shape | Give `Shape` an `area()` method that each new shape implements |
| Liskov substitution | A subtype must be usable wherever its supertype is expected | `Square extends Rectangle` where setting the width also changes the height, breaking code that expects them to be independent | Do not inherit; model both as separate implementations of `Shape` |
| Interface segregation | Clients should not depend on methods they do not use | A `Machine` interface with `print`, `scan` and `fax` forces a basic printer to implement methods it cannot support | Split into `Printer`, `Scanner` and `Fax` interfaces |
| Dependency inversion | Depend on abstractions, not on concrete classes | `OrderService` creates a `MySqlOrderRepository` with `new` inside its constructor | `OrderService` accepts an `OrderRepository` interface through its constructor |

**Dependency inversion** is the principle. **Dependency injection** is the technique that implements it: an object receives its collaborators from outside, usually through its constructor, instead of constructing them itself.

## 5. Design patterns

A design pattern is a named, reusable solution to a recurring design problem. In an interview, state the problem the pattern solves before describing its structure.

| Pattern | Category | Use it when | Watch out for |
| --- | --- | --- | --- |
| Singleton | Creational | Exactly one instance must exist, such as a configuration registry | Hidden global state, harder testing |
| Factory | Creational | The caller should not know which concrete class is created | An extra layer when there is only one implementation |
| Builder | Creational | An object has many optional parameters or must be built step by step | Verbose for small objects |
| Strategy | Behavioural | An algorithm must be selectable or replaceable at run time | Many tiny classes; a lambda is often enough |
| Observer | Behavioural | Several objects must react when another object changes | Update order, forgotten unsubscriptions causing leaks |
| Decorator | Structural | Behaviour must be added to objects in combinations without subclassing each combination | Deep wrapper chains are hard to debug |

### Singleton

```java
enum AppConfig {
    INSTANCE;

    private final String region = "ap-south-1";

    String region() { return region; }
}
```

An `enum` with one constant is the simplest thread-safe singleton in Java: the JVM creates it once, and it is safe against reflection and serialization tricks. Lazy alternatives are the initialization-on-demand holder idiom, or double-checked locking, which is only correct when the instance field is `volatile`.

### Factory

A factory method returns an interface type and hides which concrete class it instantiated, so callers never write `new ConcreteClass()`. For example, a `ParserFactory.forFileName(name)` method can return a `JsonParser` or a `CsvParser` behind a common `Parser` interface, and supporting a new format means changing only the factory. The standard library uses the same idea in `Executors.newFixedThreadPool(n)`, which returns an `ExecutorService` without exposing the implementing class.

### Builder

A builder collects construction parameters through named methods and creates the object in a final `build()` call. It replaces constructors with long parameter lists, makes optional values explicit and usually produces an immutable object. The JDK's HTTP client is a typical example:

```java
import java.net.URI;
import java.net.http.HttpRequest;
import java.time.Duration;

class BuilderDemo {
    static HttpRequest healthCheck() {
        return HttpRequest.newBuilder()
                .uri(URI.create("https://example.com/health"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build();
    }
}
```

### Strategy

```java
interface DiscountStrategy {
    double apply(double amount);
}

class NoDiscount implements DiscountStrategy {
    @Override
    public double apply(double amount) { return amount; }
}

class PercentageDiscount implements DiscountStrategy {
    private final double percent;

    PercentageDiscount(double percent) { this.percent = percent; }

    @Override
    public double apply(double amount) { return amount * (1 - percent / 100.0); }
}

class Checkout {
    private final DiscountStrategy discount;

    Checkout(DiscountStrategy discount) { this.discount = discount; }

    double total(double amount) { return discount.apply(amount); }
}
```

```mermaid
classDiagram
    class Checkout {
        -DiscountStrategy discount
        +total(double amount) double
    }
    class DiscountStrategy {
        <<interface>>
        +apply(double amount) double
    }
    class NoDiscount {
        +apply(double amount) double
    }
    class PercentageDiscount {
        -double percent
        +apply(double amount) double
    }
    Checkout o-- DiscountStrategy : uses
    DiscountStrategy <|.. NoDiscount
    DiscountStrategy <|.. PercentageDiscount
```

`Checkout` never changes when a new discount rule is added. This replaces an `if`/`else` chain over discount types.

### Observer

```java
import java.util.ArrayList;
import java.util.List;

interface OrderListener {
    void onOrderPlaced(String orderId);
}

class OrderService {
    private final List<OrderListener> listeners = new ArrayList<>();

    void subscribe(OrderListener listener) { listeners.add(listener); }

    void placeOrder(String orderId) {
        for (OrderListener listener : listeners) {
            listener.onOrderPlaced(orderId);
        }
    }
}
```

`OrderService` does not know who is listening. Email, inventory and analytics components subscribe independently, for example `service.subscribe(id -> System.out.println("Email sent for " + id))`.

### Decorator

A decorator implements the same interface as the object it wraps and adds behaviour before or after delegating to it. Because decorators can be stacked in any combination at run time, you avoid writing a subclass for every combination of features. Java IO is built this way: `new BufferedReader(new InputStreamReader(System.in))` wraps a byte stream in a character decoder and then adds buffering, and each layer is still a `Reader` to its caller.


## 6. Threads and their lifecycle

A **thread** is an independent path of execution within a process. Threads of one process share the heap, so they can exchange data cheaply, but any shared mutable data needs coordination. **Concurrency** means several tasks make progress during the same period, possibly by interleaving on one core. **Parallelism** means tasks literally run at the same instant on different cores.

Java defines six thread states:

```mermaid
stateDiagram-v2
    [*] --> NEW
    NEW --> RUNNABLE: start
    RUNNABLE --> BLOCKED: waiting to enter a synchronized block
    BLOCKED --> RUNNABLE: monitor lock acquired
    RUNNABLE --> WAITING: wait or join without timeout
    WAITING --> RUNNABLE: notified or joined thread finished
    RUNNABLE --> TIMED_WAITING: sleep or wait with timeout
    TIMED_WAITING --> RUNNABLE: timeout elapsed or notified
    RUNNABLE --> TERMINATED: run method returns or throws
    TERMINATED --> [*]
```

- `RUNNABLE` covers both "ready to run" and "currently running"; the operating system decides which.
- A thread woken from `wait()` must reacquire the monitor lock before it continues, so it may pass through `BLOCKED` first.
- Calling `start()` creates a new thread that executes `run()`. Calling `run()` directly just executes the method on the current thread.
- `sleep()` pauses the thread without releasing any locks. `wait()` releases the monitor it is called on and must be called while holding it.

## 7. Race conditions and locks

A **race condition** occurs when the outcome depends on how the operations of several threads interleave. The classic case is a check-then-act or read-modify-write sequence on shared state.

```mermaid
sequenceDiagram
    participant A as Thread A
    participant M as Shared count
    participant B as Thread B
    A->>M: read count, gets 5
    B->>M: read count, gets 5
    A->>M: write 6
    B->>M: write 6
    Note over M: Two increments ran but count is 6, not 7
```

```java
import java.util.concurrent.atomic.AtomicInteger;

class UnsafeCounter {
    private int count;

    void increment() { count++; } // read, add, write: three steps, not atomic

    int get() { return count; }
}

class SynchronizedCounter {
    private int count;

    synchronized void increment() { count++; }

    synchronized int get() { return count; }
}

class AtomicCounter {
    private final AtomicInteger count = new AtomicInteger();

    void increment() { count.incrementAndGet(); }

    int get() { return count.get(); }
}
```

Thread safety has two parts:

- **Atomicity** - a compound action happens as one indivisible step.
- **Visibility** - a value written by one thread is actually seen by others. Without synchronization, a thread may keep working with a stale value.

| Tool | Atomic compound actions | Visibility | Blocks | Use for |
| --- | --- | --- | --- | --- |
| `synchronized` | Yes | Yes | Yes | General mutual exclusion on a block or method |
| `volatile` | No | Yes | No | A flag or reference written by one thread and read by others |
| Atomic classes such as `AtomicInteger` | Yes, for single-variable updates | Yes | No (compare-and-swap) | Counters and single-variable state |
| `ReentrantLock` | Yes | Yes | Yes | When you need `tryLock`, a timeout, interruptible waits or several conditions |

`volatile` does not make `count++` safe: it guarantees each read sees the latest write, but two threads can still read the same value and both write back the same result.

| Aspect | `synchronized` | `ReentrantLock` |
| --- | --- | --- |
| Release | Automatic when the block exits, even on an exception | Manual: call `unlock()` in a `finally` block |
| Try without waiting, or with a timeout | No | Yes, `tryLock` |
| Interruptible while waiting | No | Yes, `lockInterruptibly` |
| Fairness option | No | Yes |
| Conditions | One wait set per monitor | Several `Condition` objects per lock |

Both are **reentrant**: a thread that already holds the lock can acquire it again without blocking itself.

## 8. Deadlock

A deadlock is a situation in which threads wait for each other forever. It requires four conditions at once: mutual exclusion, hold and wait, no preemption and circular wait. The usual cause in application code is two threads taking the same two locks in opposite order.

```mermaid
flowchart LR
    T1["Thread 1: transfer A to B"] -->|"holds"| LA["Lock on account A"]
    T1 -->|"waits for"| LB["Lock on account B"]
    T2["Thread 2: transfer B to A"] -->|"holds"| LB
    T2 -->|"waits for"| LA
```

The most reliable fix is a **global lock order**: every thread acquires locks in the same order, so a cycle cannot form.

```java
class Account {
    final long id;
    long balance;

    Account(long id, long balance) {
        this.id = id;
        this.balance = balance;
    }
}

class Bank {
    static void transfer(Account from, Account to, long amount) {
        Account first = from.id < to.id ? from : to;
        Account second = from.id < to.id ? to : from;
        synchronized (first) {
            synchronized (second) {
                from.balance -= amount;
                to.balance += amount;
            }
        }
    }
}
```

Other techniques: acquire with `tryLock` and a timeout, releasing everything and retrying on failure; hold locks for as short a time as possible; never call unknown code (callbacks, listeners) while holding a lock; prefer a single coarse lock or lock-free structures when contention is low.

**Livelock** is when threads keep reacting to each other and retrying without progress. **Starvation** is when a thread never gets the lock or CPU time because others are always chosen first.

## 9. Thread pools and producer-consumer

Creating a thread for every task is expensive and unbounded: under load the process runs out of memory or spends its time context switching. A **thread pool** keeps a fixed set of worker threads that take tasks from a queue. It reuses threads, limits concurrency and gives one place to control queueing and rejection.

Java's `ThreadPoolExecutor` handles a submitted task in this order:

```mermaid
flowchart TD
    Submit["Task submitted"] --> Core{"Fewer threads than core pool size"}
    Core -->|"yes"| NewCore["Start a new worker thread for the task"]
    Core -->|"no"| Queue{"Queue has space"}
    Queue -->|"yes"| Enqueue["Add task to the queue"]
    Queue -->|"no"| Max{"Fewer threads than maximum pool size"}
    Max -->|"yes"| NewExtra["Start an extra worker thread"]
    Max -->|"no"| Reject["Apply the rejection policy"]
```

Sizing guidance: for CPU-bound work, use about as many threads as there are cores, since more threads only add context switches. For IO-bound work, more threads than cores are useful because most of them are waiting at any moment. Always use a bounded queue in production so that overload turns into rejection or back-pressure rather than unbounded memory growth.

**Producer-consumer.** Producers create work and consumers process it, decoupled by a bounded buffer. A `BlockingQueue` handles the waiting: `put` blocks when the queue is full and `take` blocks when it is empty.

```java
import java.util.concurrent.ArrayBlockingQueue;
import java.util.concurrent.BlockingQueue;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;

class ProducerConsumerDemo {
    private static final int STOP = -1;

    public static void main(String[] args) throws InterruptedException {
        BlockingQueue<Integer> queue = new ArrayBlockingQueue<>(2);
        ExecutorService pool = Executors.newFixedThreadPool(2);

        pool.execute(() -> {
            try {
                for (int item = 1; item <= 5; item++) {
                    queue.put(item);
                }
                queue.put(STOP);
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            }
        });

        pool.execute(() -> {
            try {
                int item = queue.take();
                while (item != STOP) {
                    System.out.println("Consumed " + item);
                    item = queue.take();
                }
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            }
        });

        pool.shutdown();
        pool.awaitTermination(5, TimeUnit.SECONDS);
    }
}
```

If you implement the buffer yourself with `wait` and `notifyAll`, the waiting condition must be checked in a `while` loop, not an `if`, because a thread can wake up when the condition is no longer true.

## 10. Immutability and optimistic vs pessimistic locking

An **immutable object** cannot change after construction. It can be shared between threads with no locks at all, because there is nothing to race on. To make a class immutable in Java:

- Declare the class `final` so it cannot be subclassed with mutable behaviour.
- Make all fields `private` and `final`, and provide no setters.
- Copy mutable inputs in the constructor and never expose internal mutable objects.
- Return a new object from any "modifying" operation.

```java
import java.util.ArrayList;
import java.util.List;

final class Order {
    private final String id;
    private final List<String> items;

    Order(String id, List<String> items) {
        this.id = id;
        this.items = List.copyOf(items);
    }

    String id() { return id; }

    List<String> items() { return items; }

    Order withItem(String item) {
        List<String> updated = new ArrayList<>(items);
        updated.add(item);
        return new Order(id, updated);
    }
}
```

`List.copyOf` produces an unmodifiable copy, so neither the caller's original list nor the returned list can be used to change the order.

### Optimistic vs pessimistic locking

| Aspect | Pessimistic locking | Optimistic locking |
| --- | --- | --- |
| Assumption | Conflicts are likely | Conflicts are rare |
| Mechanism | Take a lock before reading or changing the data | Read freely, then verify nothing changed at write time |
| In memory | `synchronized`, `ReentrantLock` | Compare-and-swap, as in `AtomicInteger` |
| In a database | `SELECT ... FOR UPDATE` | A version column checked in the `UPDATE` |
| On conflict | The second thread waits | The second update fails and must retry |
| Risks | Deadlocks, reduced throughput under low contention | Many retries and wasted work under high contention |

An optimistic update in SQL reads the row with its version and writes back only if the version is unchanged:

```sql
UPDATE products
SET stock = stock - 1, version = version + 1
WHERE id = 42 AND version = 7;
```

If the statement reports zero rows updated, another transaction changed the row first; reload it and retry or report a conflict.

## Top 25 Interview Questions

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

## Further reading in this folder

- [Object-oriented programming notes (PDF)](object-oriented-programming-notes.pdf) - longer course-style notes
- [C++ tutorial (PDF)](cpp-tutorial-tutorialspoint.pdf) - language reference, including C++ features such as virtual functions, constructors and destructors
- [Software engineering tutorial (PDF)](software-engineering/software-engineering-tutorial.pdf) - software process, design and testing concepts

Related pages: [Operating systems](../operating-systems/README.md), [DBMS and SQL](../dbms-and-sql/README.md), [Computer networks](../computer-networks/README.md).
