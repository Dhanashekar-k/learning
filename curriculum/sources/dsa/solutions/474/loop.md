# 474. Ones and Zeroes: model 7-step loop

[LeetCode 474](https://leetcode.com/problems/ones-and-zeroes/) · Day 31, optional · Tools allowed: Days 1 to 31 (grid DP and knapsack, Day 31)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 600 binary strings, 1 ≤ m, n ≤ 100 [Likely].
- 2-D 0/1 knapsack: 600 · 101 · 101 ≈ 6 · 10^6 updates, a few seconds in Python [Likely].

**Common wrong turn here:** greedily taking the shortest strings.

## 2. Contract
- **Input:** `strs`, m (zeros budget), n (ones budget).
- **Output:** the size of the largest subset within both budgets [Certain].
- **Edge cases the output must handle:**
  - a string that alone exceeds a budget;
  - n = 0;
  - duplicate strings.

**Common wrong turn here:** treating the budgets as a single combined budget.

## 3. Brute force
Try every subset. Time O(2^L · L), space O(L) [Certain].

**Common wrong turn here:** counting characters per subset from scratch (fine for a brute force).

## 4. Target complexity
O(L · m · n) [Certain].

**Common wrong turn here:** nothing much faster in general.

## 5. Redundancy
> Subsets with the same zero and one totals behave the same for the rest of the list, so a table indexed by (zeros used, ones used) replaces the enumeration.

**Common wrong turn here:** not naming the two-budget state.

## 6. Tool and invariant
> dp[i][j] = the largest subset of processed strings using at most i zeros and j ones; each string updates i and j downward so it is used at most once.

**Common wrong turn here:** iterating budgets upward (reuses a string).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. dp = (m + 1) × (n + 1) zeros.
2. For each string with (z, o): for i from m down to z, j from n down to o: dp[i][j] = max(dp[i][j], dp[i − z][j − o] + 1).
3. Return dp[m][n].

| Input | Expected | What it catches |
|---|---|---|
| `strs = ["10", "0001", "111001", "1", "0"], m = 5, n = 3` | `4` | the ordinary case |
| `strs = ["10", "0", "1"], m = 1, n = 1` | `2` | small budgets |
| `strs = ["111"], m = 1, n = 1` | `0` | too big alone |
| `strs = ["0", "0", "1"], m = 2, n = 0` | `2` | zero ones budget |

**Common wrong turn here:** no test where a string alone is too big.

## If you got stuck
- **At step 3:** a comprehension gap. List the subsets of the second test.
- **At step 5:** the real algorithmic difficulty. What do two subsets with the same totals have in common?
- **At step 7:** an implementation problem. Iterate both budgets downward.
