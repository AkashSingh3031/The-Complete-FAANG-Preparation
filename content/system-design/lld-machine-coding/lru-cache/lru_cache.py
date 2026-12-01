"""LRU cache with O(1) ``get``/``put`` built on a hash map plus a hand-written
doubly linked list, and a lock-based thread-safe wrapper.

The list is ordered from most recently used (right after ``head``) to least
recently used (right before ``tail``). Two sentinel nodes remove every
``None`` check from the pointer surgery.
"""

from __future__ import annotations

import threading
from typing import Callable, Generic, Hashable, Iterator, TypeVar

K = TypeVar("K", bound=Hashable)
V = TypeVar("V")
D = TypeVar("D")

EvictionCallback = Callable[[K, V], None]


class _Node(Generic[K, V]):
    """Doubly linked list node holding one cache entry."""

    __slots__ = ("key", "value", "prev", "next")

    def __init__(self, key: K | None = None, value: V | None = None) -> None:
        self.key = key
        self.value = value
        self.prev: _Node[K, V] | None = None
        self.next: _Node[K, V] | None = None


class LRUCache(Generic[K, V]):
    """Fixed-capacity cache that evicts the least recently used entry.

    Not thread-safe on its own; use :class:`ThreadSafeLRUCache` when the
    cache is shared between threads.
    """

    def __init__(
        self, capacity: int, on_evict: EvictionCallback[K, V] | None = None
    ) -> None:
        if isinstance(capacity, bool) or not isinstance(capacity, int):
            raise TypeError("capacity must be an int")
        if capacity <= 0:
            raise ValueError("capacity must be a positive integer")
        self._capacity = capacity
        self._on_evict = on_evict
        self._map: dict[K, _Node[K, V]] = {}
        self._head: _Node[K, V] = _Node()
        self._tail: _Node[K, V] = _Node()
        self._head.next = self._tail
        self._tail.prev = self._head

    @property
    def capacity(self) -> int:
        """Maximum number of entries."""
        return self._capacity

    def get(self, key: K, default: D | None = None) -> V | D | None:
        """Return the value for ``key`` and mark it most recently used.

        Returns ``default`` on a miss; a miss does not change recency order.
        """
        node = self._map.get(key)
        if node is None:
            return default
        self._move_to_front(node)
        return node.value

    def put(self, key: K, value: V) -> None:
        """Insert or update ``key`` and mark it most recently used.

        Updating an existing key never evicts. Inserting a new key into a
        full cache evicts the least recently used entry first.
        """
        node = self._map.get(key)
        if node is not None:
            node.value = value
            self._move_to_front(node)
            return
        if len(self._map) >= self._capacity:
            self._evict_lru()
        node = _Node(key, value)
        self._map[key] = node
        self._add_to_front(node)

    def peek(self, key: K, default: D | None = None) -> V | D | None:
        """Return the value for ``key`` without touching recency order."""
        node = self._map.get(key)
        return default if node is None else node.value

    def delete(self, key: K) -> bool:
        """Remove ``key``; return whether it was present."""
        node = self._map.pop(key, None)
        if node is None:
            return False
        self._unlink(node)
        return True

    def clear(self) -> None:
        """Drop every entry without invoking the eviction callback."""
        self._map.clear()
        self._head.next = self._tail
        self._tail.prev = self._head

    def keys(self) -> list[K]:
        """Keys ordered from most to least recently used."""
        return list(self)

    def __iter__(self) -> Iterator[K]:
        node = self._head.next
        while node is not None and node is not self._tail:
            yield node.key  # type: ignore[misc]
            node = node.next

    def __len__(self) -> int:
        return len(self._map)

    def __contains__(self, key: object) -> bool:
        return key in self._map

    # ------------------------------------------------------------ list ops
    def _unlink(self, node: _Node[K, V]) -> None:
        prev_node, next_node = node.prev, node.next
        assert prev_node is not None and next_node is not None
        prev_node.next = next_node
        next_node.prev = prev_node
        node.prev = node.next = None

    def _add_to_front(self, node: _Node[K, V]) -> None:
        first = self._head.next
        assert first is not None
        node.prev = self._head
        node.next = first
        self._head.next = node
        first.prev = node

    def _move_to_front(self, node: _Node[K, V]) -> None:
        if self._head.next is node:
            return
        self._unlink(node)
        self._add_to_front(node)

    def _evict_lru(self) -> None:
        lru = self._tail.prev
        assert lru is not None and lru is not self._head
        self._unlink(lru)
        del self._map[lru.key]  # type: ignore[arg-type]
        if self._on_evict is not None:
            self._on_evict(lru.key, lru.value)  # type: ignore[arg-type]


class ThreadSafeLRUCache(Generic[K, V]):
    """Decorator around :class:`LRUCache` that serialises every operation.

    A single mutex is required even for reads because ``get`` mutates the
    recency list. ``get_or_compute`` holds the lock while computing so the
    loader runs at most once per missing key.
    """

    def __init__(
        self, capacity: int, on_evict: EvictionCallback[K, V] | None = None
    ) -> None:
        self._cache: LRUCache[K, V] = LRUCache(capacity, on_evict)
        self._lock = threading.RLock()

    @property
    def capacity(self) -> int:
        """Maximum number of entries."""
        return self._cache.capacity

    def get(self, key: K, default: D | None = None) -> V | D | None:
        """Thread-safe :meth:`LRUCache.get`."""
        with self._lock:
            return self._cache.get(key, default)

    def put(self, key: K, value: V) -> None:
        """Thread-safe :meth:`LRUCache.put`."""
        with self._lock:
            self._cache.put(key, value)

    def get_or_compute(self, key: K, loader: Callable[[K], V]) -> V:
        """Return the cached value, computing and storing it on a miss."""
        with self._lock:
            if key in self._cache:
                return self._cache.get(key)  # type: ignore[return-value]
            value = loader(key)
            self._cache.put(key, value)
            return value

    def delete(self, key: K) -> bool:
        """Thread-safe :meth:`LRUCache.delete`."""
        with self._lock:
            return self._cache.delete(key)

    def keys(self) -> list[K]:
        """Snapshot of keys from most to least recently used."""
        with self._lock:
            return self._cache.keys()

    def __len__(self) -> int:
        with self._lock:
            return len(self._cache)

    def __contains__(self, key: object) -> bool:
        with self._lock:
            return key in self._cache
