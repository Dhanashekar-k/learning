# Morris Inorder Traversal: model 7-step loop

[Morris Inorder Traversal (Striver A2Z item; judged on LeetCode 94)](https://leetcode.com/problems/binary-tree-inorder-traversal/) · Day 17, optional · Tools allowed: Days 1 to 17 (binary search trees, Day 17); threaded links

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 0 to 10^4 nodes here (LeetCode 94 allows 100) [Likely].
- Morris traversal is O(n) time with O(1) extra space [Certain].

**Common wrong turn here:** leaving a temporary thread in place, which corrupts the tree.

## 2. Contract
- **Input:** `root`.
- **Output:** the inorder values, using O(1) extra space and leaving the tree unchanged [Certain].
- **Edge cases the output must handle:**
  - empty tree;
  - a left chain (every node gets a thread);
  - a right chain (no threads).

**Common wrong turn here:** returning preorder.

## 3. Brute force
Recursive inorder. Time O(n), space O(h) recursion [Certain].

**Common wrong turn here:** recursing on a deep chain without raising the limit.

## 4. Target complexity
O(n) time, O(1) extra space [Certain].

**Common wrong turn here:** an explicit stack is O(h) space, not O(1).

## 5. Redundancy
> The stack (explicit or recursive) remembers where to return after a left subtree, though that return address can be stored temporarily in the null right pointer of the left subtree's rightmost node.

**Common wrong turn here:** not naming the inorder predecessor's empty right pointer.

## 6. Tool and invariant
> At cur with a left child, find its inorder predecessor pre; if pre.right is None, thread it to cur and go left; if it already points to cur, the left subtree is done: remove the thread, visit cur, go right.

**Common wrong turn here:** visiting cur when creating the thread (that is preorder).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. cur = root.
2. No left child: visit, go right; else thread or unthread as above.
3. Stop when cur is None.

| Input | Expected | What it catches |
|---|---|---|
| `root = [1, None, 2, 3]` | `[1, 3, 2]` | the ordinary case |
| `root = []` | `[]` | empty |
| `root = [1, 2, None, 3]` | `[3, 2, 1]` | left chain |
| `root = [4, 2, 6, 1, 3, 5, 7]` | `[1, 2, 3, 4, 5, 6, 7]` | perfect BST |

**Common wrong turn here:** no left-chain test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the thread created at the root of the last tree.
- **At step 5:** the real algorithmic difficulty. What does the stack remember that a null pointer could store?
- **At step 7:** an implementation problem. Visit when you remove the thread.
