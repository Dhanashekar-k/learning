# 209. Minimum Size Subarray Sum: model 7-step loop

[LeetCode 209](https://leetcode.com/problems/minimum-size-subarray-sum/) · Day 5, core · Tools allowed: Days 1 to 5 (variable-size sliding window).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- target between 1 and 10^9; n up to 10^5; every value between 1 and 10^4 (strictly positive) [Likely].
- O(n^2) = 5·10^9 is too slow; O(n) or O(n log n) fits, and the follow-up asks for an O(n log n) method too [Likely].
- Positivity is the key constraint: extending a window always increases its sum [Certain].

**Common wrong turn here:** overlooking that all values are positive; without that, the window method below is wrong.

## 2. Contract
- **Input:** a positive integer `target` and a list `nums` of positive integers.
- **Output:** the minimum length of a contiguous subarray whose sum is at least `target`, or 0 if none exists [Certain].
- **Edge cases the output must handle:**
  - no subarray reaches the target (total < target): 0;
  - a single element reaches it: 1;
  - only the whole array reaches it: n;
  - "at least", not "exactly".

**Common wrong turn here:** looking for a sum exactly equal to `target`.

## 3. Brute force
For each start, extend to the right accumulating the sum until it reaches the target; keep the shortest. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** not breaking out of the inner loop once the target is reached, which keeps extending a window that can only get longer.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** stopping at O(n log n) with prefix sums and binary search; it is the follow-up's answer, not the best one.

## 5. Redundancy
> The brute force restarts the sum from every left edge, though with positive numbers the best left edge for one right end is never to the left of the best left edge for the previous right end.

**Common wrong turn here:** describing the waste as "summing the same elements"; true, but the reason it can be avoided is the monotone left edge.

## 6. Tool and invariant
> A window `[l, r]` with running sum `s`: after adding `nums[r]`, shrink from the left while `s ≥ target`, recording each length; a left edge dropped this way can never start a shorter valid window for a later right end, because extending to the right only adds length.

**Common wrong turn here:** shrinking with `if` instead of `while`, which removes at most one element per step and misses shorter windows.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `l = 0`, `s = 0`, `best = infinity`.
2. For each `r`: `s += nums[r]`; while `s >= target`: `best = min(best, r − l + 1)`, `s -= nums[l]`, `l += 1`.
3. Return `best` if it is finite, else 0.

| Input | Expected | What it catches |
|---|---|---|
| `target = 7, nums = [2, 3, 1, 2, 4, 3]` | `2` | the ordinary case |
| `target = 4, nums = [1, 4, 4]` | `1` | a single element suffices |
| `target = 11, nums = [1, 1, 1, 1, 1, 1, 1, 1]` | `0` | impossible |
| `target = 15, nums = [1, 2, 3, 4, 5]` | `5` | only the whole array |
| `target = 11, nums = [1, 2, 3, 4, 5]` | `3` | the shortest window is at the end |
| `target = 1, nums = [1]` | `1` | smallest input |

**Common wrong turn here:** returning infinity (or n + 1) when nothing works.

## If you got stuck
- **At step 3:** a comprehension gap. "At least" and "contiguous" are the two words to underline.
- **At step 5:** the real algorithmic difficulty. The lesson's monotone argument: with positive values, a window that is valid stays valid when it grows, so shrink from the left as far as it stays valid and never move back.
- **At step 7:** an implementation problem. Record the length inside the shrink loop (before removing), and use `while`.
