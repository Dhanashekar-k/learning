# 778. Swim in Rising Water: model 7-step loop

[LeetCode 778](https://leetcode.com/problems/swim-in-rising-water/) · Day 28, coverage set · Tools allowed: Days 1 to 28 (Dijkstra with a minimax cost, Day 25).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n × n grid with n up to 50; the values are a permutation of 0..n^2 − 1 [Likely].
- Trying every time t with a BFS is O(n^4) ≈ 6·10^6: passes, but Dijkstra is O(n^2 log n) [Certain].

**Common wrong turn here:** summing elevations along the path; the cost is the maximum elevation.

## 2. Contract
- **Input:** `grid`.
- **Output:** the least time t such that you can swim from the top-left to the bottom-right cell through cells of elevation at most t (4 directions) [Certain].
- **Edge cases the output must handle:**
  - a 1 × 1 grid;
  - the start or end being the highest cell on every path;
  - a detour through lower cells.

**Common wrong turn here:** forgetting that the start cell's own elevation counts.

## 3. Brute force
For t from `max(grid[0][0], grid[n−1][n−1])` upward, BFS through cells with elevation at most t; return the first t that reaches the end. Time O(n^4), space O(n^2) [Certain].

**Common wrong turn here:** starting t at 0 without including the start cell.

## 4. Target complexity
O(n^2 log n) [Certain].

**Common wrong turn here:** DFS over all paths.

## 5. Redundancy
> The brute force reruns a BFS for every time value, though the answer is the smallest possible maximum along a path, which Dijkstra computes in one search because a path's maximum never decreases as it grows.

**Common wrong turn here:** "BFS repeats" without seeing max as a Dijkstra cost.

## 6. Tool and invariant
> Dijkstra on cells with cost `max(cost so far, elevation of the next cell)`, starting from `grid[0][0]`; the first time the end is popped, its cost is the answer.

**Common wrong turn here:** adding elevations instead of taking the max.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Heap `[(grid[0][0], 0, 0)]`, visited set.
2. Pop the cheapest; return its cost at the end cell; skip visited.
3. Push unvisited neighbours with `max(cost, grid[nr][nc])`.

| Input | Expected | What it catches |
|---|---|---|
| `grid = [[0, 2], [1, 3]]` | `3` | the end cell is the highest |
| `grid = [[0, 1, 2, 3, 4], [24, 23, 22, 21, 5], [12, 13, 14, 15, 16], [11, 17, 18, 19, 20], [10, 9, 8, 7, 6]]` | `16` | a winding path |
| `grid = [[0]]` | `0` | one cell |
| `grid = [[3, 2], [0, 1]]` | `3` | the start cell is the highest |
| `grid = [[0, 3], [2, 1]]` | `2` | a cheaper detour |

**Common wrong turn here:** no test where the start cell decides the answer.

## If you got stuck
- **At step 3:** a comprehension gap. In the second test, follow the spiral and note the highest cell on it.
- **At step 5:** the real algorithmic difficulty. Minimise the maximum: Dijkstra with max instead of plus.
- **At step 7:** an implementation problem. Seed with the start cell's own elevation.
