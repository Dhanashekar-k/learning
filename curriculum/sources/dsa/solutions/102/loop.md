# 102. Binary Tree Level Order Traversal: model 7-step loop

[LeetCode 102](https://leetcode.com/problems/binary-tree-level-order-traversal/) · Day 17, core · Tools allowed: Days 1 to 17 (tree BFS, Day 17).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 2000 nodes [Likely].
- Any O(n) traversal works; the question is grouping by level cleanly [Certain].

**Common wrong turn here:** a plain BFS that outputs one flat list and loses the level boundaries.

## 2. Contract
- **Input:** the root of a binary tree.
- **Output:** a list of levels, each a list of values from left to right [Certain].
- **Edge cases the output must handle:**
  - empty tree (`[]`);
  - one node;
  - levels with gaps (missing children).

**Common wrong turn here:** returning `[[]]` for an empty tree.

## 3. Brute force
For each depth d from 0 to the height, traverse the tree again collecting the nodes at depth d. Time O(n·h), space O(h) [Certain].

**Common wrong turn here:** collecting nodes right to left within a level.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** pushing `(node, depth)` pairs and sorting by depth afterwards, O(n log n) for no reason.

## 5. Redundancy
> The brute force walks the top of the tree once per level, though a queue already holds the nodes of one level when the previous level has been processed, so its current length marks the boundary.

**Common wrong turn here:** "levels repeat" without saying how a queue separates them.

## 6. Tool and invariant
> BFS where each round starts with exactly one level in the queue: record `len(q)`, pop that many nodes into a new list while pushing their children, and the queue then holds exactly the next level.

**Common wrong turn here:** using `len(q)` inside the loop condition, which changes as children are appended.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If `root` is None return `[]`; `q = deque([root])`.
2. While `q`: `level = []`; repeat `len(q)` times: pop, append value, push children.
3. Append `level` to the output.

| Input | Expected | What it catches |
|---|---|---|
| `root = [3, 9, 20, None, None, 15, 7]` | `[[3], [9, 20], [15, 7]]` | the ordinary case |
| `root = [1]` | `[[1]]` | one node |
| `root = []` | `[]` | empty |
| `root = [1, 2, None, 3]` | `[[1], [2], [3]]` | a path |
| `root = [1, 2, 3, 4, None, None, 5]` | `[[1], [2, 3], [4, 5]]` | gaps inside a level |

**Common wrong turn here:** no empty-tree test.

## If you got stuck
- **At step 3:** a comprehension gap. Write the levels of the first test by hand.
- **At step 5:** the real algorithmic difficulty here is small: the queue length at the start of a round is the level size.
- **At step 7:** an implementation problem. Freeze `len(q)` before the inner loop.
