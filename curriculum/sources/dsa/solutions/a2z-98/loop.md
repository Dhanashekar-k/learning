# Largest BST in Binary Tree: model 7-step loop

[Largest BST in Binary Tree (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/largest-bst-in-binary-tree?category=faqs&source=strivers-a2z-dsa-sheet) · Day 17, optional · Tools allowed: Days 1 to 17 (binary search trees, Day 17)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: return the number of nodes in the largest subtree (a node with all its descendants) that is a BST with strictly increasing inorder; signature `largestBST(self, root)` [Unclear]. LeetCode 333 is the same problem.

## 1. Constraints
- 1 to 10^5 nodes [Unclear].
- Checking every subtree separately is O(n^2); one post-order pass is O(n) [Certain].

**Common wrong turn here:** counting a BST that is not a whole subtree (all descendants must be included).

## 2. Contract
- **Input:** `root`.
- **Output:** the size of the largest BST subtree [Certain].
- **Edge cases the output must handle:**
  - the whole tree is a BST;
  - only leaves qualify (1);
  - duplicates (not a strict BST).

**Common wrong turn here:** allowing equal values.

## 3. Brute force
For every node, check whether its subtree is a BST by an inorder walk and count it. Time O(n^2), space O(h) [Certain].

**Common wrong turn here:** checking only each node against its children.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Checking each subtree separately re-walks the same descendants, though each subtree only needs four numbers from its children: whether they are BSTs, their sizes, and their minimum and maximum values.

**Common wrong turn here:** not naming the four-tuple.

## 6. Tool and invariant
> post(node) returns (is_bst, size, lo, hi); a node is a BST root when both children are and left.hi < node.val < right.lo, with empty children reporting (True, 0, +∞, −∞).

**Common wrong turn here:** using the children's values instead of their subtree min and max.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Iterative post-order computing the tuple per node.
2. Track the best size among BST roots.
3. Return it.

| Input | Expected | What it catches |
|---|---|---|
| `root = [2, 1, 3]` | `3` | whole tree |
| `root = [10, 5, 15, 1, 8, None, 7]` | `3` | the ordinary case |
| `root = [5, 5, 5]` | `1` | duplicates |
| `root = [1]` | `1` | one node |

**Common wrong turn here:** no duplicates test.

## If you got stuck
- **At step 3:** a comprehension gap. Which subtrees of the second tree are BSTs?
- **At step 5:** the real algorithmic difficulty. What must a node know about each child?
- **At step 7:** an implementation problem. Strict inequalities against the children's ranges.
