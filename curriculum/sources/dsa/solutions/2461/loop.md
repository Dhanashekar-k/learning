# 2461. Maximum Sum of Distinct Subarrays With Length K: model 7-step loop

[LeetCode 2461](https://leetcode.com/problems/maximum-sum-of-distinct-subarrays-with-length-k/) · Test 1 cold set (unlabelled) · Best tool: a fixed-size sliding window with a count map, taught on Day 5.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ k ≤ n ≤ 10^5; values between 1 and 10^5 [Likely].
- Rebuilding each window's set and sum is O(n·k), up to 2.5·10^9: too slow; O(n) fits [Certain].

**Common wrong turn here:** missing that the window length is fixed at exactly k.

## 2. Contract
- **Input:** a list `nums` and an integer `k`.
- **Output:** the largest sum among windows of exactly k consecutive elements that are all distinct; 0 if no window qualifies [Certain].
- **Edge cases the output must handle:**
  - no qualifying window: 0;
  - k = n (one window);
  - k = 1 (every single element qualifies);
  - a duplicate pair that sits in several consecutive windows.

**Common wrong turn here:** returning the best sum over all windows, including ones with duplicates.

## 3. Brute force
For each window of length k, build a set and a sum; keep the best sum among windows whose set has k elements. Time O(n·k), space O(k) [Certain].

**Common wrong turn here:** comparing `len(set(window))` with the number of distinct values in the whole array instead of with k.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** a shrinking window from Day 5's variable-size problems; here the size is fixed, which is simpler.

## 5. Redundancy
> The brute force rebuilds each window's set and sum from scratch, though consecutive windows share k − 1 elements and differ by one element in and one out.

**Common wrong turn here:** "summing is the waste" while still rebuilding the set each time.

## 6. Tool and invariant
> A window of exactly k elements with a count map, the number of distinct values, and the running sum: after each slide these describe exactly `nums[i − k + 1 .. i]`, so the window qualifies when the distinct count is k.

**Common wrong turn here:** tracking distinctness with `len(counts)` without deleting keys whose count drops to zero.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. For each index i: add `nums[i]` to the counts and the sum.
2. If i ≥ k, remove `nums[i − k]`: decrement its count, delete the key at zero, subtract from the sum.
3. If i ≥ k − 1 and the map has k keys, update `best` with the sum.
4. Return `best` (0 if never updated).

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 5, 4, 2, 9, 9, 9], k = 3` | `15` | the ordinary case |
| `nums = [4, 4, 4], k = 3` | `0` | no qualifying window |
| `nums = [1, 2, 3], k = 3` | `6` | k = n |
| `nums = [5], k = 1` | `5` | k = 1 |
| `nums = [1, 1, 2], k = 2` | `3` | the first window fails, the second qualifies |
| `nums = [9, 9, 1, 2], k = 2` | `10` | the largest values are duplicates |

**Common wrong turn here:** forgetting to delete zero-count keys, so the distinct test fails forever after the first duplicate leaves.

## If you got stuck
- **At step 3:** a comprehension gap. List every window of length 3 in the first example, mark which are distinct, and take the best.
- **At step 5:** the real algorithmic difficulty here is small: a fixed window changes by one element in and one out.
- **At step 7:** an implementation problem. Remove the element at `i − k`, delete keys at zero, and test qualification only once the window is full.
