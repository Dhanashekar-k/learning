# 733. Flood Fill: model 7-step loop

[LeetCode 733](https://leetcode.com/problems/flood-fill/) · Day 22, core · Tools allowed: Days 1 to 22 (grid DFS and BFS, Day 22).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Grid up to 50 × 50; colours from 0 to 2^16 − 1 [Likely].
- One traversal of the region is O(m·n); recursion over 2500 cells exceeds Python's default limit on a snake-shaped region [Certain].

**Common wrong turn here:** forgetting the case where the new colour equals the old one, which makes a naive fill loop forever.

## 2. Contract
- **Input:** `image`, a start cell `(sr, sc)` and `color`.
- **Output:** the image after recolouring the start cell and every cell connected to it (up, down, left, right) with the start cell's original colour [Certain].
- **Edge cases the output must handle:**
  - the new colour equals the original colour (no change);
  - a one-cell image;
  - diagonal neighbours (not connected).

**Common wrong turn here:** filling diagonally.

## 3. Brute force
Mark the start cell; repeatedly sweep the whole grid, marking any cell of the original colour next to a marked cell, until a sweep marks nothing; recolour the marked cells. Time O((m·n)^2) worst case, space O(m·n) [Certain].

**Common wrong turn here:** recolouring during the sweep and then comparing against the new colour.

## 4. Target complexity
O(m·n) [Certain].

**Common wrong turn here:** restarting the search from every cell.

## 5. Redundancy
> The sweeps re-examine every cell many times, though a cell needs to be examined only when one of its neighbours has just been filled, which a stack or queue of newly filled cells provides.

**Common wrong turn here:** "sweeps repeat" without the frontier idea.

## 6. Tool and invariant
> DFS with a stack from the start cell: a cell is pushed only if it still has the original colour, and it is recoloured when pushed, so recoloured cells double as the visited set.

**Common wrong turn here:** recolouring when popped instead of when pushed, which pushes the same cell several times (still correct, but wasteful).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `old = image[sr][sc]`; if `old == color`, return the image.
2. Recolour the start, push it; pop cells and push each in-bounds neighbour with colour `old`, recolouring it.
3. Return the image.

| Input | Expected | What it catches |
|---|---|---|
| `image = [[1, 1, 1], [1, 1, 0], [1, 0, 1]], sr = 1, sc = 1, color = 2` | `[[2, 2, 2], [2, 2, 0], [2, 0, 1]]` | the ordinary case |
| `image = [[0, 0, 0], [0, 0, 0]], sr = 0, sc = 0, color = 0` | `[[0, 0, 0], [0, 0, 0]]` | same colour |
| `image = [[1]], sr = 0, sc = 0, color = 5` | `[[5]]` | one cell |
| `image = [[0, 1], [1, 0]], sr = 0, sc = 0, color = 3` | `[[3, 1], [1, 0]]` | diagonals do not connect |
| `image = [[2, 2], [2, 2]], sr = 1, sc = 1, color = 7` | `[[7, 7], [7, 7]]` | the whole image |

**Common wrong turn here:** no same-colour test.

## If you got stuck
- **At step 3:** a comprehension gap. Shade the region of the first test by hand.
- **At step 5:** the real algorithmic difficulty here is small: expand from a frontier.
- **At step 7:** an implementation problem. Return early when the colour is unchanged; recolour on push.
