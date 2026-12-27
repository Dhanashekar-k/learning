# 226. Invert Binary Tree: model 7-step loop

[LeetCode 226](https://leetcode.com/problems/invert-binary-tree/) · Day 16, core · Tools allowed: Days 1 to 16 (tree DFS, Day 16).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 100 nodes [Likely].
- Any O(n) traversal works; the question is whether you see the recursive structure [Certain].

**Common wrong turn here:** swapping values across the tree by level, which is far harder than swapping children.

## 2. Contract
- **Input:** the root of a binary tree.
- **Output:** the root of its mirror image (every node's left and right subtrees exchanged); in place is fine [Certain].
- **Edge cases the output must handle:**
  - empty tree;
  - one node;
  - nodes with one child (the child moves to the other side).

**Common wrong turn here:** swapping only the root's children.

## 3. Brute force
Record every node's value with its (depth, position within the full level), mirror each position as `2^depth − 1 − position`, and rebuild the tree from those coordinates. Time O(n), space O(n) [Certain].

**Common wrong turn here:** reversing the level-order list level by level including the missing-child markers, then misreading it.

## 4. Target complexity
O(n) time, O(h) extra space, in place [Certain].

**Common wrong turn here:** building a new tree when the existing nodes can be reused.

## 5. Redundancy
> The coordinate rebuild handles the whole tree at once, though the mirror of a tree is just its root with the mirrored right subtree on the left and the mirrored left subtree on the right.

**Common wrong turn here:** "rebuilding costs memory" without the recursive definition.

## 6. Tool and invariant
> Visit every node once and swap its two child pointers; after a node and all its descendants have been visited, that subtree is mirrored, whatever the visiting order.

**Common wrong turn here:** `node.left = invert(node.right)` followed by `node.right = invert(node.left)`, which reads the already-overwritten left.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If `root` is None, return None.
2. `root.left, root.right = invert(root.right), invert(root.left)` (one tuple assignment).
3. Return `root`.

| Input | Expected | What it catches |
|---|---|---|
| `root = [4, 2, 7, 1, 3, 6, 9]` | `[4, 7, 2, 9, 6, 3, 1]` | a full tree |
| `root = [2, 1, 3]` | `[2, 3, 1]` | one level |
| `root = []` | `[]` | empty |
| `root = [1, 2]` | `[1, None, 2]` | a single child moves sides |
| `root = [1, None, 2, None, 3]` | `[1, 2, None, 3]` | a right path becomes a left path |

**Common wrong turn here:** testing only full trees, where a missing-child bug cannot show.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the first test and its mirror.
- **At step 5:** the real algorithmic difficulty here is small: the mirror is defined recursively.
- **At step 7:** an implementation problem. Swap with one tuple assignment so neither side is overwritten first.
