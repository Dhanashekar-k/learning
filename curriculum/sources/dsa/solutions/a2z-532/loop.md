# Number of distinct islands: model 7-step loop

[Number of Distinct Islands (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/number-of-distinct-islands/1) · Day 22, optional · Tools allowed: Days 1 to 22 (grid DFS and BFS, Day 22)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: count islands (4-directional) with distinct shapes, where two shapes are the same only by translation (no rotation or reflection); signature `countDistinctIslands(self, grid)` [Unclear].

## 1. Constraints
- 1 ≤ n, m ≤ 500 [Unclear].
- One traversal plus hashing each shape is O(n · m log) at most [Certain].

**Common wrong turn here:** treating rotated copies as equal.

## 2. Contract
- **Input:** binary `grid`.
- **Output:** the number of distinct island shapes [Certain].
- **Edge cases the output must handle:**
  - no land (0);
  - two identical shapes far apart (1);
  - mirror images (2).

**Common wrong turn here:** hashing absolute coordinates.

## 3. Brute force
Collect each island's cells, shift them so the minimum row and column are 0, and compare the set with every shape kept so far. Time O(k² · s) for k islands of size s, space O(n · m) [Certain].

**Common wrong turn here:** shifting by the start cell in one island and by the minimum in another.

## 4. Target complexity
O(n · m) expected with hashing (plus sorting inside each island) [Certain].

**Common wrong turn here:** nothing faster: every cell is read.

## 5. Redundancy
> Comparing each new shape with every kept shape repeats pairwise work, though a translation-invariant canonical key per island lets a hash set do the comparison.

**Common wrong turn here:** not naming the canonical key.

## 6. Tool and invariant
> The first cell met in row-major order is the same corner of the shape for every translate, so the sorted tuple of (r − r0, c − c0) is equal exactly for translates.

**Common wrong turn here:** using a traversal-order path string without the 'back' markers (two shapes can share it).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Row-major scan; for each unvisited land cell (r0, c0) traverse its island.
2. Key = sorted tuple of offsets from (r0, c0).
3. Count distinct keys in a set.

| Input | Expected | What it catches |
|---|---|---|
| `grid = [[1, 1, 0, 0, 0], [1, 1, 0, 0, 0], [0, 0, 0, 1, 1], [0, 0, 0, 1, 1]]` | `1` | two equal squares |
| `grid = [[1, 1, 0, 1, 1], [1, 0, 0, 0, 0], [0, 0, 0, 0, 1], [1, 1, 0, 1, 1]]` | `3` | mirror shapes differ |
| `grid = [[0]]` | `0` | no land |
| `grid = [[1, 0, 1]]` | `1` | single cells |

**Common wrong turn here:** no mirror-shape test.

## If you got stuck
- **At step 3:** a comprehension gap. List the islands of the second test with their offsets.
- **At step 5:** the real algorithmic difficulty. What makes two translated shapes look the same?
- **At step 7:** an implementation problem. Anchor at the first cell in scan order.
