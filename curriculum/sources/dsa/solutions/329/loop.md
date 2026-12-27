# 329. Longest Increasing Path in a Matrix: model 7-step loop

[LeetCode 329](https://leetcode.com/problems/longest-increasing-path-in-a-matrix/) · Day 33 · Tools allowed: Days 1 to 33 (memoised search, Day 33; topological sort, Day 24).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ m, n ≤ 200; 0 ≤ matrix[i][j] ≤ 2^31 − 1 [Likely].
- Plain DFS from every cell is exponential; memoised search or a topological order is O(m·n) = 4·10^4 [Certain].
- A path can be 4·10^4 cells long (a snake of increasing values), so a recursive search can go that deep [Certain].

**Common wrong turn here:** a visited set per DFS, which is unnecessary (strictly increasing paths cannot revisit a cell) and blocks memoisation.

## 2. Contract
- **Input:** `matrix`.
- **Output:** the length (in cells) of the longest strictly increasing path moving up, down, left or right [Certain].
- **Edge cases the output must handle:**
  - all equal (1);
  - one cell;
  - a spiral path covering the whole grid.

**Common wrong turn here:** allowing equal neighbours.

## 3. Brute force
DFS from every cell to every larger neighbour, without memory. Time exponential in the worst case, space O(m·n) recursion [Certain].

**Common wrong turn here:** believing the search is O(m·n) because each cell is visited "once" per start.

## 4. Target complexity
O(m·n) time and space (O(m·n log(m·n)) if sorting) [Certain].

**Common wrong turn here:** running a fresh BFS per start cell.

## 5. Redundancy
> The DFS recomputes the longest path starting at the same cell from every path that reaches it, though that length depends only on the cell (the graph of increasing moves has no cycles), so one value per cell suffices.

**Common wrong turn here:** "paths overlap" without noting the acyclicity that makes caching valid.

## 6. Tool and invariant
> Process cells in increasing value order: `best[c] = 1 + max(best[d])` over neighbours d with a smaller value, which are already final; the answer is the maximum best.

**Common wrong turn here:** processing equal values as if one could follow the other.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort the cells by value.
2. For each cell in that order, take 1 + the largest best among strictly smaller neighbours.
3. Return the maximum.

| Input | Expected | What it catches |
|---|---|---|
| `matrix = [[9, 9, 4], [6, 6, 8], [2, 1, 1]]` | `4` | the ordinary case |
| `matrix = [[3, 4, 5], [3, 2, 6], [2, 2, 1]]` | `4` | path turns corners |
| `matrix = [[1]]` | `1` | one cell |
| `matrix = [[1, 1], [1, 1]]` | `1` | all equal |
| `matrix = [[1, 2], [4, 3]]` | `4` | a full cycle of increases around the grid |

**Common wrong turn here:** no all-equal test.

## If you got stuck
- **At step 3:** a comprehension gap. Trace 1 → 2 → 6 → 9 in the first test.
- **At step 5:** the real algorithmic difficulty. Why can the answer for a cell be cached?
- **At step 7:** an implementation problem. Strictly smaller neighbours only; mind recursion depth if you use DFS.
