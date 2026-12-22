import random

from lfu_cache_implementation import LFUCache


class _ReferenceLFU:
    def __init__(self, capacity):
        self.capacity = capacity
        self.data = {}
        self.freq = {}
        self.tick = 0
        self.last_used = {}

    def get(self, key):
        if key not in self.data:
            return -1
        self.freq[key] += 1
        self.tick += 1
        self.last_used[key] = self.tick
        return self.data[key]

    def put(self, key, value):
        if self.capacity <= 0:
            return
        if key in self.data:
            self.data[key] = value
            self.freq[key] += 1
            self.tick += 1
            self.last_used[key] = self.tick
            return
        if len(self.data) >= self.capacity:
            evict_key = min(
                self.data.keys(), key=lambda k: (self.freq[k], self.last_used[k])
            )
            del self.data[evict_key]
            del self.freq[evict_key]
            del self.last_used[evict_key]
        self.data[key] = value
        self.freq[key] = 1
        self.tick += 1
        self.last_used[key] = self.tick


class TestLFUCache:
    def test_a_classic_eviction_sequence(self):
        cache = LFUCache(2)
        cache.put(1, 1)
        cache.put(2, 2)
        assert cache.get(1) == 1
        cache.put(3, 3)
        assert cache.get(2) == -1
        assert cache.get(3) == 3

    def test_ties_in_frequency_are_broken_by_least_recently_used(self):
        cache = LFUCache(2)
        cache.put(1, 1)
        cache.put(2, 2)
        cache.get(1)
        cache.put(3, 3)
        cache.get(3)
        cache.put(4, 4)
        assert cache.get(1) == -1
        assert cache.get(3) == 3
        assert cache.get(4) == 4

    def test_getting_a_missing_key_returns_negative_one(self):
        cache = LFUCache(2)
        assert cache.get(99) == -1

    def test_a_capacity_of_zero_stores_nothing(self):
        cache = LFUCache(0)
        cache.put(1, 1)
        assert cache.get(1) == -1

    def test_updating_an_existing_key_bumps_its_frequency(self):
        cache = LFUCache(2)
        cache.put(1, 1)
        cache.put(2, 2)
        cache.put(1, 10)
        cache.put(3, 3)
        assert cache.get(2) == -1
        assert cache.get(1) == 10


class TestRandomStressAgainstReferenceImplementation:
    def test_many_random_operation_sequences_match_a_min_scan_reference(self):
        """The core correctness property: the O(1) frequency-
        bucket implementation must match an independent reference
        that scans for the minimum (frequency, last-used-tick)
        pair directly on every eviction, across many random
        sequences of get/put operations and capacities."""
        rng = random.Random(1)
        for _ in range(50):
            capacity = rng.randint(1, 5)
            cache = LFUCache(capacity)
            reference = _ReferenceLFU(capacity)
            for _ in range(150):
                key = rng.randint(0, 6)
                if rng.random() < 0.5:
                    assert cache.get(key) == reference.get(key)
                else:
                    value = rng.randint(0, 100)
                    cache.put(key, value)
                    reference.put(key, value)
