# 309. Best Time to Buy and Sell Stock with Cooldown: model 7-step loop

[LeetCode 309](https://leetcode.com/problems/best-time-to-buy-and-sell-stock-with-cooldown/) · Day 33 · Tools allowed: Days 1 to 33 (state-machine DP, Day 33).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 5000; 0 ≤ prices[i] ≤ 1000; any number of transactions; after a sell, the next day cannot be a buy [Likely].
- Choices per day make the search exponential; a 3-state DP is O(n) [Certain].

**Common wrong turn here:** reusing the greedy from 122, which may sell and rebuy on consecutive days.

## 2. Contract
- **Input:** `prices`.
- **Output:** the largest total profit with at most one share held and a one-day cooldown after each sell [Certain].
- **Edge cases the output must handle:**
  - one day;
  - prices only fall;
  - two rises separated by one day, where the cooldown forces a choice.

**Common wrong turn here:** applying the cooldown after buys too.

## 3. Brute force
Recursively decide each day: buy (if free and not cooling down), sell (if holding, which forces the next day to rest) or wait. Time O(2^n), space O(n) [Certain].

**Common wrong turn here:** forgetting that the day after a sell is a forced rest, not a free choice.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** an O(n^2) DP over the last sell day.

## 5. Redundancy
> The search reaches each day in only three possible situations (holding, just sold, free), though it re-solves the rest of the days every time, so three running values replace the whole tree.

**Common wrong turn here:** two states only (holding, not holding), which cannot express the cooldown.

## 6. Tool and invariant
> After day i: `hold` = best profit holding a share, `sold` = best profit having sold today, `rest` = best profit free and allowed to buy tomorrow; `hold' = max(hold, rest − p)`, `sold' = hold + p`, `rest' = max(rest, sold)`.

**Common wrong turn here:** buying from `sold` instead of `rest`, which skips the cooldown.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `hold, sold, rest = −inf, 0, 0`.
2. For each price, update the three states from the old values at once.
3. Return `max(sold, rest)`.

| Input | Expected | What it catches |
|---|---|---|
| `prices = [1, 2, 3, 0, 2]` | `3` | the ordinary case |
| `prices = [1]` | `0` | one day |
| `prices = [2, 1]` | `0` | only falls |
| `prices = [1, 4, 2, 7]` | `6` | cooldown forbids selling at 4 and rebuying at 2 |
| `prices = [1, 2, 4]` | `3` | one long rise |

**Common wrong turn here:** no test where the cooldown changes the answer.

## If you got stuck
- **At step 3:** a comprehension gap. Why is [1, 4, 2, 7] not 8?
- **At step 5:** the real algorithmic difficulty. Name the three situations a day can end in.
- **At step 7:** an implementation problem. Update all three states from the previous day's values.
