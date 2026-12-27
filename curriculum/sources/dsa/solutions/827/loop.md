# 827. Making A Large Island: model 7-step loop

[LeetCode 827](https://leetcode.com/problems/making-a-large-island/) · Day 22, optional · Tools allowed: Days 1 to 22 (grid DFS and BFS, Day 22)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n × n grid, 1 ≤ n ≤ 500 [Likely].
- n² = 2.5 · 10^5 cells, so the target is O(n²); flipping each zero and recounting is O(n^4) ≈ 6 · 10^10 [Certain].

**Common wrong turn here:** recounting the whole grid after each flip.

## 2. Contract
- **Input:** binary `grid`.
- **Output:** the largest island size after changing at most one 0 to 1 [Certain].
- **Edge cases the output must handle:**
  - no zero (answer n²);
  - no one (answer 1);
  - a zero touching the same island on two sides.

**Common wrong turn here:** returning 0 for an all-zero grid (one flip makes an island of 1).

## 3. Brute force
Flip each 0 in turn and measure the largest island with a full traversal. Time O(n^4), space O(n²) [Certain].

**Common wrong turn here:** forgetting the case with no zero at all.

## 4. Target complexity
O(n²) [Certain].

**Common wrong turn here:** O(n² log n) from sorting anything (not needed).

## 5. Redundancy
> Each flip re-traverses islands that do not change, though one labelling pass gives every island an id and a size, after which a flipped cell's island is 1 plus the sizes of its distinct neighbouring ids.

**Common wrong turn here:** not naming the island ids.

## 6. Tool and invariant
> After labelling, label[r][c] is the id of the island containing (r, c) and size[id] its cell count; a zero's merged size is 1 + Σ size over the set of distinct neighbour ids.

**Common wrong turn here:** summing over neighbours instead of over distinct ids.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Label islands iteratively (ids from 2) and record sizes.
2. best = largest size (covers the no-zero grid).
3. For each zero, 1 + sizes of distinct neighbour ids.

| Input | Expected | What it catches |
|---|---|---|
| `grid = [[1, 0], [0, 1]]` | `3` | the ordinary case |
| `grid = [[1, 1], [1, 0]]` | `4` | zero touching one island twice |
| `grid = [[1, 1], [1, 1]]` | `4` | no zero |
| `grid = [[0, 0], [0, 0]]` | `1` | no one |

**Common wrong turn here:** no test where one island touches a zero on two sides.

## If you got stuck
- **At step 3:** a comprehension gap. Flip each zero of the first test by hand.
- **At step 5:** the real algorithmic difficulty. What do you recompute that never changes?
- **At step 7:** an implementation problem. Use a set of ids.
