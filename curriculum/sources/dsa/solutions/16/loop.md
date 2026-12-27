# 16. 3Sum Closest: model 7-step loop

[LeetCode 16](https://leetcode.com/problems/3sum-closest/) · Day 12, mixed (unlabelled practice) · Best tool: sort, then converging two pointers per fixed element, taught on Day 4.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n between 3 and 500; values within ±1000; target within ±10^4; exactly one closest sum exists [Likely].
- n^3/6 ≈ 2·10^7 triples is slow in Python; n^2 = 2.5·10^5 is easy [Certain].

**Common wrong turn here:** returning the triple or the distance instead of the sum.

## 2. Contract
- **Input:** `nums` and `target`.
- **Output:** the sum of three elements (three different positions) closest to `target` [Certain].
- **Edge cases the output must handle:**
  - a triple summing exactly to target (return it at once);
  - every sum above, or every sum below, the target;
  - duplicates;
  - n = 3.

**Common wrong turn here:** starting the best sum at 0 or infinity and returning it unchanged in some path.

## 3. Brute force
Try all triples, keep the sum with the smallest distance to the target. Time O(n^3), space O(1) [Certain].

**Common wrong turn here:** comparing signed differences instead of absolute ones.

## 4. Target complexity
O(n^2) [Certain].

**Common wrong turn here:** looking for O(n log n); fixing one element and solving a sorted two-sum is the standard bound.

## 5. Redundancy
> For each fixed first element the brute force tries every pair of the rest, though in sorted data one converging pass visits every pair that could be closest, because a sum below the target can only get closer by moving the left pointer and a sum above by moving the right one.

**Common wrong turn here:** "it does not use sorting" without the direction argument.

## 6. Tool and invariant
> Sort; for each `i`, converge `lo = i + 1`, `hi = n − 1`: if the current sum is below target, every pair using `lo` with a partner left of `hi` is even smaller and farther away, so `lo` can be dropped (symmetrically for above); tracking the best distance over all visited sums finds the closest.

**Common wrong turn here:** moving both pointers after each comparison.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort; `best = nums[0] + nums[1] + nums[2]`.
2. For each `i`: `lo, hi = i + 1, n − 1`; while `lo < hi`: `s = nums[i] + nums[lo] + nums[hi]`; if `|s − target| < |best − target|`, `best = s`; if `s == target`, return it; if `s < target`, `lo += 1`; else `hi -= 1`.
3. Return `best`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [-1, 2, 1, -4], target = 1` | `2` | the ordinary case |
| `nums = [0, 0, 0], target = 1` | `0` | n = 3 |
| `nums = [1, 1, 1, 0], target = -100` | `2` | every sum above the target |
| `nums = [1, 1, 1, 1], target = 0` | `3` | duplicates |
| `nums = [-3, -2, -5, 3, -4], target = -1` | `-2` | negatives |
| `nums = [4, 0, 5, -5, 3, 3, 0, -4, -5], target = -2` | `-2` | an exact hit |

**Common wrong turn here:** initialising `best` to a huge number and forgetting to update it when the first sum is already the answer.

## If you got stuck
- **At step 3:** a comprehension gap. List all four triple sums of the first example and their distances to 1.
- **At step 5:** the real algorithmic difficulty. It is 3Sum with "track the closest" instead of "record zeros"; the same discard argument applies.
- **At step 7:** an implementation problem. Initialise `best` from a real triple and compare absolute distances.
