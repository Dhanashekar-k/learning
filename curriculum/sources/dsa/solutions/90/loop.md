# 90. Subsets II: model 7-step loop

[LeetCode 90](https://leetcode.com/problems/subsets-ii/) · Day 19, core · Tools allowed: Days 1 to 19 (backtracking with duplicate skipping, Day 19).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 to 10 integers within ±10, possibly repeated [Likely].
- At most 2^10 = 1024 index subsets; deduplicating with a set passes, but skipping duplicates during the search is the technique being tested [Certain].

**Common wrong turn here:** deduplicating unsorted subsets, so `[1, 2]` and `[2, 1]` both survive.

## 2. Contract
- **Input:** `nums`, possibly with duplicates.
- **Output:** every distinct sub-multiset exactly once, in any order [Certain].
- **Edge cases the output must handle:**
  - all elements equal;
  - one element;
  - duplicates not adjacent in the input.

**Common wrong turn here:** skipping duplicates without sorting first.

## 3. Brute force
Enumerate all 2^n index subsets, sort each, and keep the distinct ones in a set. Time O(n·2^n · log n), space O(n·2^n) [Certain].

**Common wrong turn here:** storing lists in a set (they are not hashable); use tuples.

## 4. Target complexity
O(n·2^n) in the worst case (all distinct), less with duplicates [Certain].

**Common wrong turn here:** expecting a big gain; the point is producing no duplicates in the first place.

## 5. Redundancy
> The brute force builds the same multiset from different copies of equal values, though after sorting, choosing which copy of a repeated value starts a branch is irrelevant, so only the first copy needs to start one at each depth.

**Common wrong turn here:** "duplicates appear" without the "first copy at each depth" rule.

## 6. Tool and invariant
> Sort, then backtrack with a start index; record `path` at every node; in the loop over `i ≥ start`, skip `i` when `i > start and nums[i] == nums[i − 1]`, so each distinct value starts at most one branch per depth.

**Common wrong turn here:** skipping when `i > 0` instead of `i > start`, which wrongly forbids taking two equal values in the same subset.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort; `out = []`, `path = []`.
2. `go(start)`: record a copy of `path`; for i from start: skip equal siblings; append, `go(i + 1)`, pop.
3. `go(0)`; return `out`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 2, 2]` | `[[], [1], [1, 2], [1, 2, 2], [2], [2, 2]]` | the ordinary case |
| `nums = [0]` | `[[], [0]]` | one element |
| `nums = [2, 2, 2]` | `[[], [2], [2, 2], [2, 2, 2]]` | all equal |
| `nums = [4, 4, 1]` | `[[], [1], [1, 4], [1, 4, 4], [4], [4, 4]]` | unsorted input |
| `nums = [1, 2]` | `[[], [1], [2], [1, 2]]` | no duplicates |

**Common wrong turn here:** no test with three equal values.

## If you got stuck
- **At step 3:** a comprehension gap. List the distinct subsets of `[1, 2, 2]` by hand.
- **At step 5:** the real algorithmic difficulty. Sorting groups equal values; then allow only the first of a group to open a branch at each depth.
- **At step 7:** an implementation problem. The skip condition is `i > start`.
