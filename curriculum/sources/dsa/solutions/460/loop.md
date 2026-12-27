# 460. LFU Cache: model 7-step loop

[LeetCode 460](https://leetcode.com/problems/lfu-cache/) · Day 45 · Tools allowed: Days 1 to 45 (composing hash maps with ordered buckets, Days 26 and 45).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ capacity ≤ 10^4; keys and values up to 10^5 and 10^9; up to 2·10^5 calls; get and put must be O(1) on average [Likely].
- Scanning for the eviction victim is O(capacity) per put: up to 2·10^9 [Certain].

**Common wrong turn here:** a heap keyed by frequency, which cannot update a key's frequency in O(1).

## 2. Contract
- **Input:** `LFUCache(capacity)`, then `get(key)` and `put(key, value)`.
- **Output:** `get` returns the value or −1 and counts as a use; `put` inserts or updates (also a use); when full, a new key evicts the least frequently used key, ties broken by least recently used [Certain].
- **Edge cases the output must handle:**
  - updating an existing key (no eviction);
  - ties in frequency;
  - capacity 1.

**Common wrong turn here:** evicting on an update of an existing key.

## 3. Brute force
Dict key → [value, freq, last_used]; on eviction scan for min (freq, last_used). Time O(capacity) per put, O(1) per get, space O(capacity) [Certain].

**Common wrong turn here:** forgetting to bump last_used on get.

## 4. Target complexity
O(1) average per call [Certain].

**Common wrong turn here:** O(log n) with a sorted structure, which misses the O(1) requirement.

## 5. Redundancy
> Scanning for the victim re-examines every key, though keys can be grouped by frequency, each group kept in recency order, and the minimum frequency only ever resets to 1 (on insertion) or increases by 1 (when its group empties after a use), so it can be tracked in O(1).

**Common wrong turn here:** recomputing the minimum frequency with min().

## 6. Tool and invariant
> `freq_groups[f]` is an ordered dict of keys used exactly f times, oldest first; `min_f` is the smallest non-empty group; a use moves a key from group f to f + 1 (and bumps min_f if group f empties and f == min_f); eviction pops the oldest key of group min_f.

**Common wrong turn here:** not resetting min_f to 1 after inserting a new key.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `val`, `freq` dicts; `groups = defaultdict(OrderedDict)`; `min_f`.
2. touch(key): move it up one group; get uses touch; put updates or evicts then inserts with freq 1.
3. Return per-call outputs.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["LFUCache", "put", "put", "get", "put", "get", "get", "put", "get", "get", "get"], args = [[2], [1, 1], [2, 2], [1], [3, 3], [2], [3], [4, 4], [1], [3], [4]]` | `[None, None, None, 1, None, -1, 3, None, -1, 3, 4]` | the ordinary case |
| `ops = ["LFUCache", "put", "put", "get"], args = [[1], [1, 1], [2, 2], [1]]` | `[None, None, None, -1]` | capacity 1 |
| `ops = ["LFUCache", "put", "put", "put", "get", "get"], args = [[2], [1, 1], [2, 2], [1, 10], [1], [2]]` | `[None, None, None, None, 10, 2]` | update does not evict |
| `ops = ["LFUCache", "put", "put", "get", "get", "put", "get", "get"], args = [[2], [1, 1], [2, 2], [1], [2], [3, 3], [1], [2]]` | `[None, None, None, 1, 2, None, -1, 2]` | tie broken by recency |
| `ops = ["LFUCache", "put", "get", "get", "put", "put", "get"], args = [[2], [1, 1], [1], [1], [2, 2], [3, 3], [1]]` | `[None, None, 1, 1, None, None, 1]` | new key evicted before a frequent one |

**Common wrong turn here:** no update-without-eviction test.

## If you got stuck
- **At step 3:** a comprehension gap. Track frequencies through the first test.
- **At step 5:** the real algorithmic difficulty. How does min_f change, and why is that O(1)?
- **At step 7:** an implementation problem. Updates are uses; new keys reset min_f to 1.
