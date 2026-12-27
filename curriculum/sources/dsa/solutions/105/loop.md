# 105. Construct Binary Tree from Preorder and Inorder Traversal: model 7-step loop

[LeetCode 105](https://leetcode.com/problems/construct-binary-tree-from-preorder-and-inorder-traversal/) · Day 17, core · Tools allowed: Days 1 to 17 (traversal orders, Days 16 and 17; hash maps, Day 3).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 3000 nodes; values are unique; both lists describe the same tree [Likely].
- Searching the inorder list for each root and slicing is O(n^2) = 9·10^6 element operations: passes, but O(n) exists. A path-shaped tree is 3000 deep [Certain].

**Common wrong turn here:** forgetting that uniqueness is what makes the tree recoverable; with duplicates it is ambiguous.

## 2. Contract
- **Input:** `preorder` and `inorder`.
- **Output:** the root of the tree with those traversals [Certain].
- **Edge cases the output must handle:**
  - one node;
  - a left path (inorder is reversed preorder);
  - a right path (inorder equals preorder).

**Common wrong turn here:** splitting the preorder list at the wrong index (the left subtree's size comes from inorder).

## 3. Brute force
Take `preorder[0]` as the root, find it in inorder with a linear search, slice both lists into left and right parts, recurse. Time O(n^2), space O(n^2) for the slices in the worst case [Certain].

**Common wrong turn here:** slicing preorder by the root's inorder index without accounting for the root itself.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** keeping the slices but adding a hash map, which still copies O(n^2) elements.

## 5. Redundancy
> The brute force searches inorder linearly and copies sublists at every level, though a value-to-index map finds each root in O(1) and index bounds describe each subproblem without copying.

**Common wrong turn here:** "slices are slow" without replacing them by bounds.

## 6. Tool and invariant
> Consume preorder left to right with a pointer; `build(lo, hi)` builds the subtree whose inorder span is `[lo, hi]`: its root is the next preorder value, at inorder index m, and the left subtree is `build(lo, m − 1)` built before the right subtree `build(m + 1, hi)`.

**Common wrong turn here:** building the right subtree first, which consumes preorder in the wrong order.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `pos = {value: index in inorder}`, `i = 0` (next preorder index).
2. `build(lo, hi)`: if `lo > hi` return None; `root = TreeNode(preorder[i])`; `i += 1`; `m = pos[root.val]`; `root.left = build(lo, m − 1)`; `root.right = build(m + 1, hi)`.
3. Return `build(0, n − 1)`.

| Input | Expected | What it catches |
|---|---|---|
| `preorder = [3, 9, 20, 15, 7], inorder = [9, 3, 15, 20, 7]` | `[3, 9, 20, None, None, 15, 7]` | the ordinary case |
| `preorder = [-1], inorder = [-1]` | `[-1]` | one node |
| `preorder = [1, 2], inorder = [2, 1]` | `[1, 2]` | a left child |
| `preorder = [1, 2], inorder = [1, 2]` | `[1, None, 2]` | a right child |
| `preorder = [1, 2, 3], inorder = [3, 2, 1]` | `[1, 2, None, 3]` | a left path |

**Common wrong turn here:** testing only balanced trees.

## If you got stuck
- **At step 3:** a comprehension gap. Mark the root in both lists of the first test and split inorder around it.
- **At step 5:** the real algorithmic difficulty. Preorder gives roots in order; inorder gives the size of each left subtree.
- **At step 7:** an implementation problem. One shared preorder pointer, left subtree first.
