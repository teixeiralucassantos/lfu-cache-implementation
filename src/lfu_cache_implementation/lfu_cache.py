"""An LFU (least-frequently-used) cache with O(1) `get` and
`put` operations, built from scratch via frequency buckets - each
access count groups its keys into its own ordered bucket, so the
globally least-frequently-used key (and, among ties, the least
recently used of those) is always found at the front of the
lowest-frequency bucket without scanning every entry."""

from __future__ import annotations

from collections import OrderedDict

__all__ = ["LFUCache"]


class LFUCache:
    """A fixed-capacity cache that evicts the least-frequently-
    used entry (breaking ties by least-recently-used) when it is
    full and a new key needs to be inserted.

    Three structures work together: `_values` maps each key to
    its stored value; `_frequencies` maps each key to its current
    access count; and `_buckets` maps each frequency count to an
    `OrderedDict` of every key currently at that exact frequency,
    in order from least to most recently touched at that
    frequency. `_min_frequency` tracks the smallest frequency that
    still has at least one key in its bucket, so eviction never
    needs to search for the minimum - it is always already known.
    Whenever a key is accessed (via `get` or an updating `put`),
    it is moved from its current frequency's bucket to the next
    frequency's bucket, and if that move empties the old bucket
    and the old bucket was the minimum, `_min_frequency` advances
    by exactly one (never more, since frequency only ever
    increases by one step at a time).
    """

    def __init__(self, capacity: int) -> None:
        self._capacity = capacity
        self._values: dict[int, int] = {}
        self._frequencies: dict[int, int] = {}
        self._buckets: dict[int, OrderedDict[int, None]] = {}
        self._min_frequency = 0

    def _bump_frequency(self, key: int) -> None:
        frequency = self._frequencies[key]
        self._buckets[frequency].pop(key)

        if not self._buckets[frequency]:
            del self._buckets[frequency]
            if self._min_frequency == frequency:
                self._min_frequency += 1

        new_frequency = frequency + 1
        self._frequencies[key] = new_frequency
        self._buckets.setdefault(new_frequency, OrderedDict())[key] = None

    def get(self, key: int) -> int:
        """Returns the value for `key`, incrementing its access
        frequency. Returns `-1` if `key` is not present, matching
        the classic problem's own convention."""
        if key not in self._values:
            return -1

        self._bump_frequency(key)
        return self._values[key]

    def put(self, key: int, value: int) -> None:
        """Inserts or updates `key` with `value`, incrementing its
        access frequency. If the cache is already at capacity and
        `key` is new, the least-frequently-used entry is evicted
        first (ties broken by least-recently-used)."""
        if self._capacity <= 0:
            return

        if key in self._values:
            self._values[key] = value
            self._bump_frequency(key)
            return

        if len(self._values) >= self._capacity:
            least_used_bucket = self._buckets[self._min_frequency]
            evicted_key, _ = least_used_bucket.popitem(last=False)
            if not least_used_bucket:
                del self._buckets[self._min_frequency]
            del self._values[evicted_key]
            del self._frequencies[evicted_key]

        self._values[key] = value
        self._frequencies[key] = 1
        self._buckets.setdefault(1, OrderedDict())[key] = None
        self._min_frequency = 1
