# 1162. As Far from Land as Possible: model 7-step loop

[LeetCode 1162](https://leetcode.com/problems/as-far-from-land-as-possible/) · Test 4, cold · Best tool: multi-source BFS from all land cells (Day 23).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n × n grid with n up to 100; 0 is water, 1 is land [Likely].
- Comparing every water cell with every land cell is O(n^4) = 10^8: too slow in Python. One multi-source BFS is O(n^2) [Certain].

**Common wrong turn here:** a BFS from every water cell.

## 2. Contract
- **Input:** `grid`.
- **Output:** the largest distance from a water cell to its nearest land cell (Manhattan distance, which equals the 4-direction step count here), or −1 if the grid has no land or no water [Certain].
- **Edge cases the output must handle:**
  - all land (−1);
  - all water (−1);
  - a single land cell in a corner.

**Common wrong turn here:** returning 0 instead of −1 when there is no water.

## 3. Brute force
For each water cell, take the minimum Manhattan distance to any land cell; the answer is the maximum of these. Time O(n^2 · L) for L land cells, space O(L) [Certain].

**Common wrong turn here:** using Euclidean distance.

## 4. Target complexity
O(n^2) [Certain].

**Common wrong turn here:** a binary search on the answer.

## 5. Redundancy
> The brute force compares every water cell with every land cell, though growing outward from all land cells at once reaches each water cell first at its nearest-land distance.

**Common wrong turn here:** "pairs are many" without starting from the land.

## 6. Tool and invariant
> Multi-source BFS seeded with all land cells; each BFS level is one step farther from land, so the number of levels needed to cover all water is the answer.

**Common wrong turn here:** counting the final empty level.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Queue all land cells; if none or all cells are land, return −1.
2. BFS level by level, turning reached water into land.
3. Return the number of levels that reached new water.

| Input | Expected | What it catches |
|---|---|---|
| `grid = [[1, 0, 1], [0, 0, 0], [1, 0, 1]]` | `2` | the ordinary case |
| `grid = [[1, 0, 0], [0, 0, 0], [0, 0, 0]]` | `4` | a far corner |
| `grid = [[1, 1], [1, 1]]` | `-1` | no water |
| `grid = [[0, 0], [0, 0]]` | `-1` | no land |
| `grid = [[0, 1], [1, 1]]` | `1` | one water cell |

**Common wrong turn here:** testing only grids with both land and water.

## If you got stuck
- **At step 3:** a comprehension gap. Fill in each water cell's distance in the second test.
- **At step 5:** the real algorithmic difficulty here is small: BFS from all land at once.
- **At step 7:** an implementation problem. Handle the −1 cases first; count levels that add cells.
