# 56. Merge Intervals: model 7-step loop

[LeetCode 56](https://leetcode.com/problems/merge-intervals/) · Day 13, core · Tools allowed: Days 1 to 13 (sorting, interval sweeps).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^4 intervals; `0 ≤ start ≤ end ≤ 10^4` [Likely].
- Repeatedly merging any overlapping pair is O(n^2) or worse; sorting once is O(n log n) [Certain].
- Coordinates are small, so a coverage array is another option [Certain].

**Common wrong turn here:** assuming the input is sorted by start.

## 2. Contract
- **Input:** a list of `[start, end]` intervals.
- **Output:** the merged, non-overlapping intervals covering exactly the same points; intervals that touch (`[1, 4]` and `[4, 5]`) merge [Certain].
- **Edge cases the output must handle:**
  - touching intervals;
  - one interval inside another;
  - a single interval;
  - zero-length intervals (`[2, 2]`).

**Common wrong turn here:** extending the merged end with the new interval's end even when that end is smaller (`[1, 4]` then `[2, 3]` must stay `[1, 4]`).

## 3. Brute force
Repeat: find any two overlapping intervals, replace them by their union; stop when no pair overlaps. Time O(n^3) in the worst case (O(n^2) pairs per round, up to n rounds), space O(n) [Certain].

**Common wrong turn here:** only merging neighbours in input order, which misses overlaps between distant entries.

## 4. Target complexity
O(n log n) [Certain].

**Common wrong turn here:** trying to avoid the sort; without an order, overlap structure is unknown.

## 5. Redundancy
> The brute force compares every pair of intervals again after each merge, though after sorting by start, an interval can only overlap the merged interval just before it.

**Common wrong turn here:** "too many comparisons" without the sorted-order argument.

## 6. Tool and invariant
> Sort by start; the output list holds merged intervals with the last one still open: a new interval whose start is at most the last end overlaps it (extend the end to the larger of the two), otherwise nothing later can reach the last interval, so it is final and a new one starts.

**Common wrong turn here:** comparing with `<` instead of `<=`, which keeps touching intervals apart.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort intervals by start.
2. For each `[s, e]`: if the output is non-empty and `s <= out[-1][1]`, set `out[-1][1] = max(out[-1][1], e)`; else append `[s, e]`.
3. Return `out`.

| Input | Expected | What it catches |
|---|---|---|
| `intervals = [[1, 3], [2, 6], [8, 10], [15, 18]]` | `[[1, 6], [8, 10], [15, 18]]` | the ordinary case |
| `intervals = [[1, 4], [4, 5]]` | `[[1, 5]]` | touching intervals merge |
| `intervals = [[1, 4], [2, 3]]` | `[[1, 4]]` | containment: the end must not shrink |
| `intervals = [[1, 4], [0, 4]]` | `[[0, 4]]` | unsorted input |
| `intervals = [[1, 2], [3, 4]]` | `[[1, 2], [3, 4]]` | a gap of one keeps them apart |
| `intervals = [[2, 2], [2, 3]]` | `[[2, 3]]` | a zero-length interval |

**Common wrong turn here:** testing only sorted inputs.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the intervals on a number line and shade the union.
- **At step 5:** the real algorithmic difficulty. Once sorted by start, only the last merged interval can still grow; every earlier one is final.
- **At step 7:** an implementation problem. `<=` for overlap and `max` for the new end.
