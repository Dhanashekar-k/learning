# 2140. Solving Questions With Brainpower: model 7-step loop

[LeetCode 2140](https://leetcode.com/problems/solving-questions-with-brainpower/) · Test 5, cold · Best tool: 1-D DP over suffixes (Day 29).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^5; 1 ≤ points, brainpower ≤ 10^5; the total can exceed 32 bits [Likely].
- O(n) DP; recursion would be 10^5 deep, so fill bottom-up [Certain].

**Common wrong turn here:** greedily solving the highest-point question first.

## 2. Contract
- **Input:** `questions[i] = [points, brainpower]`, processed in order; solving question i earns its points and skips the next brainpower questions.
- **Output:** the most points obtainable [Certain].
- **Edge cases the output must handle:**
  - one question;
  - a skip that runs past the end;
  - skipping a question to reach better ones.

**Common wrong turn here:** skipping brainpower − 1 questions instead of brainpower.

## 3. Brute force
`best(i) = max(best(i + 1), points[i] + best(i + brainpower[i] + 1))` by plain recursion. Time O(2^n), space O(n) [Certain].

**Common wrong turn here:** reordering questions (the order is fixed).

## 4. Target complexity
O(n) time and space [Certain].

**Common wrong turn here:** memoised recursion 10^5 deep without raising the limit.

## 5. Redundancy
> The recursion solves the best score from question i onward many times, though it depends only on i, and the choice at i looks only further right, so filling from the end computes each once.

**Common wrong turn here:** "branches repeat" without choosing suffixes (looking right) as the subproblem.

## 6. Tool and invariant
> `dp[i]` = best score using questions i..n − 1: `dp[i] = max(dp[i + 1], points[i] + dp[min(n, i + brainpower[i] + 1)])`, filled from i = n − 1 down to 0.

**Common wrong turn here:** indexing past the end instead of clamping to n.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `dp = [0] · (n + 1)`.
2. For i from n − 1 down to 0, apply the recurrence.
3. Return `dp[0]`.

| Input | Expected | What it catches |
|---|---|---|
| `questions = [[3, 2], [4, 3], [4, 4], [2, 5]]` | `5` | the ordinary case |
| `questions = [[1, 1], [2, 2], [3, 3], [4, 4], [5, 5]]` | `7` | skip the first to gain more |
| `questions = [[5, 1]]` | `5` | one question |
| `questions = [[1, 100], [2, 1], [3, 1]]` | `3` | skip past the end |
| `questions = [[21, 5], [92, 3], [74, 2], [39, 4], [58, 2], [5, 5], [49, 4], [65, 3]]` | `157` | larger mix |

**Common wrong turn here:** no test where a skip runs past the end.

## If you got stuck
- **At step 3:** a comprehension gap. Work out the second test by hand.
- **At step 5:** the real algorithmic difficulty here is small: each choice only looks to the right, so fill from the right.
- **At step 7:** an implementation problem. Clamp the jump index at n.
