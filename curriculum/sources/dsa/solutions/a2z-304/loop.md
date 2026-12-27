# Best time to buy and sell stock IV: model 7-step loop

[Best Time to Buy and Sell Stock IV (LeetCode 188, Striver A2Z item)](https://leetcode.com/problems/best-time-to-buy-and-sell-stock-iv/) · Day 33, optional · Tools allowed: Days 1 to 33 (state-machine DP and memoised search, Day 33)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ k ≤ 100, 1 ≤ n ≤ 1000 [Likely].
- O(n · k) = 10^5 [Certain].

**Common wrong turn here:** sorting the rising runs and taking the k largest (runs can merge or split profitably).

## 2. Contract
- **Input:** k, `prices`.
- **Output:** the maximum profit with at most k transactions [Certain].
- **Edge cases the output must handle:**
  - k ≥ n / 2 (unlimited);
  - one day;
  - falling prices.

**Common wrong turn here:** requiring exactly k transactions.

## 3. Brute force
Recursion over (day, transactions left, holding) with no memo. Time O(2^n), space O(n) [Certain].

**Common wrong turn here:** decrementing the count on both buy and sell.

## 4. Target complexity
O(n · k) [Certain].

**Common wrong turn here:** O(n log n) with the run-merging technique (advanced).

## 5. Redundancy
> The recursion revisits the same (day, transactions left, holding) states, though there are only n · k · 2 of them and each depends on the next day's states.

**Common wrong turn here:** not naming the state triple.

## 6. Tool and invariant
> buy[j] = best profit holding a share with j transactions started; sell[j] = best profit not holding after j completed; for each price update j = 1..k: buy[j] = max(buy[j], sell[j − 1] − p), sell[j] = max(sell[j], buy[j] + p).

**Common wrong turn here:** initialising buy[j] with 0 (holding requires a purchase, so it must start at −∞).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If 2k ≥ n, sum all positive day-to-day gains.
2. Else run the 2k-state machine.
3. Return sell[k].

| Input | Expected | What it catches |
|---|---|---|
| `k = 2, prices = [2, 4, 1]` | `2` | the ordinary case |
| `k = 2, prices = [3, 2, 6, 5, 0, 3]` | `7` | two transactions |
| `k = 1, prices = [1]` | `0` | one day |
| `k = 3, prices = [1, 2, 1, 2, 1, 2, 1, 2]` | `3` | k limits gains |

**Common wrong turn here:** no test where k binds.

## If you got stuck
- **At step 3:** a comprehension gap. Find the best three transactions in the last test.
- **At step 5:** the real algorithmic difficulty. What must you remember at each day?
- **At step 7:** an implementation problem. Handle large k separately.
