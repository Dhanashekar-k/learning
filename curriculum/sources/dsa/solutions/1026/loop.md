# 1026. Maximum Difference Between Node and Ancestor: model 7-step loop

[LeetCode 1026](https://leetcode.com/problems/maximum-difference-between-node-and-ancestor/) · Test 3, cold · Best tool: DFS carrying path state, taught on Day 16.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 2 to 5000 nodes; values from 0 to 10^5 [Likely].
- Comparing every node with every descendant is O(n·h), up to 1.25·10^7 on a path: slow. One pass is O(n) [Certain].

**Common wrong turn here:** comparing each node only with its parent.

## 2. Contract
- **Input:** the root of a tree with at least two nodes.
- **Output:** the maximum `|a.val − b.val|` over pairs where a is an ancestor of b [Certain].
- **Edge cases the output must handle:**
  - two nodes;
  - all values equal (0);
  - the extremes on different branches (not ancestor-related, so they do not count).

**Common wrong turn here:** taking the global max minus the global min, which ignores the ancestor requirement.

## 3. Brute force
For every node, scan all its descendants and take the largest absolute difference. Time O(n·h), O(n^2) on a path; space O(h) [Certain].

**Common wrong turn here:** including the node itself, which only adds a zero difference (harmless).

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** storing each path and taking min and max of it at every node (O(n·h)).

## 5. Redundancy
> The brute force rescans descendants for every ancestor, though for each node the best partner is either the smallest or the largest value on its root path, which a DFS can carry down.

**Common wrong turn here:** "pairs are many" without the path min/max idea.

## 6. Tool and invariant
> DFS carrying `lo` and `hi`, the minimum and maximum on the path from the root to the current node inclusive; at every node the best difference ending there is `hi − lo`, and the answer is the maximum over all nodes.

**Common wrong turn here:** updating lo and hi after recursing instead of before passing them down.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Stack of `(node, lo, hi)` starting with `(root, root.val, root.val)`.
2. Pop; update `lo, hi` with the node's value; update the answer with `hi − lo`.
3. Push the children with the updated `lo, hi`.

| Input | Expected | What it catches |
|---|---|---|
| `root = [8, 3, 10, 1, 6, None, 14, None, None, 4, 7, 13]` | `7` | the ordinary case |
| `root = [1, None, 2, None, 0, 3]` | `3` | the minimum below the maximum |
| `root = [1, 2]` | `1` | two nodes |
| `root = [5, 5]` | `0` | equal values |
| `root = [0, None, 100000]` | `100000` | extremes |

**Common wrong turn here:** no test where the global extremes are on different branches.

## If you got stuck
- **At step 3:** a comprehension gap. For the first test, list each node's ancestors.
- **At step 5:** the real algorithmic difficulty here is small: carry the path's min and max down.
- **At step 7:** an implementation problem. Include the current node before computing `hi − lo`.
