# 1288. Remove Covered Intervals: model 7-step loop

[LeetCode 1288](https://leetcode.com/problems/remove-covered-intervals/) · Day 17, mixed (unlabelled practice) · Best tool: sorting intervals with a tie-break, taught on Day 13.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 1000 intervals, all distinct; `0 ≤ l < r ≤ 10^5` [Likely].
- All pairs is 10^6 checks: it passes, but sorting gives O(n log n) [Certain].

**Common wrong turn here:** merging overlapping intervals; overlap is not coverage.

## 2. Contract
- **Input:** `intervals`, each `[l, r)` or `[l, r]` (coverage is the same either way).
- **Output:** how many intervals remain after removing every interval covered by another; `[a, b]` is covered by `[c, d]` when `c ≤ a` and `b ≤ d` [Certain].
- **Edge cases the output must handle:**
  - equal starts (the longer one covers the shorter);
  - equal ends;
  - nested chains;
  - no coverage at all.

**Common wrong turn here:** sorting by start only, so with equal starts the shorter interval comes first and is not detected.

## 3. Brute force
For each interval, check whether any other interval covers it. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** letting an interval cover itself.

## 4. Target complexity
O(n log n) [Certain].

**Common wrong turn here:** a sweep over all 10^5 coordinates per interval.

## 5. Redundancy
> The brute force compares every pair, though after sorting by start ascending and end descending, an interval is covered exactly when some earlier interval reaches at least as far right, so the running maximum end decides it.

**Common wrong turn here:** "too many pairs" without the sort order that makes one comparison enough.

## 6. Tool and invariant
> Sort by `(start, −end)`; scan keeping `reach` = the largest end so far; an interval with `end ≤ reach` is covered by an earlier one (which starts no later), otherwise it survives and `reach = end`.

**Common wrong turn here:** using `end < reach`, which keeps intervals with equal ends.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort by `(l, −r)`.
2. `count = 0`, `reach = −1`; for each `[l, r]`: if `r > reach`, `count += 1`, `reach = r`.
3. Return `count`.

| Input | Expected | What it catches |
|---|---|---|
| `intervals = [[1, 4], [3, 6], [2, 8]]` | `2` | the ordinary case |
| `intervals = [[1, 4], [2, 3]]` | `1` | nested |
| `intervals = [[1, 2]]` | `1` | one interval |
| `intervals = [[1, 4], [1, 6]]` | `1` | equal starts |
| `intervals = [[3, 10], [4, 10], [5, 11]]` | `2` | equal ends |
| `intervals = [[1, 2], [3, 4], [5, 6]]` | `3` | nothing covered |

**Common wrong turn here:** no equal-start test, where the tie-break matters.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the first test and see which interval sits inside another.
- **At step 5:** the real algorithmic difficulty. Sort so that every potential cover comes first; then one running maximum decides.
- **At step 7:** an implementation problem. Tie-break by end descending, and `r > reach` to survive.
