# 724. Find Pivot Index: model 7-step loop

[LeetCode 724](https://leetcode.com/problems/find-pivot-index/) · Day 6, core · Tools allowed: Days 1 to 6 (prefix sums, running totals).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 10^4; values in [-1000, 1000] [Likely].
- Recomputing both sides at every index is O(n^2) = 10^8: too slow in Python; O(n) fits [Certain].
- Negative values mean the left sum is not monotone, so no early stopping and no binary search [Certain].

**Common wrong turn here:** assuming positive values and stopping when the left sum passes half of the total.

## 2. Contract
- **Input:** a list `nums`.
- **Output:** the leftmost index i where the sum of elements strictly left of i equals the sum strictly right of i; −1 if none [Certain].
- **Edge cases the output must handle:**
  - index 0 can be the pivot (left sum is 0 by definition);
  - the last index can be the pivot (right sum is 0);
  - several pivots: return the leftmost;
  - a single element: index 0 (both sides empty).

**Common wrong turn here:** including `nums[i]` in one of the two sides.

## 3. Brute force
For each i, sum `nums[:i]` and `nums[i + 1:]` and compare. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** starting the scan at index 1, which misses pivot 0.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** building two arrays (prefix and suffix) and thinking that is required; one running sum and the total suffice.

## 5. Redundancy
> The brute force re-adds both sides from scratch at every index, though moving the candidate one step right changes each side by a single element.

**Common wrong turn here:** "it sums the whole array n times" without noticing that the total never changes, which is the key to the one-variable version.

## 6. Tool and invariant
> Keep `left` = the sum of `nums[:i]`; with the fixed `total`, the right side is `total − left − nums[i]`, so index i is a pivot exactly when `left == total − left − nums[i]`.

**Common wrong turn here:** adding `nums[i]` to `left` before the comparison, which shifts every test by one element.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `total = sum(nums)`, `left = 0`.
2. For each i: if `left == total − left − nums[i]`, return i; then `left += nums[i]`.
3. Return −1.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 7, 3, 6, 5, 6]` | `3` | the ordinary case |
| `nums = [1, 2, 3]` | `-1` | no pivot |
| `nums = [2, 1, -1]` | `0` | pivot at index 0 |
| `nums = [-1, -1, 0, 1, 1, 0]` | `5` | pivot at the last index, with negatives |
| `nums = [0, 0, 0]` | `0` | several pivots: the leftmost |
| `nums = [9]` | `0` | a single element |

**Common wrong turn here:** returning the last pivot found instead of the first.

## If you got stuck
- **At step 3:** a comprehension gap. Compute left and right sums at every index of the first example in a small table.
- **At step 5:** the real algorithmic difficulty here is small: both sides are prefix sums, and the right one is the total minus the left one minus the pivot.
- **At step 7:** an implementation problem. Compare first, then add `nums[i]` to `left`.
