# 1293. Shortest Path in a Grid with Obstacles Elimination: model 7-step loop

[LeetCode 1293](https://leetcode.com/problems/shortest-path-in-a-grid-with-obstacles-elimination/) · Test 7, cold · Best tool: BFS over (cell, removals left) states (Day 23).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ m, n ≤ 40; 1 ≤ k ≤ m · n; grid[0][0] = grid[m−1][n−1] = 0 [Likely].
- States (r, c, removals left) number up to 40 · 40 · 1600 = 2.56·10^6; with the shortcut "k ≥ m + n − 3 means the Manhattan path works", k is effectively below 80, so about 1.3·10^5 states [Certain].

**Common wrong turn here:** a plain BFS over cells, which forgets how many removals remain.

## 2. Contract
- **Input:** `grid` (1 = obstacle), k.
- **Output:** the fewest steps from the top-left to the bottom-right moving in four directions, removing at most k obstacles on the way; −1 if impossible [Certain].
- **Edge cases the output must handle:**
  - a 1 × 1 grid (0);
  - k large enough to go straight (m + n − 2);
  - a wall that needs exactly k removals.

**Common wrong turn here:** counting removals of free cells.

## 3. Brute force
DFS over all simple paths, counting obstacles, keeping the shortest with at most k obstacles. Time exponential, space O(mn) [Certain].

**Common wrong turn here:** allowing revisits without bounding the search.

## 4. Target complexity
O(m · n · min(k, m + n)) [Certain].

**Common wrong turn here:** Dijkstra on removals used (it optimises the wrong quantity).

## 5. Redundancy
> Exploring every path revisits the same cells with the same remaining budget, though the future depends only on (cell, removals left), so BFS over those states visits each once at its shortest distance.

**Common wrong turn here:** "paths repeat" without putting the budget in the state.

## 6. Tool and invariant
> BFS layer d contains exactly the states reachable in d steps; moving into an obstacle spends one removal; a state (r, c, left) is pushed only once; the first time the target is popped is the answer.

**Common wrong turn here:** marking visited by cell only, which discards a later arrival with more removals left.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If k ≥ m + n − 3, return m + n − 2.
2. BFS over (r, c, left) with a 3-D visited array.
3. Return the layer when the target is reached, else −1.

| Input | Expected | What it catches |
|---|---|---|
| `grid = [[0, 0, 0], [1, 1, 0], [0, 0, 0], [0, 1, 1], [0, 0, 0]], k = 1` | `6` | the ordinary case |
| `grid = [[0, 1, 1], [1, 1, 1], [1, 0, 0]], k = 1` | `-1` | impossible |
| `grid = [[0]], k = 1` | `0` | one cell |
| `grid = [[0, 1, 1], [1, 1, 1], [1, 1, 0]], k = 3` | `4` | exactly enough removals |
| `grid = [[0, 0, 0, 0], [1, 1, 1, 0], [0, 0, 0, 0], [0, 1, 1, 1], [0, 0, 0, 0]], k = 0` | `13` | no removals, long detour |

**Common wrong turn here:** no k = 0 test.

## If you got stuck
- **At step 3:** a comprehension gap. Trace the 6-step path in the first test.
- **At step 5:** the real algorithmic difficulty. What must the BFS state include?
- **At step 7:** an implementation problem. Visited per (cell, removals left).
