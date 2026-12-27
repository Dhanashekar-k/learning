# 746. Min Cost Climbing Stairs: model 7-step loop

[LeetCode 746](https://leetcode.com/problems/min-cost-climbing-stairs/) · Day 29 · Tools allowed: Days 1 to 29 (1-D DP, Day 29).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 2 ≤ len(cost) ≤ 1000; 0 ≤ cost[i] ≤ 999 [Likely].
- Enumerating paths is exponential; O(n) DP is the target [Certain].

**Common wrong turn here:** a greedy "always step onto the cheaper of the next two", which can be wrong.

## 2. Contract
- **Input:** `cost`, where cost[i] is paid when you stand on step i; you may start on step 0 or step 1 and move 1 or 2 steps.
- **Output:** the minimum total paid to get past the last step (to index n) [Certain].
- **Edge cases the output must handle:**
  - two steps (pay the cheaper one, then jump to the top);
  - zero costs;
  - the top is index n, beyond the array.

**Common wrong turn here:** treating the last step as the destination instead of the position after it.

## 3. Brute force
`best(i) = cost[i] + min(best(i + 1), best(i + 2))` with `best(i) = 0` for i ≥ n, answer `min(best(0), best(1))`, by plain recursion. Time O(φ^n), space O(n) [Certain].

**Common wrong turn here:** forgetting that the start may be step 1.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** Dijkstra on the steps, correct but heavier than needed.

## 5. Redundancy
> The recursion solves best(i) for the same i many times, though best(i) depends only on best(i + 1) and best(i + 2), so one pass over the indices computes each once.

**Common wrong turn here:** "paths overlap" without naming the subproblem as "cheapest way from step i".

## 6. Tool and invariant
> Let `dp[i]` be the cheapest cost to stand on step i having paid for it: `dp[i] = cost[i] + min(dp[i − 1], dp[i − 2])` with `dp[0] = cost[0]`, `dp[1] = cost[1]`; the answer is `min(dp[n − 1], dp[n − 2])`.

**Common wrong turn here:** returning `dp[n − 1]`, which forces standing on the last step.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `a, b = cost[0], cost[1]`.
2. For i from 2: `a, b = b, cost[i] + min(a, b)`.
3. Return `min(a, b)`.

| Input | Expected | What it catches |
|---|---|---|
| `cost = [10, 15, 20]` | `15` | start on step 1 |
| `cost = [1, 100, 1, 1, 1, 100, 1, 1, 100, 1]` | `6` | the ordinary case |
| `cost = [0, 0]` | `0` | zero costs |
| `cost = [5, 3]` | `3` | two steps |
| `cost = [1, 2, 3]` | `2` | jump from step 1 straight past the end |

**Common wrong turn here:** no test where the last step should be skipped.

## If you got stuck
- **At step 3:** a comprehension gap. Mark where "the top" is in the first test.
- **At step 5:** the real algorithmic difficulty here is small: the cheapest way onto step i comes from i − 1 or i − 2.
- **At step 7:** an implementation problem. The answer is the min of the last two values.
