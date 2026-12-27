# 236. Lowest Common Ancestor of a Binary Tree: model 7-step loop

[LeetCode 236](https://leetcode.com/problems/lowest-common-ancestor-of-a-binary-tree/) · Day 16, core · Tools allowed: Days 1 to 16 (post-order DFS returning values, Day 16).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^5 nodes; values are unique; p ≠ q and both are in the tree [Likely].
- Testing every node as a candidate with a fresh subtree search is O(n^2): too slow at the top end. O(n) is the target [Certain].

**Common wrong turn here:** comparing values as if this were a binary search tree; it is not ordered.

## 2. Contract
- **Input:** `root` and two nodes `p`, `q` (node objects, not values).
- **Output:** the deepest node that has both p and q as descendants, where a node counts as its own descendant [Certain].
- **Edge cases the output must handle:**
  - one of p, q is an ancestor of the other (the answer is that node);
  - p and q in different subtrees of the root;
  - a two-node tree.

**Common wrong turn here:** excluding the case where p itself is the answer.

## 3. Brute force
For every node, check whether its subtree contains both p and q; return the deepest such node. Time O(n^2) worst case, space O(h) [Certain].

**Common wrong turn here:** returning the first such node found top-down, which is the root, not the lowest.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** two root-to-node path searches plus a comparison is O(n) and fine; it just needs more code.

## 5. Redundancy
> The brute force searches the same subtrees again for every candidate, though one post-order pass can report from each subtree whether it contains p or q, and the lowest node where both reports meet is the answer.

**Common wrong turn here:** "searching repeats" without saying what each subtree reports upward.

## 6. Tool and invariant
> `lca(node)` returns p or q if it finds one in the subtree (or the answer itself once both are found), else None; if both children return non-None, node is the answer; if node is p or q, return node immediately.

**Common wrong turn here:** continuing below p after finding it, which is unnecessary because q, if below p, makes p the answer anyway.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If `node` is None, p or q, return `node`.
2. `l = lca(left)`, `r = lca(right)`.
3. If both are non-None, return `node`; else return whichever is non-None.

| Input | Expected | What it catches |
|---|---|---|
| `root = [3, 5, 1, 6, 2, 0, 8, None, None, 7, 4], p = 5, q = 1` | `3` | split at the root |
| `root = [3, 5, 1, 6, 2, 0, 8, None, None, 7, 4], p = 5, q = 4` | `5` | an ancestor of the other |
| `root = [1, 2], p = 1, q = 2` | `1` | two nodes |
| `root = [3, 5, 1, 6, 2, 0, 8, None, None, 7, 4], p = 6, q = 4` | `5` | split below the root |
| `root = [3, 5, 1, 6, 2, 0, 8, None, None, 7, 4], p = 7, q = 8` | `3` | deep nodes on both sides |

**Common wrong turn here:** testing only splits at the root.

## If you got stuck
- **At step 3:** a comprehension gap. Mark p and q on the first test and walk up from each.
- **At step 5:** the real algorithmic difficulty. Let each subtree report "found something"; the answer is where reports from both sides meet.
- **At step 7:** an implementation problem. Return the node itself when it is p or q, before recursing.
