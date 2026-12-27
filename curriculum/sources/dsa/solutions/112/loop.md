# 112. Path Sum: model 7-step loop

[LeetCode 112](https://leetcode.com/problems/path-sum/) · Day 16, core · Tools allowed: Days 1 to 16 (tree DFS carrying state, Day 16).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 5000 nodes; values and target within ±1000 [Likely].
- O(n) traversal is enough. Values can be negative, so a partial sum above the target does not allow pruning [Certain].

**Common wrong turn here:** pruning when the running sum exceeds the target, which is wrong with negative values.

## 2. Contract
- **Input:** `root` and `targetSum`.
- **Output:** `True` if some root-to-leaf path sums to `targetSum` [Certain].
- **Edge cases the output must handle:**
  - empty tree (False, even for target 0);
  - a node with one child is not a leaf;
  - negative values.

**Common wrong turn here:** accepting a path that stops at a node with one child.

## 3. Brute force
List every root-to-leaf path, sum each, compare. Time O(n·h), space O(n·h) [Certain].

**Common wrong turn here:** counting paths that end at internal nodes.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** storing paths when only their sums matter.

## 5. Redundancy
> The brute force rebuilds and re-sums whole paths, though each node only needs the remaining amount its ancestors left, which one subtraction updates.

**Common wrong turn here:** "paths are long" without carrying the running sum.

## 6. Tool and invariant
> DFS carrying `remaining = target − (sum of the path above)`; at a leaf, succeed exactly when `remaining == leaf.val`; otherwise pass `remaining − node.val` to each existing child.

**Common wrong turn here:** testing `remaining == 0` at None children, which accepts one-child nodes as leaves.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If `root` is None, return False.
2. If it is a leaf, return `root.val == targetSum`.
3. Recurse into both children with `targetSum − root.val`; return the `or`.

| Input | Expected | What it catches |
|---|---|---|
| `root = [5, 4, 8, 11, None, 13, 4, 7, 2, None, None, None, 1], targetSum = 22` | `True` | the ordinary case |
| `root = [1, 2, 3], targetSum = 5` | `False` | no matching path |
| `root = [], targetSum = 0` | `False` | empty tree |
| `root = [1, 2], targetSum = 1` | `False` | the root is not a leaf |
| `root = [-2, None, -3], targetSum = -5` | `True` | negative values |
| `root = [1], targetSum = 1` | `True` | a single leaf |

**Common wrong turn here:** no test with a one-child root.

## If you got stuck
- **At step 3:** a comprehension gap. Mark which nodes are leaves in the first test.
- **At step 5:** the real algorithmic difficulty here is small: carry the remaining sum down.
- **At step 7:** an implementation problem. Check for leaves explicitly; never succeed at None.
