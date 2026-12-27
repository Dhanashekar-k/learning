# 121. Best Time to Buy and Sell Stock: model 7-step loop

[LeetCode 121](https://leetcode.com/problems/best-time-to-buy-and-sell-stock/) · Day 32 · Tools allowed: Days 1 to 32 (one pass with a running minimum; Kadane, Day 30).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^5; 0 ≤ prices[i] ≤ 10^4 [Likely].
- O(n^2) pairs is 5·10^9: too slow. O(n) [Certain].

**Common wrong turn here:** buying at the global minimum and selling at the global maximum, which ignores order.

## 2. Contract
- **Input:** `prices`, one per day.
- **Output:** the largest profit from one buy followed by one later sell, or 0 if no profit is possible [Certain].
- **Edge cases the output must handle:**
  - prices only fall (0);
  - one day (0);
  - the minimum comes after the maximum.

**Common wrong turn here:** returning a negative number when prices only fall.

## 3. Brute force
Every buy day with every later sell day. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** allowing sell on the same day and calling it a transaction (harmless, profit 0).

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** sorting the prices.

## 5. Redundancy
> For each sell day the brute force tries every earlier buy day, though the best buy for that sell day is simply the cheapest earlier price, which one running minimum keeps.

**Common wrong turn here:** "pairs repeat" without the running minimum.

## 6. Tool and invariant
> Scan left to right keeping `low`, the minimum price so far; the best profit selling today is `price − low`, and the answer is the largest such value (never below 0).

**Common wrong turn here:** updating `low` before computing today's profit, which is still correct but hides the reasoning; updating it after makes "buy strictly before sell" explicit.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `low = prices[0]`, `best = 0`.
2. For each price: `best = max(best, price − low)`, `low = min(low, price)`.
3. Return `best`.

| Input | Expected | What it catches |
|---|---|---|
| `prices = [7, 1, 5, 3, 6, 4]` | `5` | the ordinary case |
| `prices = [7, 6, 4, 3, 1]` | `0` | prices only fall |
| `prices = [1]` | `0` | one day |
| `prices = [2, 4, 1]` | `2` | the minimum comes last |
| `prices = [3, 3]` | `0` | flat |

**Common wrong turn here:** no test where the global minimum is after the maximum.

## If you got stuck
- **At step 3:** a comprehension gap. Why is the answer for [2, 4, 1] not 3?
- **At step 5:** the real algorithmic difficulty here is small: for each sell day, only the cheapest earlier day matters.
- **At step 7:** an implementation problem. Start best at 0.
