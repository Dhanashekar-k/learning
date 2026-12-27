# 1905. Count Sub Islands: model 7-step loop

[LeetCode 1905](https://leetcode.com/problems/count-sub-islands/) · Test 4, cold · Best tool: grid DFS that checks a condition over the whole island (Day 22).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Two grids of the same size, up to 500 × 500, of 0 (water) and 1 (land) [Likely].
- 2.5·10^5 cells: one O(m·n) pass with an explicit stack; recursion would overflow [Certain].

**Common wrong turn here:** a recursive DFS, which can pass Python's recursion limit on one 2.5·10^5-cell island.

## 2. Contract
- **Input:** `grid1` and `grid2`.
- **Output:** the number of islands in grid2 all of whose cells are land in grid1 [Certain].
- **Edge cases the output must handle:**
  - an island of grid2 that is only partly covered by grid1 land (not counted);
  - grid2 with no land;
  - one cell grids.

**Common wrong turn here:** comparing whole islands of grid1 with islands of grid2.

## 3. Brute force
Label the islands of grid2 by label propagation until stable; an island counts if every cell with its label is land in grid1. Time O((m·n)^2) worst case, space O(m·n) [Certain].

**Common wrong turn here:** checking only the island's first cell against grid1.

## 4. Target complexity
O(m·n) [Certain].

**Common wrong turn here:** a separate search per land cell.

## 5. Redundancy
> Label propagation revisits cells many times, though one traversal per grid2 island can visit all its cells once and check each against grid1 along the way.

**Common wrong turn here:** "propagation repeats" without folding the check into the traversal.

## 6. Tool and invariant
> For each unvisited land cell of grid2, an iterative DFS sinks the whole island while AND-ing `grid1[r][c] == 1` over its cells; the island counts exactly when that flag stays true.

**Common wrong turn here:** returning early from the traversal when the flag turns false.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. For each cell with `grid2 == 1`: `ok = True`, sink it, push it.
2. Pop cells; `ok &= grid1[r][c] == 1`; sink and push land neighbours in grid2.
3. Count the islands with `ok`.

| Input | Expected | What it catches |
|---|---|---|
| `grid1 = [[1, 1, 1, 0, 0], [0, 1, 1, 1, 1], [0, 0, 0, 0, 0], [1, 0, 0, 0, 0], [1, 1, 0, 1, 1]], grid2 = [[1, 1, 1, 0, 0], [0, 0, 1, 1, 1], [0, 1, 0, 0, 0], [1, 0, 1, 1, 0], [0, 1, 0, 1, 0]]` | `3` | the ordinary case |
| `grid1 = [[1, 0, 1, 0, 1], [1, 1, 1, 1, 1], [0, 0, 0, 0, 0], [1, 1, 1, 1, 1], [1, 0, 1, 0, 1]], grid2 = [[0, 0, 0, 0, 0], [1, 1, 1, 1, 1], [0, 1, 0, 1, 0], [0, 1, 0, 1, 0], [1, 0, 0, 0, 1]]` | `2` | islands partly over water |
| `grid1 = [[1]], grid2 = [[1]]` | `1` | one cell |
| `grid1 = [[0]], grid2 = [[1]]` | `0` | over water |
| `grid1 = [[1, 1]], grid2 = [[0, 0]]` | `0` | no islands in grid2 |

**Common wrong turn here:** no test where a bad cell appears in the middle of an island's traversal.

## If you got stuck
- **At step 3:** a comprehension gap. In the second test, mark grid2's islands and their cells that are water in grid1.
- **At step 5:** the real algorithmic difficulty here is small: check every cell while sinking the island.
- **At step 7:** an implementation problem. Finish sinking the island even after the flag fails.
