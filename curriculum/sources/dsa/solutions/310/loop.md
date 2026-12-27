# 310. Minimum Height Trees: model 7-step loop

[LeetCode 310](https://leetcode.com/problems/minimum-height-trees/) · Day 24, optional · Tools allowed: Days 1 to 24 (adjacency lists, cycle detection and topological order, Day 24)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 2 · 10^4; the edges form a tree [Likely].
- BFS from every node is O(n²) = 4 · 10^8; the target is O(n) [Certain].

**Common wrong turn here:** BFS from every node.

## 2. Contract
- **Input:** n, tree `edges`.
- **Output:** all roots giving minimum height, in any order (one or two of them) [Certain].
- **Edge cases the output must handle:**
  - n = 1 ([0]);
  - n = 2 (both);
  - a path (its middle one or two).

**Common wrong turn here:** returning only one root when there are two.

## 3. Brute force
BFS from each node to get its height; return the nodes with the minimum. Time O(n²), space O(n) [Certain].

**Common wrong turn here:** forgetting n = 1 (no edges).

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** O(n log n) from anything sorted.

## 5. Redundancy
> Every BFS re-explores the whole tree, though the best roots are the centre of the tree, which peeling leaves layer by layer reaches in one pass.

**Common wrong turn here:** not naming the centre.

## 6. Tool and invariant
> Removing all current leaves lowers every remaining node's eccentricity by exactly 1, so the set of minimum-height roots is unchanged until at most two nodes remain.

**Common wrong turn here:** stopping when one leaf layer is left rather than when at most two nodes remain.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Adjacency sets; leaves = degree-1 nodes.
2. While more than 2 nodes remain: remove all leaves, collect new leaves.
3. Return the remaining nodes.

| Input | Expected | What it catches |
|---|---|---|
| `n = 4, edges = [[1, 0], [1, 2], [1, 3]]` | `[1]` | star |
| `n = 6, edges = [[3, 0], [3, 1], [3, 2], [3, 4], [5, 4]]` | `[3, 4]` | two centres |
| `n = 1, edges = []` | `[0]` | one node |
| `n = 2, edges = [[0, 1]]` | `[0, 1]` | two nodes |

**Common wrong turn here:** no one-node test.

## If you got stuck
- **At step 3:** a comprehension gap. Compute the height from each node of the second test.
- **At step 5:** the real algorithmic difficulty. Where do the best roots sit on a longest path?
- **At step 7:** an implementation problem. Peel leaves until at most two remain.
