# 931. Minimum Falling Path Sum: model 7-step loop

[LeetCode 931](https://leetcode.com/problems/minimum-falling-path-sum/) · Test 5, cold · Best tool: row-by-row grid DP (Day 31).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n × n with 1 ≤ n ≤ 100; −100 ≤ matrix[i][j] ≤ 100 [Likely].
- Paths number up to n · 3^(n−1); the DP is O(n^2) = 10^4 [Certain].

**Common wrong turn here:** greedily taking the smallest of the three cells below.

## 2. Contract
- **Input:** `matrix`.
- **Output:** the minimum sum of a path that starts anywhere in the first row and moves down to the same column or a diagonal neighbour in each row [Certain].
- **Edge cases the output must handle:**
  - n = 1;
  - negative values;
  - edge columns with only two choices.

**Common wrong turn here:** reading out of bounds at the edge columns.

## 3. Brute force
From every starting column, try all three moves in each row recursively. Time O(n · 3^n), space O(n) [Certain].

**Common wrong turn here:** forgetting that the path may start in any column.

## 4. Target complexity
O(n^2) time, O(n) space [Certain].

**Common wrong turn here:** a separate DP per starting column.

## 5. Redundancy
> The recursion re-solves the best path from the same cell many times, though the cheapest path ending at a cell depends only on the three cells above it, so one row of values suffices.

**Common wrong turn here:** "paths overlap" without naming the cell as the state.

## 6. Tool and invariant
> After row i, `row[j]` is the cheapest falling path ending at (i, j): `row[j] = matrix[i][j] + min(prev[j − 1], prev[j], prev[j + 1])` over in-range neighbours.

**Common wrong turn here:** updating the row in place, which mixes old and new values.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `prev = matrix[0][:]`.
2. For each later row, build a new row from prev.
3. Return `min(prev)`.

| Input | Expected | What it catches |
|---|---|---|
| `matrix = [[2, 1, 3], [6, 5, 4], [7, 8, 9]]` | `13` | the ordinary case |
| `matrix = [[-19, 57], [-40, -5]]` | `-59` | negatives |
| `matrix = [[5]]` | `5` | single cell |
| `matrix = [[1, 2], [3, 4]]` | `4` | two columns |
| `matrix = [[100, -42, -46, -41], [31, 97, 10, -10], [-58, -51, 82, 89], [51, 81, 69, -51]]` | `-36` | greedy fails |

**Common wrong turn here:** no test where the greedy choice loses.

## If you got stuck
- **At step 3:** a comprehension gap. Trace the 13-sum path in the first test.
- **At step 5:** the real algorithmic difficulty here is small: a cell is reached from at most three cells above.
- **At step 7:** an implementation problem. Build a new row; guard the edge columns.
