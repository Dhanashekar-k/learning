# 2080. Range Frequency Queries: model 7-step loop

[LeetCode 2080](https://leetcode.com/problems/range-frequency-queries/) · Test 6, cold · Best tool: positions per value with binary search (Days 3 and 10).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(arr) ≤ 10^5; values up to 10^4; up to 10^5 queries [Likely].
- Counting each range directly is O(n) per query, 10^10 total: too slow. Sorted position lists with bisect are O(log n) per query [Certain].

**Common wrong turn here:** a prefix-count table per value, which needs O(n · distinct values) memory.

## 2. Contract
- **Input:** `RangeFreqQuery(arr)`, then `query(left, right, value)` calls.
- **Output:** the number of occurrences of value in arr[left..right] inclusive [Certain].
- **Edge cases the output must handle:**
  - a value not in the array (0);
  - left == right;
  - the full range.

**Common wrong turn here:** bisect_right for the left end, which excludes an occurrence at left.

## 3. Brute force
Count the slice for each query. Time O(n) per query, space O(n) [Certain].

**Common wrong turn here:** an exclusive right bound.

## 4. Target complexity
O(n) build, O(log n) per query [Certain].

**Common wrong turn here:** a segment tree of counters.

## 5. Redundancy
> Counting each slice rescans the array, though the positions of each value, stored once in increasing order, turn every query into two binary searches.

**Common wrong turn here:** "slices repeat" without grouping positions by value.

## 6. Tool and invariant
> `pos[v]` lists the indices of v in increasing order; the answer is `bisect_right(pos[v], right) − bisect_left(pos[v], left)`.

**Common wrong turn here:** using the same bisect function for both ends.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Build `pos` with one pass.
2. For a query, look up pos[v] (empty if absent) and take the bisect difference.
3. Return it.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["RangeFreqQuery", "query", "query"], args = [[[12, 33, 4, 56, 22, 2, 34, 33, 22, 12, 34, 56]], [1, 2, 4], [0, 11, 33]]` | `[None, 1, 2]` | the ordinary case |
| `ops = ["RangeFreqQuery", "query"], args = [[[1, 2, 3]], [0, 2, 7]]` | `[None, 0]` | absent value |
| `ops = ["RangeFreqQuery", "query", "query"], args = [[[5, 5, 5]], [1, 1, 5], [0, 2, 5]]` | `[None, 1, 3]` | single point and full range |
| `ops = ["RangeFreqQuery", "query"], args = [[[1, 2, 1, 2]], [1, 2, 1]]` | `[None, 1]` | occurrence at the right end |
| `ops = ["RangeFreqQuery", "query"], args = [[[3, 1, 3]], [0, 0, 3]]` | `[None, 1]` | occurrence at the left end |

**Common wrong turn here:** no test with an occurrence exactly at left.

## If you got stuck
- **At step 3:** a comprehension gap. List the positions of 33 in the first test.
- **At step 5:** the real algorithmic difficulty here is small: positions per value, then binary search.
- **At step 7:** an implementation problem. bisect_left for left, bisect_right for right.
