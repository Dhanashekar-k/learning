# 1091. Shortest Path in Binary Matrix: model 7-step loop

[LeetCode 1091](https://leetcode.com/problems/shortest-path-in-binary-matrix/) · Day 23, core · Tools allowed: Days 1 to 23 (BFS on grids, Day 23).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n × n grid with n up to 100, cells 0 (open) or 1 (blocked); moves in 8 directions [Likely].
- 10^4 cells, 8 neighbours each: BFS is O(n^2). Enumerating paths is exponential [Certain].

**Common wrong turn here:** DFS, which finds a path but not the shortest one.

## 2. Contract
- **Input:** `grid`.
- **Output:** the number of cells on the shortest 8-directional clear path from the top-left to the bottom-right cell, or −1 if none (including when either end is blocked) [Certain].
- **Edge cases the output must handle:**
  - a 1 × 1 open grid (answer 1);
  - a blocked start or end;
  - diagonal moves.

**Common wrong turn here:** counting edges instead of cells (off by one).

## 3. Brute force
Bellman-Ford style: give the start distance 1 and repeatedly sweep the grid, improving each open cell from its 8 neighbours, until nothing changes. Time O(n^4) worst case, space O(n^2) [Certain].

**Common wrong turn here:** forgetting that the start itself may be blocked.

## 4. Target complexity
O(n^2) [Certain].

**Common wrong turn here:** Dijkstra with a heap; every move costs 1.

## 5. Redundancy
> The sweeps revisit every cell many times, though with unit-cost moves the first time BFS reaches a cell is already along a shortest path, so each cell needs one visit.

**Common wrong turn here:** "sweeps repeat" without the unit-weight BFS property.

## 6. Tool and invariant
> BFS from the start with distance 1; cells are marked when queued, and the queue holds cells in non-decreasing distance, so the first time the target is dequeued its distance is the answer.

**Common wrong turn here:** marking cells when dequeued, which lets them be queued many times.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If `grid[0][0]` or `grid[n−1][n−1]` is 1, return −1.
2. BFS with `(r, c, d)`; return d at the target.
3. Push each open, unvisited 8-neighbour with `d + 1`, marking it; return −1 if the queue empties.

| Input | Expected | What it catches |
|---|---|---|
| `grid = [[0, 1], [1, 0]]` | `2` | a diagonal move |
| `grid = [[0, 0, 0], [1, 1, 0], [1, 1, 0]]` | `4` | the ordinary case |
| `grid = [[1, 0, 0], [1, 1, 0], [1, 1, 0]]` | `-1` | blocked start |
| `grid = [[0]]` | `1` | one cell |
| `grid = [[1]]` | `-1` | one blocked cell |
| `grid = [[0, 0], [0, 1]]` | `-1` | blocked end |

**Common wrong turn here:** no blocked-end test.

## If you got stuck
- **At step 3:** a comprehension gap. Trace the second test by hand, counting cells.
- **At step 5:** the real algorithmic difficulty here is small: unit moves mean plain BFS.
- **At step 7:** an implementation problem. Check both ends first; mark on enqueue; 8 directions.
