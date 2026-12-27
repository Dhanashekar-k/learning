# 1335. Minimum Difficulty of a Job Schedule: model 7-step loop

[LeetCode 1335](https://leetcode.com/problems/minimum-difficulty-of-a-job-schedule/) · Day 50 (repair) · Tools allowed: Days 1 to 50 (partition DP, Days 29 and 31; monotonic stack optimisation, Day 9).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 300 jobs; 1 ≤ d ≤ 10; difficulties 0 to 1000 [Likely].
- Splits are C(n − 1, d − 1); DP over (day, last job) is O(d · n^2) = 9·10^5 [Certain].

**Common wrong turn here:** forgetting to return −1 when n < d.

## 2. Contract
- **Input:** `jobDifficulty`, d.
- **Output:** the minimum sum over days of each day's hardest job, splitting the jobs in order into d non-empty days; −1 if impossible [Certain].
- **Edge cases the output must handle:**
  - n < d (−1);
  - n == d (sum of all);
  - d = 1 (max of all).

**Common wrong turn here:** allowing empty days.

## 3. Brute force
Try every way to place d − 1 cuts among the n − 1 gaps. Time O(C(n − 1, d − 1) · n), space O(d) [Certain].

**Common wrong turn here:** cuts that create empty days.

## 4. Target complexity
O(d · n^2) [Certain].

**Common wrong turn here:** greedy cutting before the largest job.

## 5. Redundancy
> Enumerating cut sets repeats the same prefix splits, though the best cost of finishing the first i jobs in k days depends only on (k, i), so a table over days and prefixes fills each state once by choosing where the last day starts.

**Common wrong turn here:** "splits repeat" without the (days, prefix) state.

## 6. Tool and invariant
> `dp[k][i]` = minimum difficulty for the first i jobs in k days; `dp[k][i] = min over j in k−1..i−1 of dp[k−1][j] + max(jobs[j..i−1])`, scanning j downward with a running max.

**Common wrong turn here:** letting j go below k − 1, which leaves an earlier day empty.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Return −1 if n < d; dp[0][0] = 0, others inf.
2. For each k and i, scan j downward with a running max.
3. Return dp[d][n].

| Input | Expected | What it catches |
|---|---|---|
| `jobDifficulty = [6, 5, 4, 3, 2, 1], d = 2` | `7` | the ordinary case |
| `jobDifficulty = [9, 9, 9], d = 4` | `-1` | too few jobs |
| `jobDifficulty = [1, 1, 1], d = 3` | `3` | one job per day |
| `jobDifficulty = [7, 1, 7, 1, 7, 1], d = 3` | `15` | repeated peaks |
| `jobDifficulty = [11, 111, 22, 222, 33, 333, 44, 444], d = 6` | `843` | many days |

**Common wrong turn here:** no n < d test.

## If you got stuck
- **At step 3:** a comprehension gap. Split the first test into two days by hand.
- **At step 5:** the real algorithmic difficulty. What two numbers describe a subproblem?
- **At step 7:** an implementation problem. Keep every earlier day non-empty: j ≥ k − 1.
