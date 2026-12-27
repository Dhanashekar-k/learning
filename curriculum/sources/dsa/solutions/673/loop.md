# 673. Number of Longest Increasing Subsequence: model 7-step loop

[LeetCode 673](https://leetcode.com/problems/number-of-longest-increasing-subsequence/) · Day 44 · Tools allowed: Days 1 to 44 (LIS DP with counts, Days 30 and 44; Fenwick tree, Day 41).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 2000; values within ±10^6; the answer fits a 32-bit integer [Likely].
- The O(n^2) DP with counts is 2·10^6 steps [Certain].

**Common wrong turn here:** patience sorting alone, which gives the length but not the count.

## 2. Contract
- **Input:** `nums`.
- **Output:** the number of strictly increasing subsequences of maximum length (counted by index sets) [Certain].
- **Edge cases the output must handle:**
  - all equal (n subsequences of length 1);
  - several ways to reach the same length;
  - strictly decreasing.

**Common wrong turn here:** counting distinct value sequences instead of index sets.

## 3. Brute force
Enumerate all subsequences, keep the increasing ones, count those of maximum length. Time O(2^n · n), space O(n) [Certain].

**Common wrong turn here:** allowing equal neighbours.

## 4. Target complexity
O(n^2), or O(n log n) with a Fenwick tree of (length, count) [Certain].

**Common wrong turn here:** storing all LIS paths.

## 5. Redundancy
> Enumerating subsequences repeats shared prefixes, though for each end index only two numbers matter: the longest increasing length ending there and how many subsequences achieve it.

**Common wrong turn here:** keeping only the length.

## 6. Tool and invariant
> `length[i]`, `count[i]`: for j < i with nums[j] < nums[i], a longer `length[j] + 1` replaces (count = count[j]), an equal one adds count[j]; the answer sums count[i] over i with the maximum length.

**Common wrong turn here:** summing counts of all ends instead of those with maximal length.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `length = [1] · n`, `count = [1] · n`.
2. Double loop with the replace/add rule.
3. Sum counts at the maximum length.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 3, 5, 4, 7]` | `2` | the ordinary case |
| `nums = [2, 2, 2, 2, 2]` | `5` | all equal |
| `nums = [1]` | `1` | one element |
| `nums = [1, 2, 4, 3, 5, 4, 7, 2]` | `3` | several branches |
| `nums = [3, 2, 1]` | `3` | decreasing |

**Common wrong turn here:** no all-equal test.

## If you got stuck
- **At step 3:** a comprehension gap. List the two longest subsequences of the first test.
- **At step 5:** the real algorithmic difficulty. Carry a count alongside each length.
- **At step 7:** an implementation problem. Replace on longer, add on equal.
