# LRU Cache

Level: beginner. Patterns: hash map + doubly linked list, sentinel nodes, Decorator (thread-safe wrapper).

Code: [lru_cache.py](lru_cache.py) | Tests: [test_lru_cache.py](test_lru_cache.py) | Back to the [LLD index](../README.md)

## Requirements

### Functional

- Fixed capacity given at construction; a non-positive or non-integer capacity is rejected.
- `get(key)` returns the value and marks the key most recently used; a miss returns a default and changes nothing.
- `put(key, value)` inserts or updates and marks the key most recently used.
  - Updating an existing key replaces the value and never evicts.
  - Inserting a new key into a full cache evicts the least recently used entry first.
- `get` and `put` run in O(1).
- The linked list is written by hand; `OrderedDict` and `functools.lru_cache` are not used.
- A thread-safe variant is available for shared use.

### Out of scope

- Time-to-live expiry, size-in-bytes limits, weighted entries.
- Other eviction policies (LFU, ARC) and distributed caching.
- Persistence and cache statistics.

## Core entities

| Entity | Responsibility |
| --- | --- |
| `_Node` | Doubly linked list node holding `key`, `value`, `prev`, `next`. The key is stored so eviction can delete the map entry. |
| `LRUCache` | Owns the `dict` from key to node and the list ordered from most to least recently used. |
| `ThreadSafeLRUCache` | Wraps an `LRUCache` and serialises every call with one lock. |

## Class diagram

```mermaid
classDiagram
    class LRUCache {
        -dict map
        -Node head
        -Node tail
        -int capacity
        +get(key, default) value
        +put(key, value)
        +peek(key, default) value
        +delete(key) bool
        +clear()
        +keys() list
    }
    class Node {
        +key
        +value
        +prev Node
        +next Node
    }
    class ThreadSafeLRUCache {
        -RLock lock
        +get(key, default) value
        +put(key, value)
        +get_or_compute(key, loader) value
        +delete(key) bool
        +keys() list
    }
    LRUCache o-- Node : map and list
    Node --> Node : prev and next
    ThreadSafeLRUCache *-- LRUCache : wraps
```

## Main flow

```mermaid
sequenceDiagram
    participant C as Caller
    participant L as LRUCache
    participant M as dict
    participant Q as LinkedList
    C->>L: put(key, value)
    L->>M: lookup key
    alt key exists
        L->>Q: update value, move node to front
    else new key
        opt cache is full
            L->>Q: unlink node before tail
            L->>M: delete evicted key
        end
        L->>M: store key to node
        L->>Q: insert node after head
    end
    C->>L: get(key)
    L->>M: lookup key
    alt hit
        L->>Q: move node to front
        L-->>C: value
    else miss
        L-->>C: default
    end
```

## Key design decisions and trade-offs

| Decision | Pattern | Why | Trade-off |
| --- | --- | --- | --- |
| `dict` plus doubly linked list | Composite data structure | The map gives O(1) lookup; the list gives O(1) reordering and O(1) removal of the oldest entry. Neither structure alone does both. | Two structures must be kept in sync; each entry costs one node object and two pointers. |
| Doubly, not singly, linked | - | Unlinking a node from the middle needs its predecessor in O(1). | One extra pointer per entry. |
| Sentinel `head` and `tail` nodes | Sentinel | Every real node always has a neighbour on both sides, so insert and unlink have no `None` branches. This removes the most common bug class in this problem. | Two permanent dummy nodes. |
| Node stores its key | - | When the tail node is evicted, the key is needed to delete the map entry. | Key is referenced twice. |
| Miss returns `default`, not an exception | - | Mirrors `dict.get`; `None` values are cacheable and distinguishable through `in` or an explicit default. | Callers who need "miss vs stored None" must pass a sentinel default. |
| `peek` and `in` do not touch recency | - | Monitoring and tests can inspect without disturbing eviction order. | Slightly larger API. |
| Thread safety in a separate wrapper | Decorator | Single-threaded users pay no locking cost; the core class stays easy to reason about. | Two classes; compound operations need a dedicated method such as `get_or_compute`. |
| Optional `on_evict` callback | Observer (single listener) | Lets the owner release resources or write back dirty entries. | The callback runs inside `put`; with the thread-safe wrapper it runs under the lock and must be quick. |

## Complexity

| Operation | Time | Space |
| --- | --- | --- |
| `get`, `put`, `peek`, `delete` | O(1) average (hash map) | O(1) |
| `keys` | O(n) | O(n) |
| Whole cache | - | O(capacity) |

## Concurrency considerations

- Even `get` is a write: it relinks nodes. A reader-writer lock therefore does not help; `ThreadSafeLRUCache` uses a single mutex around every operation.
- Without the lock, two threads relinking at once can produce a node that is in the map but not in the list (or a cycle in the list), which breaks eviction permanently. The stress test in [test_lru_cache.py](test_lru_cache.py) runs eight threads and then checks that the list and the map still agree.
- `get_or_compute` holds the lock while calling the loader so a missing key is computed exactly once. That is the right default for cheap loaders; a slow loader blocks every other key.
- To scale beyond one lock, shard: keep `N` independent caches and route by `hash(key) % N`. Recency becomes per-shard, which is an accepted approximation.
- The lock is an `RLock` so an `on_evict` callback may call back into the same cache without deadlocking.

## How an interviewer extends this

| Follow-up | How the design accommodates it |
| --- | --- |
| Add TTL expiry | Store an expiry timestamp on the node and inject a clock; `get` treats an expired node as a miss and unlinks it. |
| LFU instead of LRU | Keep the map; replace the single list with one list per frequency plus a `min_freq` counter. The node and sentinel code is reused. |
| Capacity in bytes | Track a running size, and evict in a loop until the new entry fits instead of evicting once. |
| Avoid computing the same missing key twice | Already provided by `get_or_compute`; for slow loaders, store a per-key future so other keys are not blocked. |
| Hit and miss metrics | Count inside `get`; the wrapper already serialises access so plain integers are safe. |
| Distributed cache | Use this class as the per-node store and add consistent hashing in front to pick the node. |

## Run the tests

From the repository root:

```bash
.venv/bin/pytest content/system-design/lld-machine-coding/lru-cache -q
```
