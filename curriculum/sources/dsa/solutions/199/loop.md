# 199. Binary Tree Right Side View: model 7-step loop

[LeetCode 199](https://leetcode.com/problems/binary-tree-right-side-view/) · Day 17, core · Tools allowed: Days 1 to 17 (tree BFS, Day 17).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 100 nodes [Likely].
- Size is tiny; the task is to define "visible" correctly [Certain].

**Common wrong turn here:** walking only right children from the root, which misses left nodes that stick out below.

## 2. Contract
- **Input:** the root of a binary tree.
- **Output:** the values seen from the right, top to bottom: the rightmost node of each level [Certain].
- **Edge cases the output must handle:**
  - empty tree;
  - a left subtree deeper than the right one;
  - a node with only a left child.

**Common wrong turn here:** returning the right spine only.

## 3. Brute force
Give each node coordinates (depth, position in the full level) and keep, per depth, the node with the largest position. Time O(n), space O(n) [Certain].

**Common wrong turn here:** comparing positions across different depths.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** building the full level-order lists and then discarding all but the last element (fine, but more memory than needed).

## 5. Redundancy
> The coordinate method compares positions it does not need, though a level-by-level BFS already sees each level's nodes in left-to-right order, so the last one popped in a round is the visible one.

**Common wrong turn here:** "coordinates are heavy" without naming the level-order observation.

## 6. Tool and invariant
> BFS one level per round; the last node popped in each round is that level's rightmost node, which is exactly what is visible from the right.

**Common wrong turn here:** taking the first node of each round, which gives the left side view.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If `root` is None return `[]`.
2. For each level of the BFS, remember the value of the last node popped.
3. Append it to the output.

| Input | Expected | What it catches |
|---|---|---|
| `root = [1, 2, 3, None, 5, None, 4]` | `[1, 3, 4]` | the ordinary case |
| `root = [1, None, 3]` | `[1, 3]` | right child only |
| `root = []` | `[]` | empty |
| `root = [1, 2]` | `[1, 2]` | a left child is visible when nothing is to its right |
| `root = [1, 2, 3, 4]` | `[1, 3, 4]` | the left subtree is deeper |

**Common wrong turn here:** no test with a deeper left subtree.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the last test and look at it from the right.
- **At step 5:** the real algorithmic difficulty here is small: it is "last node of each level".
- **At step 7:** an implementation problem. Take the last node of each round, or DFS right-first and record the first node at each new depth.
