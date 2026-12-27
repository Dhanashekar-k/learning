# 322. Coin Change: model 7-step loop

[LeetCode 322](https://leetcode.com/problems/coin-change/) · Day 29 · Tools allowed: Days 1 to 29 (1-D DP over amounts, Day 29; BFS, Day 23).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 12 coin values, each from 1 to 2^31 − 1; amount from 0 to 10^4 [Likely].
- DP over amounts is O(amount · k) = 1.2·10^5 [Certain].

**Common wrong turn here:** greedy by largest coin, which fails on coins [1, 3, 4] and amount 6.

## 2. Contract
- **Input:** `coins` (unlimited supply of each) and `amount`.
- **Output:** the fewest coins summing exactly to amount, or −1 if impossible [Certain].
- **Edge cases the output must handle:**
  - amount 0 (zero coins);
  - an unreachable amount;
  - coins larger than the amount.

**Common wrong turn here:** returning a sentinel like infinity instead of −1.

## 3. Brute force
Choose how many of each coin to use, recursively over coin types, and keep the smallest count that hits the amount exactly. Time O(∏(amount / c_i + 1)), space O(k) [Certain].

**Common wrong turn here:** recursion on "amount minus any coin" without memoisation, which is exponential in the amount.

## 4. Target complexity
O(amount · k) time, O(amount) space [Certain].

**Common wrong turn here:** a 2-D table over (coin index, amount) when 1-D suffices.

## 5. Redundancy
> The search reaches the same remaining amount through many different coin choices, though the fewest coins for a given amount does not depend on how it was reached, so one value per amount suffices.

**Common wrong turn here:** "branching is wide" without naming the remaining amount as the state.

## 6. Tool and invariant
> `dp[a]` = fewest coins summing to a, with `dp[0] = 0` and `dp[a] = 1 + min(dp[a − c])` over coins c ≤ a; amounts are filled in increasing order so every dp[a − c] is final when read.

**Common wrong turn here:** initialising unreachable amounts to 0 instead of infinity.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `dp = [0] + [inf] · amount`.
2. For a = 1..amount, for each coin c ≤ a: `dp[a] = min(dp[a], dp[a − c] + 1)`.
3. Return `dp[amount]` or −1 if infinite.

| Input | Expected | What it catches |
|---|---|---|
| `coins = [1, 2, 5], amount = 11` | `3` | the ordinary case |
| `coins = [2], amount = 3` | `-1` | unreachable |
| `coins = [1], amount = 0` | `0` | zero amount |
| `coins = [1, 3, 4], amount = 6` | `2` | greedy fails |
| `coins = [186, 419, 83, 408], amount = 6249` | `20` | large amount, plain recursion times out |

**Common wrong turn here:** no test where greedy is wrong.

## If you got stuck
- **At step 3:** a comprehension gap. Find the best answer for [1, 3, 4] and 6 by hand.
- **At step 5:** the real algorithmic difficulty. The state is the remaining amount; the last coin used is the choice.
- **At step 7:** an implementation problem. Infinity for unreachable amounts; convert to −1 at the end.
