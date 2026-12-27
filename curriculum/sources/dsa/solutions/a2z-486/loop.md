# Flatten Binary Tree to Linked List: model 7-step loop

[Flatten Binary Tree to Linked List (LeetCode 114, Striver A2Z item)](https://leetcode.com/problems/flatten-binary-tree-to-linked-list/) · Day 17, optional · Tools allowed: Days 1 to 17 (breadth-first search and binary search trees, Day 17)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 0 to 2000 nodes [Likely].
- O(n) time; the follow-up asks for O(1) extra space [Likely].

**Common wrong turn here:** building a new list of nodes instead of rewiring in place.

## 2. Contract
- **Input:** `root`, modified in place.
- **Output:** nothing; the tree becomes a right-pointer chain in preorder, every left pointer None [Certain].
- **Edge cases the output must handle:**
  - empty tree;
  - a left-only chain;
  - already flat.

**Common wrong turn here:** leaving left pointers set.

## 3. Brute force
Collect nodes in preorder, then relink each node's right to the next and left to None. Time O(n), space O(n) [Certain].

**Common wrong turn here:** collecting in inorder.

## 4. Target complexity
O(n) time, O(1) extra space [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> The preorder list stores every node, though for each node with a left subtree, attaching its right subtree to the rightmost node of the left subtree and moving the left subtree to the right does the job in place.

**Common wrong turn here:** no time redundancy; the gain is memory.

## 6. Tool and invariant
> Walk cur down the right chain; if cur has a left child, find the rightmost node of the left subtree, link it to cur.right, move cur.left to cur.right and clear cur.left; then step right.

**Common wrong turn here:** stepping right before splicing.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. cur = root.
2. Splice the left subtree into the right chain when present.
3. Advance cur = cur.right.

| Input | Expected | What it catches |
|---|---|---|
| `root = [1, 2, 5, 3, 4, None, 6]` | `[1, None, 2, None, 3, None, 4, None, 5, None, 6]` | the ordinary case |
| `root = []` | `[]` | empty |
| `root = [0]` | `[0]` | one node |
| `root = [1, 2, None, 3]` | `[1, None, 2, None, 3]` | left chain |

**Common wrong turn here:** no left-chain test.

## If you got stuck
- **At step 3:** a comprehension gap. Write the preorder of the first tree.
- **At step 5:** the real algorithmic difficulty. Where does the right subtree go when the left subtree moves right?
- **At step 7:** an implementation problem. Splice before stepping.
