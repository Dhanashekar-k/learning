# 1448. Count Good Nodes in Binary Tree: model 7-step loop

[LeetCode 1448](https://leetcode.com/problems/count-good-nodes-in-binary-tree/) · Day 16, core · Tools allowed: Days 1 to 16 (tree DFS carrying state, Day 16).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^5 nodes; values within ±10^4 [Likely].
- Walking from the root to every node separately is O(n·h), up to 5·10^9 on a path: too slow. One O(n) pass is the target; a path-shaped tree is 10^5 deep, far beyond Python's default recursion limit [Certain].

**Common wrong turn here:** comparing each node only with its parent.

## 2. Contract
- **Input:** the root of a non-empty tree.
- **Output:** the number of nodes X such that no node on the path from the root to X has a value greater than X's [Certain].
- **Edge cases the output must handle:**
  - the root (always good);
  - equal values along the path (still good);
  - negative values;
  - strictly decreasing paths (only the root counts).

**Common wrong turn here:** using `>` instead of `≥`, so equal values stop counting.

## 3. Brute force
For each node, walk its root path (via stored parents) and check the maximum. Time O(n·h), space O(n) [Certain].

**Common wrong turn here:** forgetting that the path includes the node itself, which is harmless here but matters in variants.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** keeping the whole path in a list and taking `max` at each node (O(n·h) again).

## 5. Redundancy
> The brute force rescans each root path, though all a node needs from its ancestors is the largest value among them, which a DFS passes down and updates with one comparison.

**Common wrong turn here:** "paths are long" without carrying the path maximum.

## 6. Tool and invariant
> DFS carrying `high` = the maximum value on the path above the current node; the node is good exactly when `node.val ≥ high`, and its children receive `max(high, node.val)`.

**Common wrong turn here:** starting `high` at 0, which marks negative roots as bad.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Start at the root with `high = −infinity` (or the root's value).
2. At each node: count it if `val ≥ high`; `high = max(high, val)`.
3. Push both children with the new `high`; return the count.

| Input | Expected | What it catches |
|---|---|---|
| `root = [3, 1, 4, 3, None, 1, 5]` | `4` | the ordinary case |
| `root = [3, 3, None, 4, 2]` | `3` | equal values count |
| `root = [1]` | `1` | the root alone |
| `root = [2, None, 4, 10, 8, None, None, 4]` | `4` | a later drop |
| `root = [-1, -2, -3]` | `1` | negative values |

**Common wrong turn here:** no test with negative values.

## If you got stuck
- **At step 3:** a comprehension gap. Write the path maximum next to each node of the first test.
- **At step 5:** the real algorithmic difficulty here is small: pass the running maximum down.
- **At step 7:** an implementation problem. `≥`, and start from minus infinity; use an explicit stack for deep trees.
