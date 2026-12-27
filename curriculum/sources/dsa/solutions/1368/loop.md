# 1368. Minimum Cost to Make at Least One Valid Path in a Grid: model 7-step loop

[LeetCode 1368](https://leetcode.com/problems/minimum-cost-to-make-at-least-one-valid-path-in-a-grid/) · Day 39 · Tools allowed: Days 1 to 39 (0-1 BFS, Day 39).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ m, n ≤ 100; each cell holds 1 (right), 2 (left), 3 (down) or 4 (up) [Likely].
- 10^4 cells and 4·10^4 moves; 0-1 BFS is O(m·n) [Certain].

**Common wrong turn here:** plain BFS, which treats following a sign and changing it as the same cost.

## 2. Contract
- **Input:** `grid` of signs.
- **Output:** the minimum number of sign changes (cost 1 each) so that following the signs from the top-left cell reaches the bottom-right cell [Certain].
- **Edge cases the output must handle:**
  - a 1 × 1 grid (0);
  - signs already forming a path (0);
  - signs pointing off the grid.

**Common wrong turn here:** forbidding a cell's sign from pointing outside; it simply must be changed if used.

## 3. Brute force
Bellman-Ford style: set cost 0 at the start and repeatedly relax every cell's four moves (cost 0 along the sign, 1 otherwise) until nothing changes. Time O((m·n)^2), space O(m·n) [Certain].

**Common wrong turn here:** trying all sign assignments.

## 4. Target complexity
O(m·n) time and space [Certain].

**Common wrong turn here:** Dijkstra with a heap, correct but slower than needed.

## 5. Redundancy
> Repeated relaxation sweeps rework settled cells, though every move costs 0 or 1, so a deque processed front-first (0-cost moves pushed to the front, 1-cost moves to the back) settles each cell at its final cost, as Dijkstra would.

**Common wrong turn here:** "relaxation repeats" without the 0/1 weight structure.

## 6. Tool and invariant
> 0-1 BFS: the deque holds cells in non-decreasing cost order with at most two distinct costs; pop the front, push neighbours reached for free to the front and the others to the back.

**Common wrong turn here:** marking a cell visited when pushed rather than when popped (or not re-checking costs), which can freeze a non-optimal cost.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `cost` grid of infinity; `cost[0][0] = 0`; deque with the start.
2. Pop; for each direction d, new cost = cost + (0 if d is the sign else 1); if better, update and push front or back.
3. Return the bottom-right cost.

| Input | Expected | What it catches |
|---|---|---|
| `grid = [[1, 1, 1, 1], [2, 2, 2, 2], [1, 1, 1, 1], [2, 2, 2, 2]]` | `3` | the ordinary case |
| `grid = [[1, 1, 3], [3, 2, 2], [1, 1, 4]]` | `0` | a free path exists |
| `grid = [[1, 2], [4, 3]]` | `1` | one change |
| `grid = [[2, 2, 2], [2, 2, 2]]` | `3` | every sign points the wrong way |
| `grid = [[4]]` | `0` | single cell |

**Common wrong turn here:** no 1 × 1 test.

## If you got stuck
- **At step 3:** a comprehension gap. In the first test, which three signs would you change?
- **At step 5:** the real algorithmic difficulty. Model it as a graph with edge weights 0 and 1.
- **At step 7:** an implementation problem. Push 0-cost moves to the front; skip pops whose cost is stale.
