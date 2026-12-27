# 104. Maximum Depth of Binary Tree: model 7-step loop

[LeetCode 104](https://leetcode.com/problems/maximum-depth-of-binary-tree/) · Day 15, core · Tools allowed: Days 1 to 15 (recursion, Day 15). Level-order BFS in the solutions comes on Day 17.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^4 nodes [Likely].
- Any O(n) traversal is fine. A path-shaped tree is 10^4 deep, above Python's default recursion limit of 1000; whether LeetCode raises that limit is [Unclear] [Certain].

**Common wrong turn here:** ignoring recursion depth because "trees are balanced"; nothing says they are.

## 2. Contract
- **Input:** the root of a binary tree (possibly empty).
- **Output:** the number of nodes on the longest root-to-leaf path [Certain].
- **Edge cases the output must handle:**
  - empty tree (0);
  - one node (1);
  - a path-shaped tree.

**Common wrong turn here:** counting edges instead of nodes.

## 3. Brute force
List every root-to-leaf path explicitly (copying the path at each leaf) and take the longest. Time O(n·h), space O(n·h) [Certain].

**Common wrong turn here:** returning the depth of the leftmost leaf only.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** computing the height of each node from scratch (O(n·h)).

## 5. Redundancy
> The brute force copies whole paths, though the depth of a tree is just one more than the larger depth of its two subtrees.

**Common wrong turn here:** "paths are long" without the recursive definition.

## 6. Tool and invariant
> `depth(None) = 0` and `depth(node) = 1 + max(depth(left), depth(right))`; every node is visited once.

**Common wrong turn here:** treating a node with one child as a leaf by taking the min, which belongs to the minimum-depth problem.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If `root` is None, return 0.
2. Recurse into both children.
3. Return `1 + max(left, right)`.

| Input | Expected | What it catches |
|---|---|---|
| `root = [3, 9, 20, None, None, 15, 7]` | `3` | the ordinary case |
| `root = [1, None, 2]` | `2` | one child only |
| `root = []` | `0` | empty tree |
| `root = [1]` | `1` | one node |
| `root = [1, 2, None, 3, None, 4]` | `4` | a left path |

**Common wrong turn here:** no test with a missing child, where min/max mistakes show.

## If you got stuck
- **At step 3:** a comprehension gap. Read the level-order list into a drawing first.
- **At step 5:** the real algorithmic difficulty here is small: define depth in terms of the children's depths.
- **At step 7:** an implementation problem. Base case returns 0 for None, not 1.
