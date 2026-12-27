# 450. Delete Node in a BST: model 7-step loop

[LeetCode 450](https://leetcode.com/problems/delete-node-in-a-bst/) · Day 17, optional · Tools allowed: Days 1 to 17 (breadth-first search and binary search trees, Day 17)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 0 to 10^4 nodes; distinct values [Likely].
- Following the search path is O(h) [Certain].

**Common wrong turn here:** deleting a node with two children by attaching one subtree arbitrarily, which can break the BST order.

## 2. Contract
- **Input:** `root`, `key`.
- **Output:** the root of a valid BST with key removed (any valid shape is accepted) [Certain].
- **Edge cases the output must handle:**
  - key absent;
  - key at the root;
  - a node with two children.

**Common wrong turn here:** returning the deleted node.

## 3. Brute force
Collect all values except key in sorted order and build a balanced BST from them. Time O(n), space O(n) [Certain].

**Common wrong turn here:** building from an unsorted list.

## 4. Target complexity
O(h) [Certain].

**Common wrong turn here:** rebuilding the whole tree.

## 5. Redundancy
> Rebuilding the tree touches every node, though only the search path and, for a node with two children, the path to its inorder successor change.

**Common wrong turn here:** not naming the successor.

## 6. Tool and invariant
> At the node to delete: no left child → return the right; no right child → return the left; otherwise copy the inorder successor's value (minimum of the right subtree) into it and delete that successor from the right subtree.

**Common wrong turn here:** using the maximum of the right subtree instead of the minimum.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Recurse toward key by comparison.
2. Handle the three cases at the node.
3. Return the (possibly new) subtree root.

| Input | Expected | What it catches |
|---|---|---|
| `root = [5, 3, 6, 2, 4, None, 7], key = 3` | `[5, 4, 6, 2, None, None, 7]` | two children (other valid shapes accepted) |
| `root = [5, 3, 6, 2, 4, None, 7], key = 0` | `[5, 3, 6, 2, 4, None, 7]` | absent |
| `root = [], key = 0` | `[]` | empty |
| `root = [5], key = 5` | `[]` | delete the only node |
| `root = [2, 1], key = 2` | `[1]` | root with one child |

**Common wrong turn here:** no 'only node' test.

## If you got stuck
- **At step 3:** a comprehension gap. Delete 3 from the first tree on paper.
- **At step 5:** the real algorithmic difficulty. Which node can replace a node with two children?
- **At step 7:** an implementation problem. Delete the successor from the right subtree after copying.
