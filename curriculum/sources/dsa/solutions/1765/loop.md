# 1765. Map of Highest Peak: model 7-step loop

[LeetCode 1765](https://leetcode.com/problems/map-of-highest-peak/) · Day 49 (coverage) · Tools allowed: Days 1 to 49 (multi-source BFS on grids, Day 23).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ m, n ≤ 1000; at least one water cell [Likely].
- Up to 10^6 cells: one BFS is O(mn); a search per cell is O((mn)^2) [Certain].

**Common wrong turn here:** a BFS from each water cell separately.

## 2. Contract
- **Input:** `isWater` (1 = water).
- **Output:** heights with water at 0, adjacent cells differing by at most 1, and the maximum height as large as possible [Certain].
- **Edge cases the output must handle:**
  - a single water cell;
  - all water (all zeros);
  - water in several far-apart spots.

**Common wrong turn here:** returning any valid assignment instead of the one that maximises the peak.

## 3. Brute force
For every land cell, its height is the Manhattan distance to the nearest water cell (no obstacles), found by scanning all water cells. Time O((mn) · W), space O(mn) [Certain].

**Common wrong turn here:** Euclidean distance.

## 4. Target complexity
O(mn) [Certain].

**Common wrong turn here:** Dijkstra; all steps cost 1.

## 5. Redundancy
> Scanning every water cell for every land cell repeats distance work, though a single BFS seeded with all water cells at height 0 assigns each cell its distance to the nearest water in one pass.

**Common wrong turn here:** "distances repeat" without seeding all sources at once.

## 6. Tool and invariant
> Multi-source BFS from all water cells: each cell's height is fixed when first reached, equal to its BFS layer, which is its distance to the nearest water; any cell can be at most that high, and BFS layers achieve it.

**Common wrong turn here:** marking a cell when popped, which lets it be enqueued twice with different heights.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. heights = −1 everywhere; enqueue water cells at 0.
2. BFS, setting unvisited neighbours to height + 1 when pushed.
3. Return heights.

| Input | Expected | What it catches |
|---|---|---|
| `isWater = [[0, 1], [0, 0]]` | `[[1, 0], [2, 1]]` | the ordinary case |
| `isWater = [[0, 0, 1], [1, 0, 0], [0, 0, 0]]` | `[[1, 1, 0], [0, 1, 1], [1, 2, 2]]` | several sources |
| `isWater = [[1]]` | `[[0]]` | one water cell |
| `isWater = [[1, 1], [1, 1]]` | `[[0, 0], [0, 0]]` | all water |
| `isWater = [[1, 0, 0, 0, 0]]` | `[[0, 1, 2, 3, 4]]` | a long strip |

**Common wrong turn here:** no multi-source test.

## If you got stuck
- **At step 3:** a comprehension gap. Why can no cell be higher than its distance to water?
- **At step 5:** the real algorithmic difficulty here is small: seed every water cell.
- **At step 7:** an implementation problem. Mark on push.
