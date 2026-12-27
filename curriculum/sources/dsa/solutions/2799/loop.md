# 2799. Count Complete Subarrays in an Array: model 7-step loop

[LeetCode 2799](https://leetcode.com/problems/count-complete-subarrays-in-an-array/) · Day 37 (window review) · Tools allowed: Days 1 to 37 (sliding window, Day 5).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 1000; 1 ≤ nums[i] ≤ 2000 [Likely].
- O(n^2) = 10^6 is fine; the sliding window is O(n) [Certain].

**Common wrong turn here:** counting subarrays with exactly the distinct count of the whole array by recomputing a set for every pair, O(n^3).

## 2. Contract
- **Input:** `nums`.
- **Output:** the number of subarrays whose number of distinct values equals that of the whole array [Certain].
- **Edge cases the output must handle:**
  - all values equal (every subarray, n(n + 1)/2);
  - all distinct (only the whole array);
  - one element.

**Common wrong turn here:** counting subsequences instead of subarrays.

## 3. Brute force
For each start, extend the end with a set and count ends where the set size reaches the total. Time O(n^2), space O(n) [Certain].

**Common wrong turn here:** stopping at the first complete end instead of counting all later ends too.

## 4. Target complexity
O(n) time and space [Certain].

**Common wrong turn here:** "exactly k distinct" via at-most(k) − at-most(k − 1), which works but is two passes.

## 5. Redundancy
> For each start the brute force re-scans the array, though once [lo, hi] is complete every longer end is complete too, and the smallest complete end only moves right as the start moves right.

**Common wrong turn here:** "scans repeat" without the monotone "first complete end".

## 6. Tool and invariant
> For each hi, shrink lo while the window [lo, hi] stays complete after removing nums[lo]; then every start in 0..lo gives a complete subarray ending at hi, so add lo + 1 when the window is complete.

**Common wrong turn here:** adding hi − lo + 1 (the window length) instead of the number of valid starts.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `k = len(set(nums))`; counter, `lo = 0`, `total = 0`.
2. For each hi: add nums[hi]; while the window has k distinct and nums[lo] occurs more than once, drop it; if the window has k distinct, add lo + 1.
3. Return `total`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 3, 1, 2, 2]` | `4` | the ordinary case |
| `nums = [5, 5, 5, 5]` | `10` | all equal |
| `nums = [1]` | `1` | one element |
| `nums = [1, 2]` | `1` | all distinct |
| `nums = [1, 2, 1]` | `3` | complete windows overlap |

**Common wrong turn here:** no all-equal test.

## If you got stuck
- **At step 3:** a comprehension gap. List the four complete subarrays of the first test.
- **At step 5:** the real algorithmic difficulty. For a fixed end, which starts are complete?
- **At step 7:** an implementation problem. Count valid starts, not the window length.
