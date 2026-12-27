# 257. Binary Tree Paths: model 7-step loop

[LeetCode 257](https://leetcode.com/problems/binary-tree-paths/) · Day 16, optional · Tools allowed: Days 1 to 16 (tree depth-first search, Day 16)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 to 100 nodes; values within ±100 [Likely].
- DFS with a path is O(n · h) including string building [Certain].

**Common wrong turn here:** emitting paths at nodes with one child (only leaves end a path).

## 2. Contract
- **Input:** `root`.
- **Output:** every root-to-leaf path as a string 'a->b->c', in any order [Certain].
- **Edge cases the output must handle:**
  - one node;
  - negative values;
  - a node with only one child.

**Common wrong turn here:** adding a path at a node that has one child.

## 3. Brute force
For every leaf, walk up through a parent map to the root and reverse. Time O(n · h), space O(n) [Certain].

**Common wrong turn here:** including non-leaf nodes as path ends.

## 4. Target complexity
O(n · h) [Certain].

**Common wrong turn here:** nothing faster: the output can be that large.

## 5. Redundancy
> Walking up from every leaf re-reads shared ancestors, though a top-down DFS extends one shared path and emits it at each leaf.

**Common wrong turn here:** no big-O gain; it is the natural formulation.

## 6. Tool and invariant
> DFS(node, path) carries the values from the root to node; at a leaf, join them with '->'.

**Common wrong turn here:** mutating a shared list without popping after the recursive calls.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. DFS with the current path.
2. At a leaf, emit '->'.join(path).
3. Recurse on existing children only.

| Input | Expected | What it catches |
|---|---|---|
| `root = [1, 2, 3, None, 5]` | `["1->2->5", "1->3"]` | the ordinary case |
| `root = [1]` | `["1"]` | one node |
| `root = [-1, -2]` | `["-1->-2"]` | negatives |
| `root = [1, None, 2, None, 3]` | `["1->2->3"]` | a chain |

**Common wrong turn here:** no single-child test.

## If you got stuck
- **At step 3:** a comprehension gap. List the leaves of the first tree.
- **At step 5:** the real algorithmic difficulty. What does a top-down DFS already know at each leaf?
- **At step 7:** an implementation problem. Only leaves emit a path.
