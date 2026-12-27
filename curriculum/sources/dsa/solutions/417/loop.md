# 417. Pacific Atlantic Water Flow: model 7-step loop

[LeetCode 417](https://leetcode.com/problems/pacific-atlantic-water-flow/) · Day 22, core · Tools allowed: Days 1 to 22 (multi-source grid DFS, Day 22).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Grid up to 200 × 200; heights from 0 to 10^5 [Likely].
- Searching downhill from every cell is O((m·n)^2) = 1.6·10^9: too slow. Two multi-source traversals are O(m·n) [Certain].

**Common wrong turn here:** a downhill search from each cell with memoised answers, which fails on plateaus (cycles of equal heights).

## 2. Contract
- **Input:** `heights`; the Pacific touches the top and left edges, the Atlantic the bottom and right edges.
- **Output:** all cells `[r, c]` from which water can reach both oceans, flowing to neighbours of equal or lower height; any order [Certain].
- **Edge cases the output must handle:**
  - one cell (touches both oceans);
  - plateaus of equal height;
  - corner cells (top-right and bottom-left touch both oceans).

**Common wrong turn here:** requiring strictly lower neighbours.

## 3. Brute force
From every cell, explore all cells reachable by non-increasing steps and record which oceans' edges it reaches. Time O((m·n)^2), space O(m·n) [Certain].

**Common wrong turn here:** stopping at the first ocean found.

## 4. Target complexity
O(m·n) [Certain].

**Common wrong turn here:** two downhill searches per cell (one per ocean).

## 5. Redundancy
> Searching downhill from every cell repeats the same paths, though reversing the flow (uphill or level) from each ocean's edge marks, in one traversal per ocean, every cell that can drain to it.

**Common wrong turn here:** "searches repeat" without reversing the direction.

## 6. Tool and invariant
> Run a multi-source DFS from all Pacific edge cells moving to neighbours with height `≥` the current one, and another from all Atlantic edge cells; a cell can drain to an ocean exactly when the reverse search from that ocean reaches it, so the answer is the intersection.

**Common wrong turn here:** using `>` instead of `≥` in the reverse search, which breaks on plateaus.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `reach(starts)`: stack of start cells, visited set; push neighbours with `height ≥ current`.
2. `pac = reach(top row + left column)`, `atl = reach(bottom row + right column)`.
3. Return the cells in both.

| Input | Expected | What it catches |
|---|---|---|
| `heights = [[1, 2, 2, 3, 5], [3, 2, 3, 4, 4], [2, 4, 5, 3, 1], [6, 7, 1, 4, 5], [5, 1, 1, 2, 4]]` | `[[0, 4], [1, 3], [1, 4], [2, 2], [3, 0], [3, 1], [4, 0]]` | the ordinary case |
| `heights = [[1]]` | `[[0, 0]]` | one cell |
| `heights = [[1, 2], [4, 3]]` | `[[0, 1], [1, 0], [1, 1]]` | a low corner |
| `heights = [[2, 2], [2, 2]]` | `[[0, 0], [0, 1], [1, 0], [1, 1]]` | a plateau |
| `heights = [[1, 1], [1, 0]]` | `[[0, 0], [0, 1], [1, 0]]` | a sink that reaches one ocean only |

**Common wrong turn here:** comparing order; the checker sorts.

## If you got stuck
- **At step 3:** a comprehension gap. For the third test, trace where water from each cell can go.
- **At step 5:** the real algorithmic difficulty. Reverse the flow and start from the oceans.
- **At step 7:** an implementation problem. Move to neighbours with height `≥`, and intersect the two visited sets.
