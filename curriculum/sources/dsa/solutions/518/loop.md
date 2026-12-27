# 518. Coin Change II: model 7-step loop

[LeetCode 518](https://leetcode.com/problems/coin-change-ii/) · Day 31 · Tools allowed: Days 1 to 31 (unbounded knapsack counting, Day 31).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ number of coins ≤ 300, distinct values from 1 to 5000; 0 ≤ amount ≤ 5000; the answer fits a signed 32-bit integer [Likely].
- O(coins · amount) = 1.5·10^6 [Certain].

**Common wrong turn here:** looping amounts outside and coins inside, which counts orderings (1+2 and 2+1 separately).

## 2. Contract
- **Input:** `amount` and `coins` (unlimited supply).
- **Output:** the number of combinations (multisets) of coins summing to amount [Certain].
- **Edge cases the output must handle:**
  - amount 0 (one way: no coins);
  - no way to make the amount;
  - a single coin equal to the amount.

**Common wrong turn here:** returning 0 for amount 0.

## 3. Brute force
Recursively choose how many of each coin type to use, in a fixed coin order. Time exponential in the number of coin types, space O(k) [Certain].

**Common wrong turn here:** recursing on "any coin" at each step, which counts each multiset once per ordering.

## 4. Target complexity
O(coins · amount) time, O(amount) space [Certain].

**Common wrong turn here:** a 2-D table (coin index × amount) when one row suffices.

## 5. Redundancy
> The recursion re-counts the ways to make the same remaining amount with the same remaining coin types many times, though that count depends only on (coin index, amount), and processing coins one type at a time lets a single row hold it.

**Common wrong turn here:** "branching repeats" without fixing an order on the coin types.

## 6. Tool and invariant
> With coins in the outer loop, after processing coin types c_1..c_k, `ways[a]` is the number of multisets of those types summing to a; iterating a upward lets coin c_k be reused.

**Common wrong turn here:** iterating a downward, which allows each coin at most once (that is 0/1 knapsack).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `ways = [1] + [0] · amount`.
2. For each coin c, for a from c up to amount: `ways[a] += ways[a − c]`.
3. Return `ways[amount]`.

| Input | Expected | What it catches |
|---|---|---|
| `amount = 5, coins = [1, 2, 5]` | `4` | the ordinary case |
| `amount = 3, coins = [2]` | `0` | impossible |
| `amount = 10, coins = [10]` | `1` | one coin equals the amount |
| `amount = 0, coins = [7]` | `1` | zero amount |
| `amount = 4, coins = [1, 2, 3]` | `4` | swapping the loops gives 7 |

**Common wrong turn here:** no test where the loop order changes the answer.

## If you got stuck
- **At step 3:** a comprehension gap. List the four combinations for amount 5.
- **At step 5:** the real algorithmic difficulty. Fix the order of coin types so each multiset is built one way.
- **At step 7:** an implementation problem. Coins outside, amounts inside, upward.
