# lfu-cache-implementation

An LFU (least-frequently-used) cache with O(1) `get` and `put`
operations, built entirely from scratch via frequency buckets.

## Decisions worth knowing

- **Each access-frequency count gets its own bucket**
  (`OrderedDict` of keys currently at that exact frequency), so
  the globally least-frequently-used key - and, among ties, the
  least recently used of those - is always sitting at the front
  of the lowest-frequency bucket. Eviction never needs to scan
  every entry to find it.
- **`_min_frequency` tracks the smallest frequency that still has
  at least one key**, so it is always already known rather than
  recomputed on each eviction. It only ever needs to advance by
  exactly one step at a time: a key's frequency only ever
  increases by one per access, so the old minimum bucket can only
  become empty in favor of the very next frequency up.
- **An `OrderedDict` per bucket gives the tie-break for free**:
  keys within one frequency bucket are kept in least-to-most-
  recently-touched order, so `popitem(last=False)` on eviction
  always removes the correct one without any separate recency
  structure.
- **This is distinct from an LRU cache**, which evicts based only
  on recency; this project evicts based on how *often* a key has
  been accessed, which better protects a popular key from being
  evicted just because something else happened to be touched more
  recently.

## Usage

```python
from lfu_cache_implementation import LFUCache

cache = LFUCache(2)
cache.put(1, 1)
cache.put(2, 2)
cache.get(1)      # 1 (freq(1) becomes 2, freq(2) stays 1)
cache.put(3, 3)   # evicts 2 (the least frequently used)
cache.get(2)      # -1 (evicted)
```

## Tests

`pytest` (6 tests) plus an end-to-end demo: a CDN-edge-cache
scenario contrasting LFU against recency-only eviction, an equal-
frequency tie-break case, a capacity-of-zero case, and 50 random
sequences of get/put operations (150 operations each, across
various capacities) matched against an independent reference that
scans directly for the minimum `(frequency, last-used-tick)` pair
on every eviction.

- `test_many_random_operation_sequences_match_a_min_scan_reference`
  is the strongest available correctness check - confirming the
  O(1) frequency-bucket approach produces exactly the same get
  results and eviction decisions as the simpler reference, across
  many random operation sequences and capacities.

## Known limitations

- Not thread-safe; concurrent access from multiple threads would
  need external locking, since the bucket and frequency updates
  are not atomic.
- A `put` with a non-positive `capacity` is a silent no-op (never
  stores anything), matching the classic problem's own convention
  for this edge case rather than raising an error.
