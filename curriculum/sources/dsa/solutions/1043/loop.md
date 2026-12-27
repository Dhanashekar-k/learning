# 1043. Partition Array for Maximum Sum: model 7-step loop

[LeetCode 1043](https://leetcode.com/problems/partition-array-for-maximum-sum/) · Day 49 (coverage) · Tools allowed: Days 1 to 49 (1-D DP over the last block, Day 29).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 500; 1 ≤ k ≤ n; values 0 to 10^9 [Likely].
- The number of partitions is exponential; DP over the last block is O(n · k) [Certain].

**Common wrong turn here:** greedily extending the block around the largest value.

## 2. Contract
- **Input:** `arr`, k.
- **Output:** the largest possible sum after splitting arr into contiguous blocks of length ≤ k and replacing each block's values by its maximum [Certain].
- **Edge cases the output must handle:**
  - k = 1 (the plain sum);
  - k = n (n · max);
  - zeros.

**Common wrong turn here:** requiring all blocks to have length exactly k.

## 3. Brute force
Recursively choose the length of the first block (1..k) and recurse on the rest, without memoisation. Time O(k^n) worst case, space O(n) [Certain].

**Common wrong turn here:** forgetting that the last block may be shorter than k.

## 4. Target complexity
O(n · k) [Certain].

**Common wrong turn here:** interval DP over (i, j), O(n^3).

## 5. Redundancy
> The recursion solves the same suffix many times, though the best value of a prefix depends only on its length, so `dp[i]` over prefixes of length i can be filled once each.

**Common wrong turn here:** "subproblems repeat" without naming the state.

## 6. Tool and invariant
> `dp[i]` = best sum of arr[:i]; `dp[i] = max over L in 1..min(k, i) of dp[i − L] + L · max(arr[i − L:i])`, with the max maintained while L grows.

**Common wrong turn here:** recomputing max of the block from scratch for each L, which makes it O(n · k^2).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. dp[0] = 0.
2. For each i, extend L from 1 to k keeping a running max.
3. Return dp[n].

| Input | Expected | What it catches |
|---|---|---|
| `arr = [1, 15, 7, 9, 2, 5, 10], k = 3` | `84` | the ordinary case |
| `arr = [1, 4, 1, 5, 7, 3, 6, 1, 9, 9, 3], k = 4` | `83` | longer array |
| `arr = [1], k = 1` | `1` | one element |
| `arr = [3, 1, 2], k = 3` | `9` | k = n |
| `arr = [5, 0, 5], k = 1` | `10` | k = 1 |

**Common wrong turn here:** no k = n test.

## If you got stuck
- **At step 3:** a comprehension gap. Partition the first test to reach 84.
- **At step 5:** the real algorithmic difficulty. What decision does the last block make?
- **At step 7:** an implementation problem. Keep a running max as L grows.
