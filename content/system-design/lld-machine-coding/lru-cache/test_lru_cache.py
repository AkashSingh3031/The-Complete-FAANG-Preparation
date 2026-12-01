"""Tests for the LRU cache, including a multi-threaded stress test."""

import sys
import threading
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))

from lru_cache import LRUCache, ThreadSafeLRUCache  # noqa: E402


def test_get_returns_stored_value_and_default_on_miss() -> None:
    cache: LRUCache[str, int] = LRUCache(2)
    cache.put("a", 1)
    assert cache.get("a") == 1
    assert cache.get("missing") is None
    assert cache.get("missing", -1) == -1


@pytest.mark.parametrize("capacity", [0, -1, -100])
def test_non_positive_capacity_is_rejected(capacity: int) -> None:
    with pytest.raises(ValueError):
        LRUCache(capacity)
    with pytest.raises(ValueError):
        ThreadSafeLRUCache(capacity)


@pytest.mark.parametrize("capacity", [1.5, "3", None, True])
def test_non_integer_capacity_is_rejected(capacity: object) -> None:
    with pytest.raises(TypeError):
        LRUCache(capacity)  # type: ignore[arg-type]


def test_evicts_least_recently_used_on_overflow() -> None:
    cache: LRUCache[str, int] = LRUCache(2)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("c", 3)
    assert "a" not in cache
    assert cache.keys() == ["c", "b"]
    assert len(cache) == 2


def test_get_refreshes_recency() -> None:
    cache: LRUCache[str, int] = LRUCache(2)
    cache.put("a", 1)
    cache.put("b", 2)
    assert cache.get("a") == 1
    cache.put("c", 3)
    assert "b" not in cache
    assert cache.keys() == ["c", "a"]


def test_updating_existing_key_replaces_value_without_evicting() -> None:
    cache: LRUCache[str, int] = LRUCache(2)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("a", 10)
    assert len(cache) == 2
    assert cache.keys() == ["a", "b"]
    cache.put("c", 3)
    assert "b" not in cache
    assert cache.get("a") == 10


def test_eviction_order_is_fifo_without_reads() -> None:
    evicted: list[tuple[int, str]] = []
    cache: LRUCache[int, str] = LRUCache(3, on_evict=lambda k, v: evicted.append((k, v)))
    for i in range(6):
        cache.put(i, str(i))
    assert evicted == [(0, "0"), (1, "1"), (2, "2")]
    assert cache.keys() == [5, 4, 3]


def test_capacity_one() -> None:
    cache: LRUCache[str, int] = LRUCache(1)
    cache.put("a", 1)
    cache.put("a", 2)
    assert cache.get("a") == 2
    cache.put("b", 3)
    assert cache.keys() == ["b"]
    assert cache.get("a") is None


def test_peek_and_contains_do_not_change_recency() -> None:
    cache: LRUCache[str, int] = LRUCache(2)
    cache.put("a", 1)
    cache.put("b", 2)
    assert cache.peek("a") == 1
    assert "a" in cache
    assert cache.get("zzz") is None
    cache.put("c", 3)
    assert "a" not in cache


def test_delete_and_clear() -> None:
    cache: LRUCache[str, int] = LRUCache(3)
    for key, value in (("a", 1), ("b", 2), ("c", 3)):
        cache.put(key, value)
    assert cache.delete("b") is True
    assert cache.delete("b") is False
    assert cache.keys() == ["c", "a"]
    cache.put("d", 4)
    assert len(cache) == 3
    cache.clear()
    assert len(cache) == 0
    assert cache.keys() == []
    cache.put("e", 5)
    assert cache.keys() == ["e"]


def test_none_and_falsy_values_are_cacheable() -> None:
    cache: LRUCache[str, object] = LRUCache(2)
    cache.put("none", None)
    cache.put("zero", 0)
    assert "none" in cache
    assert cache.get("none", "default") is None
    assert cache.get("zero", "default") == 0


def test_thread_safe_wrapper_matches_single_threaded_semantics() -> None:
    cache: ThreadSafeLRUCache[str, int] = ThreadSafeLRUCache(2)
    cache.put("a", 1)
    cache.put("b", 2)
    assert cache.get("a") == 1
    cache.put("c", 3)
    assert "b" not in cache
    assert cache.keys() == ["c", "a"]
    assert cache.delete("a") is True
    assert len(cache) == 1
    assert cache.capacity == 2


def test_concurrent_access_keeps_structure_consistent() -> None:
    capacity, threads, ops = 64, 8, 3000
    cache: ThreadSafeLRUCache[int, int] = ThreadSafeLRUCache(capacity)
    errors: list[BaseException] = []
    start = threading.Barrier(threads)

    def worker(seed: int) -> None:
        try:
            start.wait()
            for i in range(ops):
                key = (seed * 31 + i * 7) % 200
                cache.put(key, key * 2)
                value = cache.get((key + seed) % 200)
                if value is not None and value % 2 != 0:
                    raise AssertionError("corrupted value")
                if i % 50 == 0:
                    cache.delete(key)
        except BaseException as exc:  # surfaced to the main thread below
            errors.append(exc)

    pool = [threading.Thread(target=worker, args=(n,)) for n in range(threads)]
    for thread in pool:
        thread.start()
    for thread in pool:
        thread.join()

    assert errors == []
    keys = cache.keys()
    assert len(keys) == len(cache) <= capacity
    assert len(set(keys)) == len(keys)
    assert all(cache.get(key) == key * 2 for key in keys)


def test_get_or_compute_runs_loader_once_per_key_under_contention() -> None:
    cache: ThreadSafeLRUCache[str, int] = ThreadSafeLRUCache(4)
    calls: list[str] = []
    results: list[int] = []
    start = threading.Barrier(16)

    def loader(key: str) -> int:
        calls.append(key)
        return len(key)

    def worker() -> None:
        start.wait()
        results.append(cache.get_or_compute("hello", loader))

    pool = [threading.Thread(target=worker) for _ in range(16)]
    for thread in pool:
        thread.start()
    for thread in pool:
        thread.join()

    assert calls == ["hello"]
    assert results == [5] * 16
