# 981. Time Based Key-Value Store: model 7-step loop

[LeetCode 981](https://leetcode.com/problems/time-based-key-value-store/) · Day 11, core · Tools allowed: Days 1 to 11 (hash maps, binary search on boundaries).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 2·10^5 calls; keys and values are short strings; timestamps up to 10^7 and strictly increasing across `set` calls [Likely].
- Scanning a key's history on every `get` is O(history) each, up to about 10^10 in total: too slow [Certain].
- Strictly increasing timestamps mean each key's list is appended in sorted order: no sorting is ever needed [Certain].

**Common wrong turn here:** missing the increasing-timestamps guarantee and reaching for a sorted container.

## 2. Contract
- **Input:** a class `TimeMap` with `set(key, value, timestamp)` and `get(key, timestamp)`.
- **Output:** `get` returns the value set for `key` at the largest timestamp ≤ the given one, or `""` if none [Certain].
- **Edge cases the output must handle:**
  - a key never set;
  - a query earlier than the key's first timestamp;
  - a query exactly at a set timestamp;
  - a query after the last timestamp.

**Common wrong turn here:** returning the value at the smallest timestamp ≥ the query.

## 3. Brute force
Store each key's (timestamp, value) list; `get` scans it for the largest timestamp ≤ the query. `set` O(1), `get` O(k) for a key with k entries; space O(total) [Certain].

**Common wrong turn here:** keeping one global list and scanning all keys.

## 4. Target complexity
`set` O(1), `get` O(log k) [Certain].

**Common wrong turn here:** a dict keyed by (key, timestamp), which cannot answer "largest ≤ t" without scanning.

## 5. Redundancy
> Each `get` rescans the key's whole history, though the history's timestamps are sorted and the answer is the last entry before a boundary that halving finds.

**Common wrong turn here:** "storing all versions is wasteful"; they are needed for older queries.

## 6. Tool and invariant
> A dict from key to its timestamps and values in insertion order (sorted, since timestamps increase); for a query t, `bisect_right(times, t) − 1` is the index of the largest timestamp ≤ t, or −1 when there is none.

**Common wrong turn here:** `bisect_left`, which misses an entry exactly at t.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `set`: append the timestamp and value to the key's two lists.
2. `get`: if the key is unknown, return `""`; `i = bisect_right(times, t) − 1`; return `values[i]` if `i >= 0` else `""`.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["TimeMap", "set", "get", "get", "set", "get", "get"], args = [[], ["foo", "bar", 1], ["foo", 1], ["foo", 3], ["foo", "bar2", 4], ["foo", 4], ["foo", 5]]` | `[None, None, "bar", "bar", None, "bar2", "bar2"]` | the ordinary case |
| `ops = ["TimeMap", "get"], args = [[], ["x", 1]]` | `[None, ""]` | an unknown key |
| `ops = ["TimeMap", "set", "get"], args = [[], ["a", "v", 5], ["a", 4]]` | `[None, None, ""]` | before the first timestamp |
| `ops = ["TimeMap", "set", "set", "get", "get"], args = [[], ["a", "x", 1], ["b", "y", 2], ["a", 2], ["b", 1]]` | `[None, None, None, "x", ""]` | keys are independent |
| `ops = ["TimeMap", "set", "set", "get"], args = [[], ["k", "v1", 10], ["k", "v2", 20], ["k", 20]]` | `[None, None, None, "v2"]` | exactly at a timestamp |

**Common wrong turn here:** testing only queries between timestamps.

## If you got stuck
- **At step 3:** a comprehension gap. Write the history of "foo" as a timeline and answer the queries by reading left of each query time.
- **At step 5:** the real algorithmic difficulty. "Last entry at or before t" in a sorted list is a boundary.
- **At step 7:** an implementation problem. `bisect_right − 1`, and the two "not found" cases.
