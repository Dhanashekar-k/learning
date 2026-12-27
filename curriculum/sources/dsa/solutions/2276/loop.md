# 2276. Count Integers in Intervals: model 7-step loop

[LeetCode 2276](https://leetcode.com/problems/count-integers-in-intervals/) · Test 6, cold · Best tool: sorted disjoint intervals with merging (Days 13 and 38), or a dynamic segment tree (Day 41).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^5 calls to `add` and `count`; 1 ≤ left ≤ right ≤ 10^9 [Likely].
- A set of integers would hold up to 10^9 elements. Merging intervals keeps at most one interval per add, and each interval is removed at most once, so the total merge work is amortised O(calls) plus searching [Certain].

**Common wrong turn here:** recomputing the covered total by summing all intervals at every `count`.

## 2. Contract
- **Input:** `CountIntervals()`, then `add(left, right)` (inclusive) and `count()` calls.
- **Output:** `count` returns how many integers lie in at least one added interval [Certain].
- **Edge cases the output must handle:**
  - overlapping and nested intervals;
  - adjacent intervals like [1, 2] and [3, 4] (no double counting either way);
  - `count` before any `add` (0).

**Common wrong turn here:** counting the overlap twice when two added intervals overlap.

## 3. Brute force
Keep a set of every covered integer; `add` inserts the range, `count` returns the set size. Time O(right − left) per add, space O(covered) [Certain].

**Common wrong turn here:** using this beyond tiny ranges.

## 4. Target complexity
Amortised O(log n) search per call plus O(k) for the k intervals merged (each interval is merged away at most once) [Certain].

**Common wrong turn here:** a static segment tree over 10^9 positions.

## 5. Redundancy
> Storing every integer repeats work for overlapping ranges, though the covered set is a union of disjoint intervals, and an add only touches the intervals it overlaps, which are contiguous in sorted order; a running total updated during the merge answers `count` in O(1).

**Common wrong turn here:** "storage is too big" without the running total.

## 6. Tool and invariant
> Keep disjoint intervals sorted by left with `total` = sum of their lengths; for add(l, r), find all stored intervals overlapping [l, r], remove them (subtracting their lengths), extend [l, r] to cover them, insert it and add its length.

**Common wrong turn here:** forgetting the interval that starts before l but ends inside [l, r].

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Lists `starts`, `ends` sorted; `total = 0`.
2. add: i = first interval with end ≥ l; j = first with start > r; merge i..j − 1 into [min(l, starts[i]), max(r, ends[j − 1])].
3. count: return total.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["CountIntervals", "add", "add", "count", "add", "count"], args = [[], [2, 3], [7, 10], [], [5, 8], []]` | `[None, None, None, 6, None, 8]` | the ordinary case |
| `ops = ["CountIntervals", "count"], args = [[], []]` | `[None, 0]` | empty |
| `ops = ["CountIntervals", "add", "add", "count"], args = [[], [1, 2], [3, 4], []]` | `[None, None, None, 4]` | adjacent intervals |
| `ops = ["CountIntervals", "add", "add", "count"], args = [[], [1, 10], [3, 4], []]` | `[None, None, None, 10]` | nested interval |
| `ops = ["CountIntervals", "add", "add", "add", "count"], args = [[], [1, 2], [5, 6], [2, 5], []]` | `[None, None, None, None, 6]` | one add bridges two intervals |

**Common wrong turn here:** no bridging test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the first test's intervals on a line.
- **At step 5:** the real algorithmic difficulty. Keep disjoint intervals and a running total.
- **At step 7:** an implementation problem. Find the first interval ending at or after l, not starting after l.
