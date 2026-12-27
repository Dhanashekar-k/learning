# 543. Diameter of Binary Tree: model 7-step loop

[LeetCode 543](https://leetcode.com/problems/diameter-of-binary-tree/) · Day 16, core · Tools allowed: Days 1 to 16 (tree DFS returning values, Day 16).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^4 nodes [Likely].
- Computing heights from scratch at every node is O(n·h), up to 5·10^7 on a path-shaped tree: slow. One O(n) pass is the target [Certain].

**Common wrong turn here:** assuming the longest path passes through the root.

## 2. Contract
- **Input:** the root of a non-empty binary tree.
- **Output:** the number of edges on the longest path between any two nodes [Certain].
- **Edge cases the output must handle:**
  - one node (0);
  - the longest path not through the root;
  - a path-shaped tree.

**Common wrong turn here:** counting nodes instead of edges.

## 3. Brute force
For every node, compute the heights of its two subtrees from scratch and take the best `left + right`. Time O(n·h), space O(h) [Certain].

**Common wrong turn here:** only evaluating the root.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** two separate passes, one for heights and one for diameters, when one suffices.

## 5. Redundancy
> The brute force recomputes the same subtree heights at every ancestor, though a post-order pass already has both children's heights when it reaches a node.

**Common wrong turn here:** "heights are recomputed" without placing the diameter update inside the height computation.

## 6. Tool and invariant
> A post-order DFS returns each node's height (in edges plus one, i.e. nodes on the longest downward path) and, at each node, updates the best diameter with `left_height + right_height`, the longest path whose highest node is this one.

**Common wrong turn here:** returning `left + right` as the height instead of `1 + max(left, right)`.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `best = 0`; `h(None) = 0`.
2. `h(node)`: `l, r = h(left), h(right)`; `best = max(best, l + r)`; return `1 + max(l, r)`.
3. Call `h(root)` and return `best`.

| Input | Expected | What it catches |
|---|---|---|
| `root = [1, 2, 3, 4, 5]` | `3` | through the root |
| `root = [1, 2]` | `1` | two nodes |
| `root = [1]` | `0` | one node |
| `root = [1, 2, None, 3, 4, 5, None, None, 6]` | `4` | not through the root |
| `root = [1, None, 2, None, 3]` | `2` | a path |

**Common wrong turn here:** no test where the answer avoids the root.

## If you got stuck
- **At step 3:** a comprehension gap. In the fourth test, trace the longest path by hand.
- **At step 5:** the real algorithmic difficulty. Every path has one highest node; the best path through that node is the sum of its children's heights.
- **At step 7:** an implementation problem. Return height, record diameter on the side.
