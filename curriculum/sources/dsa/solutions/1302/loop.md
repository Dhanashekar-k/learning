# 1302. Deepest Leaves Sum: model 7-step loop

[LeetCode 1302](https://leetcode.com/problems/deepest-leaves-sum/) · Test 3, cold · Best tool: level-order BFS, taught on Day 17.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^4 nodes; values from 1 to 100 [Likely].
- One O(n) traversal suffices; recursion on a path is 10^4 deep [Certain].

**Common wrong turn here:** summing all leaves, not just the deepest ones.

## 2. Contract
- **Input:** the root of a non-empty tree.
- **Output:** the sum of the values of the nodes at the maximum depth [Certain].
- **Edge cases the output must handle:**
  - one node;
  - several deepest leaves in different subtrees;
  - a path-shaped tree.

**Common wrong turn here:** counting a shallower leaf because it is a leaf.

## 3. Brute force
Record each node's parent, compute each node's depth by walking up to the root, then sum the nodes of maximum depth. Time O(n·h), space O(n) [Certain].

**Common wrong turn here:** two full passes are fine; walking to the root per node is the slow part.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** sorting nodes by depth.

## 5. Redundancy
> The brute force recomputes depths by walking up, though a level-by-level traversal knows each node's depth when it is dequeued, and the last level processed is the deepest.

**Common wrong turn here:** "depth is recomputed" without the level-order view.

## 6. Tool and invariant
> BFS one level per round, summing that level's values; the sum from the last round is the answer because no deeper level exists.

**Common wrong turn here:** accumulating across levels instead of resetting the sum each round.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `q = deque([root])`.
2. While q: `s = 0`; process `len(q)` nodes, adding values and pushing children.
3. Return the last `s`.

| Input | Expected | What it catches |
|---|---|---|
| `root = [1, 2, 3, 4, 5, None, 6, 7, None, None, None, None, 8]` | `15` | deepest leaves in different subtrees |
| `root = [6, 7, 8, 2, 7, 1, 3, 9, None, 1, 4, None, None, None, 5]` | `19` | several deepest leaves |
| `root = [1]` | `1` | one node |
| `root = [1, 2, 3]` | `5` | two leaves at the same depth |
| `root = [1, 2, None, 3]` | `3` | a path |

**Common wrong turn here:** no test where a shallower leaf exists.

## If you got stuck
- **At step 3:** a comprehension gap. Mark each node's depth in the first test.
- **At step 5:** the real algorithmic difficulty here is small: the last BFS level is the deepest.
- **At step 7:** an implementation problem. Reset the sum at the start of every level.
