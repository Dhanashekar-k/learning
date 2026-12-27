# 279. Perfect Squares: model 7-step loop

[LeetCode 279](https://leetcode.com/problems/perfect-squares/) · Day 29, optional · Tools allowed: Days 1 to 29 (recursion with memoisation and 1-D DP, Day 29)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^4 [Likely].
- DP over 0..n with √n choices each is about 10^6 steps [Certain].

**Common wrong turn here:** greedily taking the largest square (12 = 9 + 1 + 1 + 1 uses 4, but 4 + 4 + 4 uses 3).

## 2. Contract
- **Input:** n.
- **Output:** the least number of perfect squares summing to n [Certain].
- **Edge cases the output must handle:**
  - n itself a square (1);
  - n = 7 (needs 4);
  - n = 1.

**Common wrong turn here:** counting 0 as a square.

## 3. Brute force
Plain recursion: f(n) = 1 + min over squares k² ≤ n of f(n − k²). Time exponential, space O(n) recursion [Certain].

**Common wrong turn here:** no base case at 0.

## 4. Target complexity
O(n √n) [Certain].

**Common wrong turn here:** O(√n) via number theory (not needed, but see Approach 2).

## 5. Redundancy
> The recursion recomputes f(m) for the same m along many paths, though each f(m) depends only on m, so a table over 0..n computes each value once.

**Common wrong turn here:** not naming the overlapping subproblems.

## 6. Tool and invariant
> dp[m] = least squares summing to m, filled for m = 1..n from dp[m − k²] with k² ≤ m; dp[0] = 0.

**Common wrong turn here:** starting dp with 0 everywhere instead of infinity.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. dp = [0] + [∞] · n; squares up to n.
2. For m in 1..n: dp[m] = 1 + min dp[m − s].
3. Return dp[n].

| Input | Expected | What it catches |
|---|---|---|
| `n = 12` | `3` | greedy fails |
| `n = 13` | `2` | two squares |
| `n = 1` | `1` | smallest |
| `n = 7` | `4` | needs four |

**Common wrong turn here:** no test where greedy fails.

## If you got stuck
- **At step 3:** a comprehension gap. Try greedy on 12 and compare with 4 + 4 + 4.
- **At step 5:** the real algorithmic difficulty. Which f(m) values repeat?
- **At step 7:** an implementation problem. Fill the table bottom-up.
