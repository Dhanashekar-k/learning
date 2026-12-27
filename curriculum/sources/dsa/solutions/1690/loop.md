# 1690. Stone Game VII: model 7-step loop

[LeetCode 1690](https://leetcode.com/problems/stone-game-vii/) · Day 50 (repair) · Tools allowed: Days 1 to 50 (interval DP on score differences, Day 43; prefix sums, Day 6).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 2 ≤ n ≤ 1000; stone values 1 to 1000 [Likely].
- The game tree is 2^n; interval DP is O(n^2) = 10^6 [Certain].

**Common wrong turn here:** memoised recursion in Python with recursion depth near n and 10^6 states, which is slow and deep; bottom-up is safer.

## 2. Contract
- **Input:** `stones`.
- **Output:** Alice's score minus Bob's when both play optimally (Alice to maximise the difference, Bob to minimise it); a move removes the leftmost or rightmost stone and scores the sum of the remaining stones [Certain].
- **Edge cases the output must handle:**
  - two stones;
  - equal values;
  - a large stone at one end.

**Common wrong turn here:** scoring the removed stone instead of the remaining ones.

## 3. Brute force
Minimax recursion over (i, j) without memoisation. Time O(2^n), space O(n) [Certain].

**Common wrong turn here:** separate max and min functions with the wrong sign convention.

## 4. Target complexity
O(n^2) [Certain].

**Common wrong turn here:** greedy taking the end that leaves the larger sum.

## 5. Redundancy
> The game tree reaches the same remaining interval by many move orders, though the best achievable difference for the player to move depends only on the interval (i, j), so an n × n table with prefix sums solves each once.

**Common wrong turn here:** "states repeat" without the relative-difference state.

## 6. Tool and invariant
> `dp[i][j]` = best (mover − other) difference on stones[i..j]; `dp[i][j] = max(sum(i+1..j) − dp[i+1][j], sum(i..j−1) − dp[i][j−1])`, with dp[i][i] = 0, filled by increasing length.

**Common wrong turn here:** tracking absolute scores of both players instead of the difference.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Prefix sums.
2. Fill by increasing interval length (or i from right to left, j left to right) with a 1-D array.
3. Return dp[0][n − 1].

| Input | Expected | What it catches |
|---|---|---|
| `stones = [5, 3, 1, 4, 2]` | `6` | the ordinary case |
| `stones = [7, 90, 5, 1, 100, 10, 10, 2]` | `122` | longer array |
| `stones = [1, 2]` | `2` | two stones |
| `stones = [4, 4]` | `4` | equal values |
| `stones = [1000, 1, 1]` | `1` | big stone at one end (Bob answers by keeping it) |

**Common wrong turn here:** no two-stone test.

## If you got stuck
- **At step 3:** a comprehension gap. Play [5, 3, 1, 4, 2] by hand.
- **At step 5:** the real algorithmic difficulty. Store the mover's advantage, not both scores.
- **At step 7:** an implementation problem. Fill shorter intervals first.
