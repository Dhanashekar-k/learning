# 834. Sum of Distances in Tree: model 7-step loop

[LeetCode 834](https://leetcode.com/problems/sum-of-distances-in-tree/) · Day 44 · Tools allowed: Days 1 to 44 (rerooting DP on trees, Day 44).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 3·10^4; the edges form a tree [Likely].
- A BFS from every node is O(n^2) = 9·10^8: too slow. Rerooting is O(n) [Certain].

**Common wrong turn here:** one BFS per node.

## 2. Contract
- **Input:** n and `edges`.
- **Output:** `ans[i]` = sum of distances from node i to every other node [Certain].
- **Edge cases the output must handle:**
  - n = 1 ([0]);
  - a path (ends have the largest sums);
  - a star.

**Common wrong turn here:** forgetting n = 1 with no edges.

## 3. Brute force
BFS from every node and sum the distances. Time O(n^2), space O(n) [Certain].

**Common wrong turn here:** Floyd-Warshall, O(n^3).

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** LCA-based pair distances, O(n^2 log n).

## 5. Redundancy
> Every BFS recomputes almost the same distances, though moving the root from a node to its child c brings the size(c) nodes in c's subtree one step closer and the other n − size(c) nodes one step farther, so `ans[c] = ans[parent] − size(c) + (n − size(c))`.

**Common wrong turn here:** "searches repeat" without the shift rule.

## 6. Tool and invariant
> First pass (post-order from root 0): subtree sizes and ans[0] = sum of depths. Second pass (pre-order): `ans[c] = ans[p] + n − 2 · size(c)` for each child c of p.

**Common wrong turn here:** computing the second pass in post-order, before parents are final.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Iterative DFS order from 0 with parents and depths.
2. Reverse order: accumulate sizes; ans[0] = Σ depths.
3. Forward order: apply the shift rule.

| Input | Expected | What it catches |
|---|---|---|
| `n = 6, edges = [[0, 1], [0, 2], [2, 3], [2, 4], [2, 5]]` | `[8, 12, 6, 10, 10, 10]` | the ordinary case |
| `n = 1, edges = []` | `[0]` | one node |
| `n = 2, edges = [[1, 0]]` | `[1, 1]` | one edge |
| `n = 3, edges = [[0, 1], [1, 2]]` | `[3, 2, 3]` | a path |
| `n = 4, edges = [[0, 1], [0, 2], [0, 3]]` | `[3, 5, 5, 5]` | a star |

**Common wrong turn here:** no single-node test.

## If you got stuck
- **At step 3:** a comprehension gap. Compute ans[2] in the first test by hand.
- **At step 5:** the real algorithmic difficulty. What changes when the root moves across one edge?
- **At step 7:** an implementation problem. Sizes in reverse DFS order, answers in forward order.
