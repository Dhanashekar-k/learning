# 122. Best Time to Buy and Sell Stock II: model 7-step loop

[LeetCode 122](https://leetcode.com/problems/best-time-to-buy-and-sell-stock-ii/) · Day 32 · Tools allowed: Days 1 to 32 (greedy, Day 32; state DP, Day 29).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 3·10^4; 0 ≤ prices[i] ≤ 10^4; any number of transactions, holding at most one share; buying and selling on the same day is allowed [Likely].
- O(n) [Certain].

**Common wrong turn here:** hunting for valleys and peaks with nested loops and off-by-one boundary bugs.

## 2. Contract
- **Input:** `prices`.
- **Output:** the largest total profit from any sequence of non-overlapping buy-sell pairs [Certain].
- **Edge cases the output must handle:**
  - prices only fall (0);
  - prices only rise (last − first);
  - one day.

**Common wrong turn here:** limiting the answer to one transaction.

## 3. Brute force
At each day choose to buy, sell or wait, depending on whether a share is held; try all choices recursively. Time O(2^n), space O(n) [Certain].

**Common wrong turn here:** allowing a second buy while holding.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** an O(n^2) DP over "last buy day".

## 5. Redundancy
> The search treats every buy-sell pairing separately, though any profitable stretch can be split into daily rises, and taking every positive day-to-day difference achieves the maximum.

**Common wrong turn here:** "choices branch" without the decomposition of a trade into daily changes.

## 6. Tool and invariant
> The answer is the sum of `max(0, prices[i] − prices[i − 1])`: every trade's profit equals the sum of its daily changes, so no plan beats collecting every positive change, and buying before each rise and selling after it collects them all.

**Common wrong turn here:** adding negative differences too.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `total = 0`.
2. For each consecutive pair, add the rise if positive.
3. Return `total`.

| Input | Expected | What it catches |
|---|---|---|
| `prices = [7, 1, 5, 3, 6, 4]` | `7` | two trades |
| `prices = [1, 2, 3, 4, 5]` | `4` | one long rise |
| `prices = [7, 6, 4, 3, 1]` | `0` | only falls |
| `prices = [5]` | `0` | one day |
| `prices = [2, 1, 2, 0, 1]` | `2` | rises after new lows |

**Common wrong turn here:** no single-day test.

## If you got stuck
- **At step 3:** a comprehension gap. Find the two trades in the first test.
- **At step 5:** the real algorithmic difficulty. Write a trade's profit as a sum of daily changes.
- **At step 7:** an implementation problem. Only positive differences.
