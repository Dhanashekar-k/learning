# 1695. Maximum Erasure Value: model 7-step loop

[LeetCode 1695](https://leetcode.com/problems/maximum-erasure-value/) · Day 6, mixed (unlabelled practice) · Best tool: a sliding window with a set and a running sum, taught on Day 5.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 10^5; values between 1 and 10^4 (positive) [Likely].
- O(n^2) = 5·10^9 is too slow; O(n) fits [Certain].
- Positive values mean a longer window of distinct values always has a larger sum, so the best window ending at r is the longest distinct one [Certain].

**Common wrong turn here:** treating it as a maximum-subarray (Kadane) problem; the constraint here is distinctness, and values are positive.

## 2. Contract
- **Input:** a list `nums` of positive integers.
- **Output:** the largest sum of a contiguous subarray whose elements are all distinct [Certain].
- **Edge cases the output must handle:**
  - all elements equal: the answer is one element;
  - all distinct: the total;
  - a duplicate whose earlier copy is far left;
  - a single element.

**Common wrong turn here:** maximising the length instead of the sum (they agree only because values are positive; say why).

## 3. Brute force
For each start, extend while elements stay distinct (a set), tracking the sum; keep the best. Time O(n^2), space O(n) [Certain].

**Common wrong turn here:** recomputing each window's sum from scratch, which makes the brute force cubic.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** sorting, which destroys contiguity.

## 5. Redundancy
> The brute force restarts from every left edge, though when a duplicate appears only the left edge needs to move, just past the earlier copy of that value.

**Common wrong turn here:** "it re-adds the same elements", which a running sum would fix without removing the restarts.

## 6. Tool and invariant
> A window `[l, r]` of distinct values with its sum: before adding `nums[r]`, drop elements from the left (subtracting them and removing them from the set) until `nums[r]` is not in the window; then the window is the longest, and so the largest-sum, distinct window ending at r.

**Common wrong turn here:** removing only `nums[l]` once instead of looping until the duplicate value itself has left.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `seen = set()`, `l = 0`, `s = 0`, `best = 0`.
2. For each `r`: while `nums[r]` is in `seen`, remove `nums[l]` from `seen`, subtract it from `s`, advance `l`.
3. Add `nums[r]` to `seen` and to `s`; `best = max(best, s)`.
4. Return `best`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [4, 2, 4, 5, 6]` | `17` | the ordinary case |
| `nums = [5, 2, 1, 2, 5, 2, 1, 2, 5]` | `8` | repeated duplicates |
| `nums = [1]` | `1` | a single element |
| `nums = [7, 7, 7]` | `7` | all equal |
| `nums = [1, 2, 3, 4]` | `10` | all distinct |
| `nums = [1, 2, 1, 3]` | `6` | the best window starts after the first copy |

**Common wrong turn here:** recording `best` before the new element is added, which misses windows ending at the last index.

## If you got stuck
- **At step 3:** a comprehension gap. Mark the valid windows of `[4, 2, 4, 5, 6]` and their sums.
- **At step 5:** the real algorithmic difficulty. It is Longest Substring Without Repeating Characters with a sum instead of a length; recognising that is the step.
- **At step 7:** an implementation problem. Shrink with `while` until the duplicate value has left, keeping the sum and the set in step.
