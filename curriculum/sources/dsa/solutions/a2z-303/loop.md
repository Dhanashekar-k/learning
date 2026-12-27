# Best time to buy and sell stock III: model 7-step loop

[Best Time to Buy and Sell Stock III (LeetCode 123, Striver A2Z item)](https://leetcode.com/problems/best-time-to-buy-and-sell-stock-iii/) · Day 33, optional · Tools allowed: Days 1 to 33 (state-machine DP and memoised search, Day 33)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^5, prices up to 10^5 [Likely].
- Four running states, O(n) [Certain].

**Common wrong turn here:** taking the two largest single-transaction gains (they may overlap).

## 2. Contract
- **Input:** `prices`.
- **Output:** the maximum profit with at most two transactions, not overlapping [Certain].
- **Edge cases the output must handle:**
  - falling prices (0);
  - one rising run (one transaction is enough);
  - one day.

**Common wrong turn here:** allowing buy and sell on the same day to count as two transactions (harmless, profit 0).

## 3. Brute force
For every split day k, add the best single transaction on each side, each found by checking all pairs. Time O(n³), space O(1) [Certain].

**Common wrong turn here:** splitting so the two sides share no day (a shared day is fine: sell and buy again).

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** O(n) with prefix and suffix best arrays (also fine).

## 5. Redundancy
> Each split recomputes single-transaction bests from scratch, though four running values (best after first buy, first sell, second buy, second sell) carry everything a later day needs.

**Common wrong turn here:** not naming the four states.

## 6. Tool and invariant
> After day i: b1 = max(−p) so far, s1 = max(b1 + p), b2 = max(s1 − p), s2 = max(b2 + p); updating in this order within a day is safe because same-day buy and sell gain nothing.

**Common wrong turn here:** initialising b1 and b2 with 0 instead of −∞ or −prices[0].

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. b1 = b2 = −∞, s1 = s2 = 0.
2. For each price: update b1, s1, b2, s2.
3. Return s2.

| Input | Expected | What it catches |
|---|---|---|
| `prices = [3, 3, 5, 0, 0, 3, 1, 4]` | `6` | the ordinary case |
| `prices = [1, 2, 3, 4, 5]` | `4` | one run |
| `prices = [7, 6, 4, 3, 1]` | `0` | falling |
| `prices = [1]` | `0` | one day |

**Common wrong turn here:** no falling-prices test.

## If you got stuck
- **At step 3:** a comprehension gap. Find the two transactions of the first test.
- **At step 5:** the real algorithmic difficulty. What do you need to remember about the past at each day?
- **At step 7:** an implementation problem. Initialise buys to −∞.
