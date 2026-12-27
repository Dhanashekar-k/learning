# 432. All O`one Data Structure: model 7-step loop

[LeetCode 432](https://leetcode.com/problems/all-oone-data-structure/) · Day 45 · Tools allowed: Days 1 to 45 (doubly linked buckets plus hash maps, Days 12 and 45).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Keys are lowercase strings of length 1 to 10; up to 5·10^4 calls; `dec` is only called on existing keys; every operation should be O(1) average [Likely].
- Scanning counts for max or min is O(n) per query [Certain].

**Common wrong turn here:** a heap, which cannot decrement or remove arbitrary keys in O(1).

## 2. Contract
- **Input:** `AllOne()`, then `inc(key)`, `dec(key)`, `getMaxKey()`, `getMinKey()`.
- **Output:** getMaxKey / getMinKey return any key with the maximum / minimum count, or "" if there are none; a key whose count reaches 0 is removed [Certain].
- **Edge cases the output must handle:**
  - empty structure ("");
  - ties (any tied key is accepted);
  - a count dropping to 0.

**Common wrong turn here:** returning a key with count 0.

## 3. Brute force
A dict of counts; getMax / getMin scan it. Time O(1) per inc/dec, O(n) per query, space O(n) [Certain].

**Common wrong turn here:** keeping zero-count keys in the dict.

## 4. Target complexity
O(1) average per call [Certain].

**Common wrong turn here:** sorting on each query.

## 5. Redundancy
> Scanning all counts per query repeats work, though inc and dec change a key's count by exactly 1, so keys can live in buckets of equal count kept in a doubly linked list sorted by count, and a key only ever moves to an adjacent bucket.

**Common wrong turn here:** "scans repeat" without the "moves by one" observation.

## 6. Tool and invariant
> A doubly linked list of buckets with strictly increasing counts between sentinels, each holding the set of keys with that count; `where[key]` points to its bucket; the first real bucket holds the minimum and the last the maximum.

**Common wrong turn here:** leaving empty buckets in the list.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sentinels head and tail; `where` dict.
2. inc/dec: find or create the neighbouring bucket with count ± 1, move the key, delete an emptied bucket.
3. getMax / getMin read the last / first real bucket.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["AllOne", "inc", "inc", "getMaxKey", "getMinKey", "inc", "getMaxKey", "getMinKey"], args = [[], ["hello"], ["hello"], [], [], ["leet"], [], []]` | `[None, None, None, "hello", "hello", None, "hello", "leet"]` | the ordinary case |
| `ops = ["AllOne", "getMaxKey", "getMinKey"], args = [[], [], []]` | `[None, "", ""]` | empty |
| `ops = ["AllOne", "inc", "dec", "getMaxKey"], args = [[], ["a"], ["a"], []]` | `[None, None, None, ""]` | count drops to 0 |
| `ops = ["AllOne", "inc", "inc", "inc", "dec", "getMaxKey", "getMinKey"], args = [[], ["a"], ["b"], ["b"], ["b"], [], []]` | `[None, None, None, None, None, "a", "a"]` | ties (any tied key accepted) |
| `ops = ["AllOne", "inc", "inc", "inc", "dec", "getMinKey"], args = [[], ["x"], ["x"], ["y"], ["x"], []]` | `[None, None, None, None, None, "x"]` | moving down into an existing bucket |

**Common wrong turn here:** no test where a count reaches 0.

## If you got stuck
- **At step 3:** a comprehension gap. Track the counts through the first test.
- **At step 5:** the real algorithmic difficulty. Counts change by one, so keys move between neighbouring buckets.
- **At step 7:** an implementation problem. Create neighbour buckets on demand; delete empty ones.
