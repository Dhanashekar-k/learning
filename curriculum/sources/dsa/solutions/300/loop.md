# 300. Longest Increasing Subsequence: model 7-step loop

[LeetCode 300](https://leetcode.com/problems/longest-increasing-subsequence/) · Day 30 · Tools allowed: Days 1 to 30 (subsequence DP, Day 30; binary search, Day 10).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 2500; −10^4 ≤ nums[i] ≤ 10^4 [Likely].
- O(n^2) = 6.25·10^6 passes; the follow-up asks for O(n log n) [Likely].

**Common wrong turn here:** looking for the longest increasing contiguous run.

## 2. Contract
- **Input:** `nums`.
- **Output:** the length of the longest strictly increasing subsequence [Certain].
- **Edge cases the output must handle:**
  - all equal (length 1);
  - one element;
  - strictly decreasing.

**Common wrong turn here:** allowing equal neighbours (non-decreasing).

## 3. Brute force
Try every subsequence and keep the longest increasing one. Time O(2^n · n), space O(n) [Certain].

**Common wrong turn here:** greedily taking the next larger element, which fails on [1, 5, 2, 3] (takes 1, 5 and stops at length 2).

## 4. Target complexity
O(n^2) is acceptable; O(n log n) with patience sorting [Certain].

**Common wrong turn here:** believing the tails array is itself an LIS.

## 5. Redundancy
> Enumerating subsequences re-examines every way to reach each element, though the longest increasing subsequence ending at index i depends only on i, and for each length only the smallest possible tail matters.

**Common wrong turn here:** naming only the O(n^2) state, without the "smallest tail" idea for the follow-up.

## 6. Tool and invariant
> Keep `tails`, where `tails[k]` is the smallest possible last value of an increasing subsequence of length k + 1; it is strictly increasing, so each x replaces the first tail ≥ x (found by binary search) or extends the array, and the answer is its length.

**Common wrong turn here:** using `bisect_right`, which allows equal values and computes the non-decreasing version.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `tails = []`.
2. For each x: `i = bisect_left(tails, x)`; append if i is the length, else `tails[i] = x`.
3. Return `len(tails)`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [10, 9, 2, 5, 3, 7, 101, 18]` | `4` | the ordinary case |
| `nums = [0, 1, 0, 3, 2, 3]` | `4` | replacements |
| `nums = [7, 7, 7, 7]` | `1` | strictness |
| `nums = [5]` | `1` | one element |
| `nums = [1, 5, 2, 3]` | `3` | greedy fails |

**Common wrong turn here:** no all-equal test.

## If you got stuck
- **At step 3:** a comprehension gap. Find a length-4 subsequence in the first test.
- **At step 5:** the real algorithmic difficulty. For each length, why is a smaller tail always at least as good?
- **At step 7:** an implementation problem. bisect_left, not bisect_right.
