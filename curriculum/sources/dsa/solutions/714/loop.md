# 714. Best Time to Buy and Sell Stock with Transaction Fee: model 7-step loop

[LeetCode 714](https://leetcode.com/problems/best-time-to-buy-and-sell-stock-with-transaction-fee/) · Day 33 · Tools allowed: Days 1 to 33 (state-machine DP, Day 33).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 5·10^4; 1 ≤ prices[i] < 5·10^4; 0 ≤ fee < 5·10^4; the fee is paid once per completed transaction [Likely].
- O(n) with two states [Certain].

**Common wrong turn here:** summing every positive daily change minus a fee each, which pays the fee too often.

## 2. Contract
- **Input:** `prices`, `fee`.
- **Output:** the largest total profit over any number of transactions, holding at most one share, paying fee per transaction [Certain].
- **Edge cases the output must handle:**
  - fee larger than any rise (0);
  - fee 0 (same as 122);
  - one day.

**Common wrong turn here:** charging the fee on both the buy and the sell.

## 3. Brute force
Recursively choose buy, sell (paying the fee) or wait each day. Time O(2^n), space O(n) [Certain].

**Common wrong turn here:** allowing a second buy while holding.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** an O(n^2) search for the best sell day for each buy.

## 5. Redundancy
> The search re-solves the remaining days for every path, though each day ends in only two situations (holding or not), so two running maxima replace the tree.

**Common wrong turn here:** "choices branch" without naming the two states.

## 6. Tool and invariant
> `hold` = best profit holding a share, `free` = best profit not holding; `hold' = max(hold, free − p)`, `free' = max(free, hold + p − fee)`.

**Common wrong turn here:** computing `free'` from the new `hold'` (allowed here, but it hides the same-day buy-and-sell edge case).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `hold, free = −prices[0], 0`.
2. For each later price, update both from the old values.
3. Return `free`.

| Input | Expected | What it catches |
|---|---|---|
| `prices = [1, 3, 2, 8, 4, 9], fee = 2` | `8` | merge small rises into one trade |
| `prices = [1, 3, 7, 5, 10, 3], fee = 3` | `6` | the ordinary case |
| `prices = [5], fee = 1` | `0` | one day |
| `prices = [1, 2], fee = 0` | `1` | no fee |
| `prices = [1, 5], fee = 10` | `0` | fee exceeds the rise |

**Common wrong turn here:** no test where two separate trades are worse than one long trade.

## If you got stuck
- **At step 3:** a comprehension gap. Compare one trade 1 → 9 with two trades in the first test.
- **At step 5:** the real algorithmic difficulty here is small: it is 122's two-state DP with a fee on selling.
- **At step 7:** an implementation problem. Subtract the fee exactly once per trade.
