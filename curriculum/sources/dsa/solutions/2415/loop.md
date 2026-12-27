# 2415. Reverse Odd Levels of Binary Tree: model 7-step loop

[LeetCode 2415](https://leetcode.com/problems/reverse-odd-levels-of-binary-tree/) · Day 23, mixed (unlabelled practice) · Best tool: level-order BFS, taught on Day 17.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- A perfect binary tree with up to 2^14 nodes; values from 0 to 10^5 [Likely].
- O(n) is easy; depth is at most 14, so recursion is safe [Certain].

**Common wrong turn here:** swapping child pointers (mirroring subtrees) instead of values.

## 2. Contract
- **Input:** the root of a perfect binary tree.
- **Output:** the same tree with the values at every odd level (1, 3, 5, ...) reversed left to right; even levels unchanged [Certain].
- **Edge cases the output must handle:**
  - one node (nothing to reverse);
  - level 1 only;
  - several odd levels.

**Common wrong turn here:** reversing even levels or every level.

## 3. Brute force
For each node at an odd level, find its mirror (same depth, position reflected) by walking from the root along the reflected path bits, and swap values once per pair. Time O(n log n), space O(log n) [Certain].

**Common wrong turn here:** swapping each pair twice, which undoes the swap.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** rebuilding a new tree.

## 5. Redundancy
> Walking from the root to each mirror repeats the same descents, though a level-order traversal already holds each level as a list, which can be reversed in place.

**Common wrong turn here:** "walks repeat" without using the level lists.

## 6. Tool and invariant
> BFS one level at a time; at odd levels, reverse the list of values and write them back to the nodes in order, keeping the node objects and links unchanged.

**Common wrong turn here:** reversing the node list and relinking, which breaks the tree.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `level = [root]`, `depth = 0`.
2. If depth is odd: `vals = [x.val for x in level][::-1]`, assign back in order.
3. Move to the next level (children in order); return root.

| Input | Expected | What it catches |
|---|---|---|
| `root = [2, 3, 5, 8, 13, 21, 34]` | `[2, 5, 3, 8, 13, 21, 34]` | the ordinary case |
| `root = [7, 13, 11]` | `[7, 11, 13]` | one odd level |
| `root = [0, 1, 2, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2]` | `[0, 2, 1, 0, 0, 0, 0, 2, 2, 2, 2, 1, 1, 1, 1]` | two odd levels |
| `root = [5]` | `[5]` | one node |
| `root = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]` | `[1, 3, 2, 4, 5, 6, 7, 15, 14, 13, 12, 11, 10, 9, 8]` | distinct values everywhere |

**Common wrong turn here:** testing only trees with repeated values, where wrong reversals can look right.

## If you got stuck
- **At step 3:** a comprehension gap. Write the levels of the last test and reverse levels 1 and 3.
- **At step 5:** the real algorithmic difficulty here is small: BFS gives each level as a list.
- **At step 7:** an implementation problem. Reverse values, not nodes.
