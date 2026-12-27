# 643. Maximum Average Subarray I: model 7-step loop

[LeetCode 643](https://leetcode.com/problems/maximum-average-subarray-i/) · Day 5, core · Tools allowed: Days 1 to 5 (sliding windows, here of fixed size).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ k ≤ n ≤ 10^5; values in [-10^4, 10^4]; answers within 10^-5 are accepted [Likely].
- Recomputing each window from scratch is O(n·k), up to about 2.5·10^9 at k = n/2; the budget is O(n) [Certain].
- Values are negative as well as positive, so the best average can be negative [Certain].

**Common wrong turn here:** starting the best value at 0, which is wrong when every window average is negative.

## 2. Contract
- **Input:** a list `nums` and the window length `k`.
- **Output:** the maximum average over all contiguous windows of exactly k elements, as a float [Certain].
- **Edge cases the output must handle:**
  - k = n (one window);
  - k = 1 (the maximum element);
  - all values negative;
  - the best window at the very end.

**Common wrong turn here:** allowing windows of length at least k (that is a harder problem, LeetCode 644).

## 3. Brute force
For each start `i`, sum `nums[i:i + k]` and divide by k. Time O(n·k), space O(1) [Certain].

**Common wrong turn here:** taking slices in the loop and calling it O(n); each slice copies k elements.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** reaching for prefix sums first; they work in O(n) but need O(n) memory, while a running window needs O(1).

## 5. Redundancy
> The brute force re-adds the k − 1 elements that consecutive windows share, for every window position.

**Common wrong turn here:** blaming the division; dividing once per window is cheap, and you can even divide once at the end.

## 6. Tool and invariant
> A fixed-size window sum: after processing index `i ≥ k − 1`, `s` equals `sum(nums[i − k + 1 .. i])`, maintained by adding `nums[i]` and subtracting `nums[i − k]`.

**Common wrong turn here:** subtracting `nums[i − k + 1]` (the element still inside) instead of `nums[i − k]` (the one that just left).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `s = sum(nums[:k])`, `best = s`.
2. For `i` from k to n − 1: `s += nums[i] − nums[i − k]`; `best = max(best, s)`.
3. Return `best / k` (compare sums, divide once).

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 12, -5, -6, 50, 3], k = 4` | `12.75` | the ordinary case |
| `nums = [5], k = 1` | `5.0` | n = k = 1 |
| `nums = [-5, -3, -7], k = 3` | `-5.0` | one window, negative average |
| `nums = [0, 4, 0, 3, 2], k = 1` | `4.0` | k = 1 is the maximum element |
| `nums = [-1, -2, -3, -4], k = 2` | `-1.5` | all negative; best window at the start |
| `nums = [3, 3, 4, 3, 0], k = 3` | `3.3333333333333335` | a non-terminating average (10 / 3) |

**Common wrong turn here:** integer division (`//`), which truncates 12.75 to 12.

## If you got stuck
- **At step 3:** a comprehension gap. Write out the windows of the first example with their sums; the answer is the largest sum divided by k.
- **At step 5:** the real algorithmic difficulty here is small: neighbouring windows differ by one element in and one out.
- **At step 7:** an implementation problem. Check which element leaves (`i − k`) and use true division at the end.
