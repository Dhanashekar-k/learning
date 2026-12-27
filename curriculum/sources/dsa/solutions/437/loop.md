# 437. Path Sum III: model 7-step loop

[LeetCode 437](https://leetcode.com/problems/path-sum-iii/) · Day 16, core · Tools allowed: Days 1 to 16 (tree DFS, Day 16, with prefix sums and a hash map from Days 6 and 3).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 1000 nodes; values within ±10^9; target within ±1000 [Likely].
- Starting a downward search at every node is O(n·h), up to 5·10^5 on a path: it passes here, but O(n) exists. Sums can exceed 32 bits in other languages [Certain].

**Common wrong turn here:** pruning when a partial sum passes the target, which is wrong with negative values.

## 2. Contract
- **Input:** `root` and `targetSum`.
- **Output:** the number of downward paths (from a node to one of its descendants, possibly the same node) whose values sum to `targetSum`; paths need not start at the root or end at a leaf [Certain].
- **Edge cases the output must handle:**
  - empty tree (0);
  - zeros (many overlapping paths);
  - negative values;
  - a single node equal to the target.

**Common wrong turn here:** stopping the count at the first match on a path; later extensions can match again.

## 3. Brute force
From every node, DFS downward accumulating the sum and count every hit. Time O(n·h) (O(n^2) on a path), space O(h) [Certain].

**Common wrong turn here:** counting only root-to-leaf paths (that is Path Sum II).

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** storing every path from the root to every node and checking all suffixes, O(n·h) with more memory.

## 5. Redundancy
> The brute force re-adds the same values for every starting node, though a downward path from u to v sums to `prefix(v) − prefix(parent of u)`, so counting earlier prefixes equal to `prefix(v) − target` on the current root path finds all paths ending at v at once.

**Common wrong turn here:** "sums are recomputed" without the prefix-difference identity (Subarray Sum Equals K on a root path).

## 6. Tool and invariant
> DFS with a counter of prefix sums on the current root path (starting with `{0: 1}`); at node v add `count[prefix − target]` to the answer, increment `count[prefix]`, recurse, then decrement it on the way back so only ancestors are counted.

**Common wrong turn here:** not undoing the counter after a subtree, which pairs nodes from different branches.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `count = {0: 1}`, `ans = 0`.
2. `dfs(node, s)`: `s += node.val`; `ans += count[s − target]`; `count[s] += 1`; recurse into children; `count[s] −= 1`.
3. Return `ans`.

| Input | Expected | What it catches |
|---|---|---|
| `root = [10, 5, -3, 3, 2, None, 11, 3, -2, None, 1], targetSum = 8` | `3` | paths that start below the root |
| `root = [5, 4, 8, 11, None, 13, 4, 7, 2, None, None, 5, 1], targetSum = 22` | `3` | several root paths |
| `root = [], targetSum = 0` | `0` | empty |
| `root = [0, 0, 0], targetSum = 0` | `5` | zeros overlap |
| `root = [1, -1, None, 1], targetSum = 0` | `2` | negative values |
| `root = [1], targetSum = 1` | `1` | a single node |

**Common wrong turn here:** never testing zeros, where off-by-one in the counter order shows.

## If you got stuck
- **At step 3:** a comprehension gap. In the first test, list the three paths by hand.
- **At step 5:** the real algorithmic difficulty. On a single root path this is Subarray Sum Equals K; the tree only adds the need to undo counts when backtracking.
- **At step 7:** an implementation problem. Look up `s − target` before inserting `s`, and decrement after the children.
