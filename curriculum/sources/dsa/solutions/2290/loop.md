# 2290. Minimum Obstacle Removal to Reach Corner: model 7-step loop

[LeetCode 2290](https://leetcode.com/problems/minimum-obstacle-removal-to-reach-corner/) · Day 47, optional · Tools allowed: Days 1 to 47 (0-1 BFS, Day 39)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- m · n ≤ 10^5; the two corners are empty [Likely].
- Edge weights are 0 or 1, so 0-1 BFS is O(m · n) [Certain].

**Common wrong turn here:** plain BFS counting steps (steps are not the cost).

## 2. Contract
- **Input:** `grid` of 0 (empty) and 1 (obstacle).
- **Output:** the fewest obstacles to remove to walk from the top-left to the bottom-right [Certain].
- **Edge cases the output must handle:**
  - a free path exists (0);
  - a 1 × 1 grid;
  - a wall that must be broken.

**Common wrong turn here:** charging for leaving a cell instead of entering it.

## 3. Brute force
Relax every cell's neighbours repeatedly until nothing changes (Bellman-Ford on the grid). Time O((m · n)²) worst case, space O(m · n) [Certain].

**Common wrong turn here:** stopping after one sweep.

## 4. Target complexity
O(m · n) [Certain].

**Common wrong turn here:** O(m · n log(m · n)) with Dijkstra.

## 5. Redundancy
> Repeated sweeps re-relax cells whose cost is already final, though with 0/1 weights a deque that pushes 0-cost moves to the front processes cells in nondecreasing cost, like Dijkstra without a heap.

**Common wrong turn here:** not naming 0-1 BFS.

## 6. Tool and invariant
> The deque holds cells whose tentative costs differ by at most 1, smaller ones at the front; a popped cell's cost is final.

**Common wrong turn here:** pushing obstacle cells to the front.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. dist = ∞, dist[0][0] = 0; deque [(0, 0)].
2. Pop front; for each neighbour with cost d + grid value lower, update and push front (0) or back (1).
3. Return dist of the corner.

| Input | Expected | What it catches |
|---|---|---|
| `grid = [[0, 1, 1], [1, 1, 0], [1, 1, 0]]` | `2` | the ordinary case |
| `grid = [[0, 1, 0, 0, 0], [0, 1, 0, 1, 0], [0, 0, 0, 1, 0]]` | `0` | a free path |
| `grid = [[0]]` | `0` | one cell |
| `grid = [[0, 1], [1, 0]]` | `1` | must break one |

**Common wrong turn here:** no free-path test.

## If you got stuck
- **At step 3:** a comprehension gap. Find the cheapest path in the first test.
- **At step 5:** the real algorithmic difficulty. What kind of shortest path has only 0 and 1 weights?
- **At step 7:** an implementation problem. Push 0-cost moves to the front.
