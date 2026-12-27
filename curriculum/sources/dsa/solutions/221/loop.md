# 221. Maximal Square: model 7-step loop

[LeetCode 221](https://leetcode.com/problems/maximal-square/) · Day 33 · Tools allowed: Days 1 to 33 (grid DP, Day 31).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ m, n ≤ 300; cells are the characters "0" and "1" [Likely].
- Checking every square at every corner is O((m·n) · k^2) for side k: too slow. The DP is O(m·n) = 9·10^4 [Certain].

**Common wrong turn here:** comparing cells to the integer 1 instead of the string "1".

## 2. Contract
- **Input:** `matrix` of "0"/"1" strings.
- **Output:** the area of the largest square containing only "1" [Certain].
- **Edge cases the output must handle:**
  - no "1" at all (0);
  - a single "1";
  - a large rectangle of ones that is not square.

**Common wrong turn here:** returning the side length instead of the area.

## 3. Brute force
For each top-left cell, grow the side while the new row and column are all "1". Time O(m·n·min(m, n)^2), space O(1) [Certain].

**Common wrong turn here:** re-checking the whole square at each size, O(k^2) per growth step.

## 4. Target complexity
O(m·n) time, O(n) space [Certain].

**Common wrong turn here:** histogram-based largest rectangle per row, which works but is heavier.

## 5. Redundancy
> Growing squares from each corner re-checks the same cells for overlapping squares, though the largest square ending at (i, j) is one more than the smallest of the three squares ending above, to the left and diagonally.

**Common wrong turn here:** "squares overlap" without the three-neighbour recurrence.

## 6. Tool and invariant
> `dp[i][j]` = side of the largest all-"1" square whose bottom-right corner is (i, j): 0 for a "0", else `1 + min(dp[i−1][j], dp[i][j−1], dp[i−1][j−1])`.

**Common wrong turn here:** taking the max of the three neighbours.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. One row `dp` of length n + 1 and a saved diagonal value.
2. Fill row by row with the recurrence; track the largest side.
3. Return side squared.

| Input | Expected | What it catches |
|---|---|---|
| `matrix = [["1", "0", "1", "0", "0"], ["1", "0", "1", "1", "1"], ["1", "1", "1", "1", "1"], ["1", "0", "0", "1", "0"]]` | `4` | the ordinary case |
| `matrix = [["0", "1"], ["1", "0"]]` | `1` | diagonal ones |
| `matrix = [["0"]]` | `0` | no ones |
| `matrix = [["1", "1"], ["1", "1"]]` | `4` | whole matrix |
| `matrix = [["1", "1", "1"], ["1", "1", "0"], ["1", "1", "1"]]` | `4` | a hole limits the square |

**Common wrong turn here:** no test where a hole caps the square.

## If you got stuck
- **At step 3:** a comprehension gap. Find the 2 × 2 square in the first test.
- **At step 5:** the real algorithmic difficulty. Why does the smallest of the three neighbours limit the square?
- **At step 7:** an implementation problem. Save the diagonal before overwriting in the rolling row.
