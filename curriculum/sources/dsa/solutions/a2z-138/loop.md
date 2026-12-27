# Morris Preorder Traversal: model 7-step loop

[Morris Preorder Traversal (Striver A2Z item; LeetCode 144's contract)](https://leetcode.com/problems/binary-tree-inorder-traversal/) · Day 17, optional · Tools allowed: Days 1 to 17 (binary search trees, Day 17); threaded links

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

The sheet links LeetCode 94 for this item; the method here is `preorderTraversal(self, root)` with LeetCode 144's contract [Unclear].

## 1. Constraints
- 0 to 10^4 nodes [Unclear].
- O(n) time, O(1) extra space [Certain].

**Common wrong turn here:** visiting on thread removal (that is inorder).

## 2. Contract
- **Input:** `root`.
- **Output:** the preorder values, O(1) extra space, tree restored [Certain].
- **Edge cases the output must handle:**
  - empty tree;
  - left chain;
  - right chain.

**Common wrong turn here:** returning inorder.

## 3. Brute force
Recursive preorder. Time O(n), space O(h) [Certain].

**Common wrong turn here:** deep recursion.

## 4. Target complexity
O(n) time, O(1) extra space [Certain].

**Common wrong turn here:** a stack is O(h).

## 5. Redundancy
> A stack remembers where to continue after a left subtree, though the left subtree's rightmost node can point back temporarily, exactly as in Morris inorder.

**Common wrong turn here:** not naming the thread.

## 6. Tool and invariant
> Same threading as Morris inorder, but visit cur when the thread is created (before descending left), and not when it is removed.

**Common wrong turn here:** visiting at both moments.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. cur = root.
2. No left child: visit, go right; thread creation: visit, go left; thread removal: go right.
3. Stop at None.

| Input | Expected | What it catches |
|---|---|---|
| `root = [1, None, 2, 3]` | `[1, 2, 3]` | the ordinary case |
| `root = []` | `[]` | empty |
| `root = [1, 2, None, 3]` | `[1, 2, 3]` | left chain |
| `root = [4, 2, 6, 1, 3, 5, 7]` | `[4, 2, 1, 3, 6, 5, 7]` | perfect tree |

**Common wrong turn here:** no left-chain test.

## If you got stuck
- **At step 3:** a comprehension gap. Mark when each node of the last tree would be visited.
- **At step 5:** the real algorithmic difficulty. Which of the two passes through a node is the preorder moment?
- **At step 7:** an implementation problem. Visit on creation, not removal.
