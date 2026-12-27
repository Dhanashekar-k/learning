# 695. Max Area of Island: model 7-step loop

[LeetCode 695](https://leetcode.com/problems/max-area-of-island/) · Day 22, core · Tools allowed: Days 1 to 22 (grid DFS, Day 22).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Grid up to 50 × 50 of 0 and 1 [Likely].
- One pass over 2500 cells; a snake-shaped island is 2500 cells deep for recursion [Certain].

**Common wrong turn here:** returning the number of islands instead of the largest area.

## 2. Contract
- **Input:** `grid` of 0/1 integers.
- **Output:** the largest number of cells in one island (4-directional), or 0 if there is no land [Certain].
- **Edge cases the output must handle:**
  - no land (0);
  - several islands of different sizes;
  - diagonal contact.

**Common wrong turn here:** counting a cell twice because it was reached from two neighbours.

## 3. Brute force
Label propagation: every land cell takes the minimum label among itself and its land neighbours, repeatedly, until stable; the answer is the size of the largest label class. Time O((m·n)^2) worst case, space O(m·n) [Certain].

**Common wrong turn here:** measuring bounding boxes instead of cell counts.

## 4. Target complexity
O(m·n) [Certain].

**Common wrong turn here:** a fresh search from every cell.

## 5. Redundancy
> Propagation revisits every cell many times, though one traversal per island can both mark the island and count its cells.

**Common wrong turn here:** "sweeps repeat" without counting inside the traversal.

## 6. Tool and invariant
> For each unvisited land cell, an iterative DFS marks and counts its island (each cell counted when first marked), and the answer is the maximum count.

**Common wrong turn here:** counting when popped without having marked when pushed, which can double count.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `best = 0`.
2. For each land cell: mark it, `area = 1`, DFS adding 1 per newly marked neighbour.
3. `best = max(best, area)`; return `best`.

| Input | Expected | What it catches |
|---|---|---|
| `grid = [[0, 0, 1], [1, 1, 1], [0, 0, 0]]` | `4` | the ordinary case |
| `grid = [[0, 0, 0]]` | `0` | no land |
| `grid = [[1]]` | `1` | one cell |
| `grid = [[1, 0], [0, 1]]` | `1` | diagonal contact |
| `grid = [[1, 1, 0, 1], [1, 0, 0, 1], [0, 0, 1, 1]]` | `4` | the larger of two islands |

**Common wrong turn here:** no test with two islands.

## If you got stuck
- **At step 3:** a comprehension gap. Count the cells of each island in the last test.
- **At step 5:** the real algorithmic difficulty here is small: count while you sink.
- **At step 7:** an implementation problem. Mark on push, add one per marked cell.
