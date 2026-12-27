# 53. Maximum Subarray: model 7-step loop

[LeetCode 53](https://leetcode.com/problems/maximum-subarray/) · Day 30 · Tools allowed: Days 1 to 30 (prefix sums, Day 6; Kadane's algorithm, Day 30).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^5; −10^4 ≤ nums[i] ≤ 10^4 [Likely].
- O(n^2) pairs is 10^10: too slow. O(n) [Certain].

**Common wrong turn here:** a sliding window, which needs non-negative values to know when to shrink.

## 2. Contract
- **Input:** `nums`.
- **Output:** the largest sum of a non-empty contiguous subarray [Certain].
- **Edge cases the output must handle:**
  - all negative (the largest single element);
  - a single element;
  - zeros mixed with negatives.

**Common wrong turn here:** returning 0 for an all-negative array (the empty subarray is not allowed).

## 3. Brute force
For every start, extend to every end with a running sum. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** recomputing each sum from scratch, O(n^3).

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** stopping at divide and conquer, O(n log n).

## 5. Redundancy
> For each end the brute force tries every start, though the best subarray ending at i is either nums[i] alone or nums[i] added to the best subarray ending at i − 1, so one value per end suffices.

**Common wrong turn here:** "sums repeat" without the extend-or-restart choice.

## 6. Tool and invariant
> Kadane: `cur` is the best sum of a subarray ending at the current index, `cur = max(x, cur + x)`; the answer is the largest `cur` seen.

**Common wrong turn here:** resetting `cur` to 0 when it goes negative and then reporting 0 for all-negative input.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `cur = best = nums[0]`.
2. For each later x: `cur = max(x, cur + x)`, `best = max(best, cur)`.
3. Return `best`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [-2, 1, -3, 4, -1, 2, 1, -5, 4]` | `6` | the ordinary case |
| `nums = [1]` | `1` | one element |
| `nums = [5, 4, -1, 7, 8]` | `23` | keep a negative inside |
| `nums = [-3, -1, -2]` | `-1` | all negative |
| `nums = [-1, 0, -2]` | `0` | zero is the best |

**Common wrong turn here:** no all-negative test.

## If you got stuck
- **At step 3:** a comprehension gap. In the first test, find the subarray summing to 6.
- **At step 5:** the real algorithmic difficulty. When is extending the previous subarray worse than starting fresh?
- **At step 7:** an implementation problem. Initialise with nums[0], not 0.
