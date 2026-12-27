# 706. Design HashMap: model 7-step loop

[LeetCode 706](https://leetcode.com/problems/design-hashmap/) · Day 45 · Tools allowed: Days 1 to 45 (hashing internals, Day 3; design, Day 45).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Keys and values in 0..10^6; up to 10^4 calls; built-in hash tables are not allowed [Likely].
- A linear scan per call is 10^8 total in the worst case; buckets give O(1) average [Certain].

**Common wrong turn here:** wrapping Python's dict, which the problem forbids.

## 2. Contract
- **Input:** `MyHashMap()`, then `put(key, value)`, `get(key)`, `remove(key)` calls.
- **Output:** `get` returns the value for key or −1; `put` inserts or overwrites; `remove` deletes if present [Certain].
- **Edge cases the output must handle:**
  - overwriting an existing key;
  - removing a missing key;
  - key 0 and key 10^6.

**Common wrong turn here:** appending a duplicate entry on overwrite.

## 3. Brute force
Keep a list of (key, value) pairs and scan it on every call. Time O(n) per call, space O(n) [Certain].

**Common wrong turn here:** forgetting to update in place on overwrite.

## 4. Target complexity
O(1) average per call [Certain].

**Common wrong turn here:** a sorted list with bisect, O(log n) search but O(n) insertion.

## 5. Redundancy
> Scanning all pairs checks keys that cannot match, though a hash function sends each key to one bucket, so only that bucket's few entries need checking.

**Common wrong turn here:** "scans repeat" without naming the bucket.

## 6. Tool and invariant
> Separate chaining: bucket = key % B with B a prime around 10^3–10^4; each key lives only in its own bucket, at most once.

**Common wrong turn here:** using a tiny B (like 10), which makes buckets long.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `buckets = [[] for _ in range(B)]`.
2. put: overwrite if present in the bucket, else append; get/remove: scan the bucket.
3. Return values per call.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["MyHashMap", "put", "put", "get", "get", "put", "get", "remove", "get"], args = [[], [1, 1], [2, 2], [1], [3], [2, 1], [2], [2], [2]]` | `[None, None, None, 1, -1, None, 1, None, -1]` | the ordinary case |
| `ops = ["MyHashMap", "remove", "get"], args = [[], [5], [5]]` | `[None, None, -1]` | remove a missing key |
| `ops = ["MyHashMap", "put", "put", "get"], args = [[], [0, 7], [1000000, 8], [0]]` | `[None, None, None, 7]` | extreme keys |
| `ops = ["MyHashMap", "put", "put", "put", "get"], args = [[], [3, 1], [3, 2], [3, 3], [3]]` | `[None, None, None, None, 3]` | repeated overwrite |
| `ops = ["MyHashMap", "put", "remove", "put", "get"], args = [[], [4, 1], [4], [4, 9], [4]]` | `[None, None, None, None, 9]` | re-insert after remove |

**Common wrong turn here:** no overwrite test.

## If you got stuck
- **At step 3:** a comprehension gap. Trace the first test on paper.
- **At step 5:** the real algorithmic difficulty here is small: hash to a bucket.
- **At step 7:** an implementation problem. Overwrite in place; remove only the matching entry.
