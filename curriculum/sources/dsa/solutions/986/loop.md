# 986. Interval List Intersections: model 7-step loop

[LeetCode 986](https://leetcode.com/problems/interval-list-intersections/) · Test 2, cold · Best tool: two pointers over two sorted interval lists (two pointers from Day 4, intervals from Day 13).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Each list has up to 1000 closed intervals (either may be empty), each list sorted and pairwise disjoint; values up to 10^9 [Likely].
- All pairs is 10^6 checks, which would pass, but the sorted, disjoint inputs allow O(m + n) [Certain].

**Common wrong turn here:** merging the two lists as in Merge Intervals; the task is intersection, not union.

## 2. Contract
- **Input:** `firstList` and `secondList`, closed intervals.
- **Output:** the sorted list of their pairwise intersections; intervals that touch at a point intersect in a single point `[x, x]` [Certain].
- **Edge cases the output must handle:**
  - an empty list;
  - touching intervals (single-point intersections);
  - one interval covering several of the other list;
  - no intersections at all.

**Common wrong turn here:** dropping single-point intersections by using `<` instead of `≤`.

## 3. Brute force
For every pair, compute `[max(starts), min(ends)]` and keep it if non-empty; sort the results. Time O(m·n + r log r), space O(r) [Certain].

**Common wrong turn here:** forgetting to sort, so results come out grouped by the first list.

## 4. Target complexity
O(m + n) [Certain].

**Common wrong turn here:** binary-searching each interval of one list in the other, which is fine but not simpler.

## 5. Redundancy
> The brute force pairs intervals that are far apart, though the interval that ends first cannot meet anything after the other list's current interval, so one of the two current intervals can be discarded after every comparison.

**Common wrong turn here:** "too many pairs" without the rule for which pointer to advance.

## 6. Tool and invariant
> Two pointers i and j: record `[max(a.start, b.start), min(a.end, b.end)]` if non-empty, then advance the pointer whose interval ends first; every intersection before the current pair has been recorded, because the discarded interval ends before every later interval of the other list ends.

**Common wrong turn here:** advancing both pointers after an intersection.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `i = j = 0`, `out = []`.
2. While both remain: `lo = max(starts)`, `hi = min(ends)`; if `lo ≤ hi`, append `[lo, hi]`.
3. If `first[i]` ends before `second[j]`, `i += 1`, else `j += 1`.

| Input | Expected | What it catches |
|---|---|---|
| `firstList = [[0, 2], [5, 10], [13, 23], [24, 25]], secondList = [[1, 5], [8, 12], [15, 24], [25, 26]]` | `[[1, 2], [5, 5], [8, 10], [15, 23], [24, 24], [25, 25]]` | the ordinary case with point intersections |
| `firstList = [[1, 3], [5, 9]], secondList = []` | `[]` | an empty list |
| `firstList = [[1, 7]], secondList = [[3, 10]]` | `[[3, 7]]` | partial overlap |
| `firstList = [[1, 2]], secondList = [[2, 3]]` | `[[2, 2]]` | touching |
| `firstList = [[0, 10]], secondList = [[1, 2], [3, 4], [5, 6]]` | `[[1, 2], [3, 4], [5, 6]]` | one interval covers several |
| `firstList = [[1, 2], [5, 6]], secondList = [[3, 4]]` | `[]` | no intersections |

**Common wrong turn here:** advancing by start instead of end.

## If you got stuck
- **At step 3:** a comprehension gap. Draw both lists on two parallel lines and shade where both are covered.
- **At step 5:** the real algorithmic difficulty here is small: whichever interval ends first is finished.
- **At step 7:** an implementation problem. `≤` for closed intervals, and advance only the earlier end.
