# 2006. Count Number of Pairs With Absolute Difference K: model 7-step loop

[LeetCode 2006](https://leetcode.com/problems/count-number-of-pairs-with-absolute-difference-k/) · Day 2, core · Tools allowed: what Days 1 and 2 teach (complexity budgets, Python's `dict` and `Counter`).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 200; values between 1 and 100; k between 1 and 99 [Likely].
- n^2/2 = 2·10^4 checks: the brute force fits easily; the small value range also allows a counting array [Certain].
- k ≥ 1, so a pair never needs two copies of the same value [Certain].

**Common wrong turn here:** not noticing k ≥ 1, then worrying about pairing an element with itself.

## 2. Contract
- **Input:** a list `nums` and an integer `k`.
- **Output:** the number of index pairs `i < j` with `|nums[i] − nums[j]| == k` [Certain].
- **Edge cases the output must handle:**
  - duplicates on both sides of the difference (`[1, 2, 2, 1]`, k = 1 has four pairs);
  - no pair at all;
  - a single element;
  - the smaller value appearing after the larger one.

**Common wrong turn here:** counting distinct value pairs instead of index pairs, which undercounts duplicates.

## 3. Brute force
Check every pair `i < j`. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** testing only `nums[j] - nums[i] == k`, which misses pairs where the larger value comes first.

## 4. Target complexity
The constraints accept O(n^2); one pass gives O(n) [Certain].

**Common wrong turn here:** sorting and using two pointers, which works but makes duplicate handling fiddly for no gain at this size.

## 5. Redundancy
> The brute force checks each earlier element one at a time, though it only needs how many earlier elements equal `x − k` or `x + k`.

**Common wrong turn here:** naming the waste as "the absolute value"; the cost is the scan, not the arithmetic.

## 6. Tool and invariant
> A running count where `seen[v]` is the number of earlier elements equal to `v`; the new pairs ending at `x` are `seen[x − k] + seen[x + k]`, and because k ≥ 1 those two keys are different, so nothing is counted twice.

**Common wrong turn here:** looking up only `x − k`, which counts each pair only when the smaller value comes first.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `total = 0`, `seen = {}`.
2. For each `x`: add `seen.get(x - k, 0) + seen.get(x + k, 0)` to `total`, then increment `seen[x]`.
3. Return `total`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 2, 2, 1], k = 1` | `4` | duplicates on both sides |
| `nums = [1, 3], k = 3` | `0` | no pair |
| `nums = [3, 2, 1, 5, 4], k = 2` | `3` | larger values before smaller ones |
| `nums = [7], k = 5` | `0` | a single element |
| `nums = [2, 4, 2, 4], k = 2` | `4` | each 2 pairs with each 4 |

**Common wrong turn here:** testing only increasing arrays, where the `x - k` lookup alone looks correct.

## If you got stuck
- **At step 3:** a comprehension gap. List the pairs for `[1, 2, 2, 1]`, k = 1 by index; there are four.
- **At step 5:** the real algorithmic difficulty. For a given `x`, its partners are only `x − k` and `x + k`; counting earlier copies of those two values replaces the scan.
- **At step 7:** an implementation problem. Look up both neighbours, and add before you increment.
