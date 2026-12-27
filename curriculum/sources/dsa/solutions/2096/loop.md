# 2096. Step-By-Step Directions From a Binary Tree Node to Another: model 7-step loop

[LeetCode 2096](https://leetcode.com/problems/step-by-step-directions-from-a-binary-tree-node-to-another/) · Day 39 (tree review) · Tools allowed: Days 1 to 39 (tree paths and lowest common ancestor, Days 16-17).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 2 ≤ n ≤ 10^5 nodes with distinct values 1..n; startValue ≠ destValue [Likely].
- O(n) with root-to-node paths; the tree can be 10^5 deep, so use an explicit stack [Certain].

**Common wrong turn here:** recursive DFS on a path-shaped tree without raising the recursion limit.

## 2. Contract
- **Input:** `root`, `startValue`, `destValue`.
- **Output:** the shortest move string from start to dest using "U" (to parent), "L" and "R" (to children) [Certain].
- **Edge cases the output must handle:**
  - dest is a descendant of start (no "U");
  - start is a descendant of dest (only "U");
  - the two nodes in different subtrees.

**Common wrong turn here:** reversing the start's path and using "L"/"R" instead of "U" on the way up.

## 3. Brute force
Build a parent map by scanning; walk from start to the root and from dest to the root, find the first common node by checking membership in a list, then write "U" for each step up and the reversed child moves down. Time O(n · h), space O(n) [Certain].

**Common wrong turn here:** finding the common ancestor by value equality of paths of different lengths.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** BFS on an undirected copy of the tree, which works but stores an adjacency list.

## 5. Redundancy
> Searching for the meeting point by scanning lists repeats comparisons, though the root-to-start and root-to-dest move strings share exactly the prefix down to the lowest common ancestor, so stripping that common prefix gives the answer.

**Common wrong turn here:** computing the LCA separately from the paths.

## 6. Tool and invariant
> With P = moves from root to start and Q = moves from root to dest, let k be the length of their common prefix; the answer is "U" · (len(P) − k) + Q[k:].

**Common wrong turn here:** building path strings by repeated concatenation in recursion, O(n^2).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Iterative DFS storing, for each node, its parent and the move from it; or collect the path moves for both targets.
2. Strip the common prefix.
3. Return the "U"s plus the remaining moves to dest.

| Input | Expected | What it catches |
|---|---|---|
| `root = [5, 1, 2, 3, None, 6, 4], startValue = 3, destValue = 6` | `"UURL"` | the ordinary case |
| `root = [2, 1], startValue = 2, destValue = 1` | `"L"` | dest below start |
| `root = [1, 2, 3], startValue = 2, destValue = 3` | `"UR"` | siblings |
| `root = [1, None, 2, None, 3], startValue = 3, destValue = 1` | `"UU"` | start below dest |
| `root = [3, 1, 2], startValue = 3, destValue = 2` | `"R"` | from the root |

**Common wrong turn here:** no test where start is below dest.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the first tree and trace from 3 to 6.
- **At step 5:** the real algorithmic difficulty here is small: compare the two root paths.
- **At step 7:** an implementation problem. Iterative traversal; build paths as lists of characters.
