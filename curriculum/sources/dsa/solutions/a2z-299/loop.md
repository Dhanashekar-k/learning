# Triangle: model 7-step loop

[Triangle (LeetCode 120, Striver A2Z item)](https://leetcode.com/problems/triangle/) · Day 31, optional · Tools allowed: Days 1 to 31 (grid DP and knapsack, Day 31)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ rows ≤ 200, values in ±10^4 [Likely].
- O(n²) cells, O(n) extra space [Certain].

**Common wrong turn here:** greedily stepping to the smaller child.

## 2. Contract
- **Input:** `triangle`.
- **Output:** the minimum top-to-bottom path sum [Certain].
- **Edge cases the output must handle:**
  - one row;
  - negative values;
  - greedy trap.

**Common wrong turn here:** allowing moves to non-adjacent entries.

## 3. Brute force
Try all 2^(n−1) paths. Time O(2^n · n), space O(n) [Certain].

**Common wrong turn here:** letting index j step left.

## 4. Target complexity
O(n²) [Certain].

**Common wrong turn here:** nothing faster: every value is read.

## 5. Redundancy
> Paths share suffixes, so the best sum from a cell to the bottom is recomputed for every path through it, though it depends only on the two cells below.

**Common wrong turn here:** not naming 'best from a cell to the bottom'.

## 6. Tool and invariant
> Bottom-up, best[j] = minimum path sum from (row, j) to the bottom; best[j] = triangle[row][j] + min(best[j], best[j + 1]).

**Common wrong turn here:** top-down without handling the edges of each row.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. best = last row.
2. For rows upward: best[j] = value + min(best[j], best[j + 1]).
3. Return best[0].

| Input | Expected | What it catches |
|---|---|---|
| `triangle = [[2], [3, 4], [6, 5, 7], [4, 1, 8, 3]]` | `11` | the ordinary case |
| `triangle = [[-10]]` | `-10` | one row |
| `triangle = [[1], [2, 3]]` | `3` | two rows |
| `triangle = [[-1], [2, 3], [1, -1, -3]]` | `-1` | greedy trap with negatives |

**Common wrong turn here:** no negative-values test.

## If you got stuck
- **At step 3:** a comprehension gap. List the paths of the last test.
- **At step 5:** the real algorithmic difficulty. What is shared between paths?
- **At step 7:** an implementation problem. Go bottom-up.
