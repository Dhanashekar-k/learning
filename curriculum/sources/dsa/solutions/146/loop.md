# 146. LRU Cache: model 7-step loop

[LeetCode 146](https://leetcode.com/problems/lru-cache/) · Day 26, core · Tools allowed: Days 1 to 26 (hash map plus doubly linked list, Days 3 and 12; design practice, Day 26).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Capacity up to 3000; keys up to 10^4; values up to 10^5; up to 2·10^5 calls; `get` and `put` must be O(1) average [Likely].
- A list with move-to-front is O(capacity) per call, up to 6·10^8 in total: too slow [Certain].

**Common wrong turn here:** finding the least recently used key by scanning timestamps on every eviction.

## 2. Contract
- **Input:** `LRUCache(capacity)`, then `get(key)` and `put(key, value)`.
- **Output:** `get` returns the value or −1 and marks the key as most recently used; `put` inserts or updates and marks it; when inserting beyond capacity, the least recently used key is evicted first [Certain].
- **Edge cases the output must handle:**
  - capacity 1;
  - `put` on an existing key (update, no eviction);
  - `get` refreshing recency before an eviction.

**Common wrong turn here:** evicting on `put` of an existing key.

## 3. Brute force
Keep a list of `(key, value)` from least to most recent; every access removes and re-appends the pair. Time O(capacity) per call, space O(capacity) [Certain].

**Common wrong turn here:** forgetting to move the key on `get`.

## 4. Target complexity
O(1) per call [Certain].

**Common wrong turn here:** a heap of timestamps (O(log n), and stale entries).

## 5. Redundancy
> The list search spends O(capacity) locating a key that a hash map could find in O(1), and removing it from the middle needs O(1) only if each entry knows its neighbours.

**Common wrong turn here:** naming only the hash map and forgetting why the list must be doubly linked.

## 6. Tool and invariant
> A hash map from key to node in a doubly linked list ordered from least to most recent (with sentinel head and tail); every access unlinks the node and appends it before the tail, and eviction removes the node after the head.

**Common wrong turn here:** deleting the evicted node from the list but not from the map.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sentinels `head ⇄ tail`; `map = {}`.
2. `get`: missing → −1; else move the node to the back and return its value.
3. `put`: existing → update and move; new → append, and if over capacity remove `head.next` from list and map.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["LRUCache", "put", "put", "get", "put", "get", "put", "get", "get", "get"], args = [[2], [1, 1], [2, 2], [1], [3, 3], [2], [4, 4], [1], [3], [4]]` | `[None, None, None, 1, None, -1, None, -1, 3, 4]` | the ordinary case |
| `ops = ["LRUCache", "get"], args = [[1], [5]]` | `[None, -1]` | a missing key |
| `ops = ["LRUCache", "put", "put", "get"], args = [[1], [1, 1], [1, 2], [1]]` | `[None, None, None, 2]` | update without eviction |
| `ops = ["LRUCache", "put", "put", "get", "put", "get", "get"], args = [[2], [1, 1], [2, 2], [1], [3, 3], [2], [1]]` | `[None, None, None, 1, None, -1, 1]` | `get` refreshes recency |
| `ops = ["LRUCache", "put", "put", "put", "get"], args = [[1], [1, 1], [2, 2], [3, 3], [2]]` | `[None, None, None, None, -1]` | capacity 1 |

**Common wrong turn here:** no test where an update happens at full capacity.

## If you got stuck
- **At step 3:** a comprehension gap. Track the recency order through the first test.
- **At step 5:** the real algorithmic difficulty. O(1) lookup needs a map; O(1) reordering needs a doubly linked list; combine them.
- **At step 7:** an implementation problem. Sentinels avoid edge cases; keep the map and list in sync.
