# 57. Insert Interval: model 7-step loop

[LeetCode 57](https://leetcode.com/problems/insert-interval/) · Day 14, coverage set · Tools allowed: Days 1 to 14 (interval sweeps from Day 13, binary search from Day 10).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^4 existing intervals (possibly none), already sorted by start and pairwise non-overlapping; values up to 10^5 [Likely].
- Re-sorting is O(n log n) and fine at this size, but the sorted input allows O(n), and O(n) is also the floor because the output can be n intervals long [Certain].

**Common wrong turn here:** re-sorting and re-merging everything, which ignores the given order.

## 2. Contract
- **Input:** `intervals` (sorted, disjoint) and `newInterval`.
- **Output:** the sorted, disjoint intervals after inserting `newInterval` and merging any overlaps; intervals that touch at an endpoint are merged, as in Merge Intervals [Likely].
- **Edge cases the output must handle:**
  - no existing intervals;
  - the new interval before all or after all;
  - the new interval touching a neighbour at an endpoint;
  - the new interval covering every existing interval.

**Common wrong turn here:** assuming the new interval overlaps at most one existing interval.

## 3. Brute force
Append the new interval, sort by start, and run the Merge Intervals sweep. Time O(n log n), space O(n) [Certain].

**Common wrong turn here:** merging only adjacent pairs once, which misses chains of overlaps.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** aiming for O(log n); building the output is already linear.

## 5. Redundancy
> Sorting rediscovers an order the input already has, though the intervals split into three runs (ending before the new one starts, overlapping it, starting after it ends) that one left-to-right pass finds directly.

**Common wrong turn here:** "sorting is slow" without naming the three runs.

## 6. Tool and invariant
> Scan once: copy intervals with `end < new.start`, then absorb every interval with `start ≤ new.end` into the new one by widening it to the min start and max end, emit it, then copy the rest; at each boundary every emitted interval lies strictly left of everything not yet emitted.

**Common wrong turn here:** using `end ≤ new.start` in the first run, which fails to merge a touching interval.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `i = 0`; while `intervals[i][1] < s`: append it, `i += 1`.
2. While `intervals[i][0] ≤ e`: `s = min(s, ...)`, `e = max(e, ...)`, `i += 1`.
3. Append `[s, e]`, then the remaining intervals.

| Input | Expected | What it catches |
|---|---|---|
| `intervals = [[1, 3], [6, 9]], newInterval = [2, 5]` | `[[1, 5], [6, 9]]` | one overlap |
| `intervals = [[1, 2], [3, 5], [6, 7], [8, 10], [12, 16]], newInterval = [4, 8]` | `[[1, 2], [3, 10], [12, 16]]` | a chain of overlaps |
| `intervals = [], newInterval = [5, 7]` | `[[5, 7]]` | nothing to merge with |
| `intervals = [[1, 5]], newInterval = [5, 7]` | `[[1, 7]]` | touching merges |
| `intervals = [[3, 5]], newInterval = [1, 2]` | `[[1, 2], [3, 5]]` | before everything |
| `intervals = [[1, 2], [3, 4]], newInterval = [0, 10]` | `[[0, 10]]` | covers everything |

**Common wrong turn here:** forgetting to bound-check `i < n` in each loop.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the second example on a number line and shade what the new interval swallows.
- **At step 5:** the real algorithmic difficulty here is small: name the three runs.
- **At step 7:** an implementation problem. Strict `<` in the first loop, `≤` in the second, and bound checks.
