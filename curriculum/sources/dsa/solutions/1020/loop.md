# 1020. Number of Enclaves: model 7-step loop

[LeetCode 1020](https://leetcode.com/problems/number-of-enclaves/) · Day 24, mixed (unlabelled practice) · Best tool: multi-source DFS from the border, taught on Day 22.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Grid up to 500 × 500 of 0 (sea) and 1 (land) [Likely].
- 2.5·10^5 cells: O(m·n) with an explicit stack; recursion would be far too deep [Certain].

**Common wrong turn here:** counting enclosed islands instead of enclosed land cells.

## 2. Contract
- **Input:** `grid`.
- **Output:** the number of land cells from which you cannot walk off the grid (moving through land, 4 directions) [Certain].
- **Edge cases the output must handle:**
  - land only on the border (0);
  - one cell;
  - an enclosed region connected to the border by a thin path (not enclosed).

**Common wrong turn here:** counting islands rather than cells.

## 3. Brute force
Label propagation over land cells until stable; add up the sizes of label classes that contain no border cell. Time O((m·n)^2) worst case, space O(m·n) [Certain].

**Common wrong turn here:** checking border contact only for the starting cell of each region.

## 4. Target complexity
O(m·n) [Certain].

**Common wrong turn here:** a search per land cell.

## 5. Redundancy
> Labelling every region is more than needed, though only border-connected land can escape, so one traversal from all border land cells marks every cell that escapes and the rest are counted directly.

**Common wrong turn here:** "propagation repeats" without starting from the border.

## 6. Tool and invariant
> Multi-source DFS from every border land cell turns all escaping land into sea; afterwards every remaining 1 is an enclave cell.

**Common wrong turn here:** forgetting corner cells when seeding the border.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Push every border cell that is 1, setting it to 0.
2. DFS: set land neighbours to 0 and push them.
3. Return the number of 1s left.

| Input | Expected | What it catches |
|---|---|---|
| `grid = [[0, 0, 0, 0], [1, 0, 1, 0], [0, 1, 1, 0], [0, 0, 0, 0]]` | `3` | the ordinary case |
| `grid = [[0, 1, 1, 0], [0, 0, 1, 0], [0, 0, 1, 0], [0, 0, 0, 0]]` | `0` | connected to the border |
| `grid = [[1]]` | `0` | one border cell |
| `grid = [[0]]` | `0` | sea only |
| `grid = [[0, 0, 0], [0, 1, 0], [0, 0, 0]]` | `1` | a single enclosed cell |

**Common wrong turn here:** no test with a thin escape path.

## If you got stuck
- **At step 3:** a comprehension gap. In the second test, trace the land path to the top edge.
- **At step 5:** the real algorithmic difficulty here is small: sink everything that touches the border, count the rest.
- **At step 7:** an implementation problem. Seed all four edges; explicit stack.
