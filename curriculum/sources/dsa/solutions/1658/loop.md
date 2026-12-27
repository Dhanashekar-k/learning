# 1658. Minimum Operations to Reduce X to Zero: model 7-step loop

[LeetCode 1658](https://leetcode.com/problems/minimum-operations-to-reduce-x-to-zero/) · Test 1 cold set (unlabelled) · Best tool: a sliding window on the kept middle part, taught on Day 5 (prefix sums with a hash map, Day 6, also work).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 10^5; values between 1 and 10^4 (positive); x between 1 and 10^9 [Likely].
- Trying every split between left and right removals is O(n^2) = 10^10 even with prefix sums: too slow; O(n) fits [Certain].
- Positive values make window sums monotone, so a sliding window is valid [Certain].

**Common wrong turn here:** a greedy that removes the larger end each time, which fails (`[3, 2, 20, 1, 1, 3]`, x = 10).

## 2. Contract
- **Input:** a list `nums` and an integer `x`.
- **Output:** the minimum number of elements removed from the two ends (any mix of left and right) whose removed values sum to exactly x; −1 if impossible [Certain].
- **Edge cases the output must handle:**
  - x larger than the total: −1;
  - x equal to the total: remove everything (n);
  - the answer uses only one side;
  - no combination sums to exactly x.

**Common wrong turn here:** treating "reduce to zero" as "at least x", allowing overshoot.

## 3. Brute force
For every number of left removals i (0..n), find whether some number of right removals j with `i + j ≤ n` makes the removed sum x; keep the smallest `i + j`. With prefix and suffix sums this is O(n^2), space O(n) [Certain].

**Common wrong turn here:** letting the left and right removals overlap (`i + j > n`).

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** binary search over the number of operations; feasibility is not monotone in the count in the way that would need.

## 5. Redundancy
> The brute force tries every (left, right) split separately, though what remains is always one contiguous middle subarray whose sum must be exactly `total − x`, and the longest such subarray gives the fewest removals.

**Common wrong turn here:** "it recomputes prefix sums"; the waste is enumerating splits, which the complement view removes.

## 6. Tool and invariant
> Look for the longest subarray with sum exactly `target = total − x`: grow a window on the right and shrink from the left while its sum exceeds `target`; because values are positive, after shrinking the window is the only candidate ending at r, and a sum equal to `target` gives `n − length` removals.

**Common wrong turn here:** forgetting that `target = 0` is valid (remove everything), where the window must be allowed to be empty.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `target = sum(nums) − x`; if negative, return −1.
2. `l = 0`, `s = 0`, `longest = −1`. For each `r`: `s += nums[r]`; while `s > target` and `l <= r`: `s −= nums[l]`, `l += 1`; if `s == target`, `longest = max(longest, r − l + 1)`.
3. Handle `target == 0` (an empty middle): `longest = max(longest, 0)`.
4. Return `n − longest` if `longest ≥ 0`, else −1.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 1, 4, 2, 3], x = 5` | `2` | the ordinary case (right side only) |
| `nums = [5, 6, 7, 8, 9], x = 4` | `-1` | impossible |
| `nums = [3, 2, 20, 1, 1, 3], x = 10` | `5` | both sides; greedy fails |
| `nums = [1, 1], x = 3` | `-1` | x above the total |
| `nums = [5, 2, 3], x = 10` | `3` | x equals the total: remove all |
| `nums = [1, 1, 1], x = 1` | `1` | one removal from either end |

**Common wrong turn here:** returning `longest` instead of `n − longest`.

## If you got stuck
- **At step 3:** a comprehension gap. Write the removals for `[3, 2, 20, 1, 1, 3]`, x = 10, by hand and look at what stays.
- **At step 5:** the real algorithmic difficulty. Turn "remove from both ends" into "keep a middle": minimising removals is maximising the kept window, with a fixed target sum.
- **At step 7:** an implementation problem. Negative target, target 0, and `n − longest` are the three places this goes wrong.
