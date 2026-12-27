# 1493. Longest Subarray of 1's After Deleting One Element: model 7-step loop

[LeetCode 1493](https://leetcode.com/problems/longest-subarray-of-1s-after-deleting-one-element/) · Day 1 cold set (baseline, unlabelled) · Best tool: a sliding window that holds at most one zero, taught on Day 5.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n is up to 10^5 and every element is 0 or 1 [Likely].
- O(n^2) is 5·10^9 steps, far too slow; the budget is O(n) or O(n log n) [Certain].

**Common wrong turn here:** missing that exactly one deletion is mandatory, which changes the all-ones answer.

## 2. Contract
- **Input:** a list `nums` of 0s and 1s.
- **Output:** the length of the longest run of 1s left after deleting exactly one element [Certain].
- **Edge cases the output must handle:**
  - all ones (`[1, 1, 1]`): you must still delete one, so the answer is n - 1;
  - all zeros: 0;
  - a single element: 0 whatever it is;
  - two runs separated by exactly one zero join; separated by two zeros they do not.

**Common wrong turn here:** returning n for an all-ones array, as if deleting were optional.

## 3. Brute force
For each index `i`, delete it and measure the longest run of 1s in what remains. Time O(n^2), space O(1) if you skip index `i` while scanning instead of copying [Certain].

**Common wrong turn here:** only trying to delete zeros, which misses the all-ones case where a 1 must go.

## 4. Target complexity
O(n), one pass [Certain].

**Common wrong turn here:** settling for O(n log n) with a binary search on the answer, which works but builds machinery the problem does not need.

## 5. Redundancy
> The brute force rescans the whole array for every deleted position, though deleting position `i` only joins the run of 1s ending just before `i` with the run starting just after it.

**Common wrong turn here:** describing the waste as "copying the array", which is an implementation cost, not the recomputation.

## 6. Tool and invariant
> Keep a window `[l, r]` that contains at most one zero, moving `l` right only when a second zero enters; after that adjustment it is the longest such window ending at `r`, and deleting one element from it leaves `r - l` ones.

**Common wrong turn here:** recording `r - l + 1`, forgetting that one element of the window is the deletion.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `l = 0`, `zeros = 0`, `best = 0`.
2. For each `r`: if `nums[r] == 0`, increment `zeros`.
3. While `zeros > 1`: if `nums[l] == 0`, decrement `zeros`; advance `l`.
4. Record `best = max(best, r - l)` (window length minus the deleted element).
5. Return `best`. An all-ones array ends with window length n, giving n - 1.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 1, 0, 1]` | `3` | the zero is deleted and two runs join |
| `nums = [0, 1, 1, 1, 0, 1, 1, 0, 1]` | `5` | several zeros; the window must drop the left one |
| `nums = [1, 1, 1]` | `2` | the deletion is mandatory |
| `nums = [0, 0, 0]` | `0` | no ones at all |
| `nums = [1]` | `0` | single element |
| `nums = [1, 0, 0, 1, 1]` | `2` | two zeros in a row do not join runs |

**Common wrong turn here:** forgetting the single-element input, where `r - l` gives 0 correctly only if the window is not reset to empty.

## If you got stuck
- **At step 3:** a comprehension gap. Write the answer for `[1, 1, 1]` and for `[1, 0, 1]` by hand before anything else.
- **At step 5:** the real algorithmic difficulty. Look at what one deletion can do: it can only merge the two runs next to it. That turns the problem into "longest stretch with at most one zero".
- **At step 7:** an implementation problem. Usually `r - l + 1` versus `r - l`, or `if` instead of `while` when shrinking; check both against `[1, 1, 1]` and `[1, 0, 0, 1]`.
