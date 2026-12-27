# 124. Binary Tree Maximum Path Sum: model 7-step loop

[LeetCode 124](https://leetcode.com/problems/binary-tree-maximum-path-sum/) · Day 21, coverage set · Tools allowed: Days 1 to 21 (post-order DFS returning values, Day 16).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 3·10^4 nodes; values within ±1000 [Likely].
- Summing the path between every pair of nodes is O(n^2) = 9·10^8: too slow. One O(n) post-order pass is the target. A path-shaped tree is 3·10^4 deep [Certain].

**Common wrong turn here:** initialising the answer to 0, which is wrong when every value is negative.

## 2. Contract
- **Input:** the root of a non-empty tree.
- **Output:** the largest sum of node values along any path (a sequence of adjacent nodes, each used once, at least one node, not necessarily through the root) [Certain].
- **Edge cases the output must handle:**
  - all negative values (the answer is the largest single value);
  - one node;
  - the best path not through the root.

**Common wrong turn here:** forcing paths to start at the root or end at a leaf.

## 3. Brute force
From every node, explore the whole tree as an undirected graph, accumulating path sums to every other node; keep the maximum. Time O(n^2), space O(n) [Certain].

**Common wrong turn here:** forgetting single-node paths.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** computing the best downward path from scratch at every node (O(n·h)).

## 5. Redundancy
> The brute force re-sums the same downward branches for every pair, though every path has one highest node, and the best path with highest node v is v plus the best non-negative downward gain from each child, which a post-order pass already has.

**Common wrong turn here:** "pairs repeat" without the highest-node decomposition.

## 6. Tool and invariant
> Post-order `gain(node)` returns the best sum of a downward path starting at node (at least the node itself), using `max(0, gain(child))` for each side; at each node update the answer with `node.val + max(0, gain(left)) + max(0, gain(right))`.

**Common wrong turn here:** returning the two-sided sum upward; a parent can extend only one side.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `best = −infinity`.
2. `gain(node)`: `l = max(0, gain(left))`, `r = max(0, gain(right))`; `best = max(best, val + l + r)`; return `val + max(l, r)`.
3. Call `gain(root)`; return `best`.

| Input | Expected | What it catches |
|---|---|---|
| `root = [1, 2, 3]` | `6` | through the root |
| `root = [-10, 9, 20, None, None, 15, 7]` | `42` | the root excluded |
| `root = [-3]` | `-3` | one negative node |
| `root = [2, -1]` | `2` | a negative child is dropped |
| `root = [-1, -2, -3]` | `-1` | all negative |
| `root = [5, 4, 8, 11, None, 13, 4, 7, 2, None, None, None, 1]` | `48` | a long bent path |

**Common wrong turn here:** no all-negative test.

## If you got stuck
- **At step 3:** a comprehension gap. In the second test, find the path that gives 42.
- **At step 5:** the real algorithmic difficulty. Split every path at its highest node; return one-sided gains upward, record two-sided sums on the side.
- **At step 7:** an implementation problem. Clamp child gains at 0 and start `best` at minus infinity.
