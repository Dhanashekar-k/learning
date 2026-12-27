# 375. Guess Number Higher or Lower II: model 7-step loop

[LeetCode 375](https://leetcode.com/problems/guess-number-higher-or-lower-ii/) · Day 43, optional · Tools allowed: Days 1 to 43 (interval and bitmask DP, Day 43)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 200 [Likely].
- Interval DP: O(n³) / 6 ≈ 1.3 · 10^6 steps [Certain].

**Common wrong turn here:** binary search (it minimises guesses, not money).

## 2. Contract
- **Input:** n.
- **Output:** the least money that guarantees a win against the worst case [Certain].
- **Edge cases the output must handle:**
  - n = 1 (0);
  - n = 2 (1);
  - n = 3 (2).

**Common wrong turn here:** averaging over cases instead of taking the worst.

## 3. Brute force
Plain minimax recursion over intervals. Time exponential, space O(n) [Certain].

**Common wrong turn here:** adding the guess on a correct guess (a correct guess costs nothing).

## 4. Target complexity
O(n³) [Certain].

**Common wrong turn here:** O(n²) with monotone tricks (rarely asked).

## 5. Redundancy
> The recursion solves the same interval [lo, hi] along many branches, though its cost depends only on the interval.

**Common wrong turn here:** not naming the interval state.

## 6. Tool and invariant
> cost[lo][hi] = min over guesses x of x + max(cost[lo][x − 1], cost[x + 1][hi]); empty or single-number intervals cost 0.

**Common wrong turn here:** using min instead of max for the opponent's choice.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Table over intervals by increasing length.
2. Apply the minimax recurrence.
3. Return cost[1][n].

| Input | Expected | What it catches |
|---|---|---|
| `n = 10` | `16` | the ordinary case |
| `n = 1` | `0` | one number |
| `n = 2` | `1` | two numbers |
| `n = 3` | `2` | guess the middle |

**Common wrong turn here:** no n = 1 test.

## If you got stuck
- **At step 3:** a comprehension gap. Solve n = 3 by hand.
- **At step 5:** the real algorithmic difficulty. Who picks the side after your guess?
- **At step 7:** an implementation problem. Fill intervals by length.
