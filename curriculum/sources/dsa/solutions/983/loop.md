# 983. Minimum Cost For Tickets: model 7-step loop

[LeetCode 983](https://leetcode.com/problems/minimum-cost-for-tickets/) · Test 5, cold · Best tool: DP over calendar days or travel days (Day 29).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 to 365 travel days, strictly increasing, each from 1 to 365; three ticket prices (1-day, 7-day, 30-day), each 1 to 1000 [Likely].
- A DP over the 365 calendar days is O(365) [Certain].

**Common wrong turn here:** assuming longer passes are always cheaper per day, or always more expensive.

## 2. Contract
- **Input:** `days` and `costs = [c1, c7, c30]`.
- **Output:** the minimum total cost to cover every travel day [Certain].
- **Edge cases the output must handle:**
  - one travel day;
  - a 7-day pass cheaper than a 1-day pass;
  - clusters of travel days far apart.

**Common wrong turn here:** buying passes only on travel days is fine, but the pass must cover the following days, not the previous ones (or the reverse in a backward DP).

## 3. Brute force
At each uncovered travel day, try all three passes and recurse on the first travel day the pass does not cover. Time O(3^n), space O(n) [Certain].

**Common wrong turn here:** counting a 7-day pass as covering 7 travel days instead of 7 calendar days.

## 4. Target complexity
O(365) or O(n) time [Certain].

**Common wrong turn here:** a 2-D DP over (day, pass still active).

## 5. Redundancy
> The recursion re-solves the cheapest way to cover the travel days from the same day onward many times, though it depends only on that day, so one value per calendar day suffices.

**Common wrong turn here:** "branches repeat" without naming the day as the state.

## 6. Tool and invariant
> `dp[d]` = cheapest cost covering all travel days ≤ d: equal to `dp[d − 1]` on a non-travel day, else `min(dp[d − 1] + c1, dp[d − 7] + c7, dp[d − 30] + c30)` with negative indices treated as 0.

**Common wrong turn here:** forgetting to carry dp forward on non-travel days.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `dp = [0] · (last + 1)`, travel days in a set.
2. For d = 1..last, apply the recurrence.
3. Return `dp[last]`.

| Input | Expected | What it catches |
|---|---|---|
| `days = [1, 4, 6, 7, 8, 20], costs = [2, 7, 15]` | `11` | the ordinary case |
| `days = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 30, 31], costs = [2, 7, 15]` | `17` | 30-day pass |
| `days = [1], costs = [2, 7, 15]` | `2` | one day |
| `days = [1, 365], costs = [3, 1, 1]` | `2` | longer passes are cheaper |
| `days = [5, 6, 7, 8, 9, 10, 11], costs = [3, 10, 20]` | `10` | one 7-day pass |

**Common wrong turn here:** no test where a longer pass is cheaper than a 1-day pass.

## If you got stuck
- **At step 3:** a comprehension gap. Price the first test's best plan by hand.
- **At step 5:** the real algorithmic difficulty here is small: the last pass bought decides which earlier day you came from.
- **At step 7:** an implementation problem. Clamp d − 7 and d − 30 at 0.
