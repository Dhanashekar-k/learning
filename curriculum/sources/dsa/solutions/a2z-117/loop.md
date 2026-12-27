# Count total nodes in a complete BT: model 7-step loop

[Count Complete Tree Nodes (LeetCode 222, Striver A2Z item)](https://leetcode.com/problems/count-complete-tree-nodes/) · Day 17, optional · Tools allowed: Days 1 to 17 (breadth-first search and binary search trees, Day 17); binary search on the last level previews Day 10's ideas

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 0 to 5·10^4 nodes; the tree is complete [Likely].
- Counting every node is O(n); comparing the left and right spine heights gives O(log^2 n) [Certain].

**Common wrong turn here:** ignoring completeness and counting everything (correct but not the intended bound).

## 2. Contract
- **Input:** `root` of a complete binary tree.
- **Output:** the number of nodes [Certain].
- **Edge cases the output must handle:**
  - empty tree;
  - a perfect tree;
  - a last level with one node.

**Common wrong turn here:** returning the height.

## 3. Brute force
Count every node by traversal. Time O(n), space O(h) [Certain].

**Common wrong turn here:** recursing without handling None.

## 4. Target complexity
O(log^2 n) [Certain].

**Common wrong turn here:** nothing faster is known for this interface.

## 5. Redundancy
> Counting every node ignores that in a complete tree, if the leftmost and rightmost depths agree the tree is perfect with 2^h − 1 nodes, and otherwise one of the two subtrees is perfect.

**Common wrong turn here:** not naming the perfect-subtree shortcut.

## 6. Tool and invariant
> count(node) = 2^h − 1 when the left spine and right spine both have height h; else 1 + count(left) + count(right), where one of the two calls returns immediately.

**Common wrong turn here:** comparing the heights of the left and right subtrees' left spines only.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Measure the left-spine and right-spine heights.
2. Equal → 2^h − 1.
3. Else recurse on both children.

| Input | Expected | What it catches |
|---|---|---|
| `root = [1, 2, 3, 4, 5, 6]` | `6` | the ordinary case |
| `root = []` | `0` | empty |
| `root = [1]` | `1` | one node |
| `root = [1, 2, 3, 4, 5, 6, 7]` | `7` | perfect |

**Common wrong turn here:** no perfect-tree test.

## If you got stuck
- **At step 3:** a comprehension gap. Measure the two spines of the first tree.
- **At step 5:** the real algorithmic difficulty. When is a complete tree perfect?
- **At step 7:** an implementation problem. One of the two recursive calls is cheap.
