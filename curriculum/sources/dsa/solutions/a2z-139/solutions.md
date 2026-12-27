# Morris Inorder Traversal: solutions

[Morris Inorder Traversal (Striver A2Z item; judged on LeetCode 94)](https://leetcode.com/problems/binary-tree-inorder-traversal/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

The checker also verifies that the tree is unchanged after the call.

## Brute force
**Idea.** Recursive inorder.

**Complexity.** Time O(n), space O(h) [Certain].

```python
import sys

class Solution:
    def inorderTraversal(self, root: Optional[TreeNode]) -> List[int]:
        sys.setrecursionlimit(30000)
        out = []

        def go(n):
            if n:
                go(n.left)
                out.append(n.val)
                go(n.right)

        go(root)
        return out
```

## Approach 1: Morris threading
**Idea.** Temporary links from predecessors back to their successors.

**Why it works.** Each node with a left child is reached twice: first via its parent (thread created, go left) and then via the thread (left subtree finished, thread removed, node visited). Every thread is removed, so the tree is restored, and each edge is walked a constant number of times: O(n) [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def inorderTraversal(self, root: Optional[TreeNode]) -> List[int]:
        out, cur = [], root
        while cur:
            if cur.left is None:
                out.append(cur.val)
                cur = cur.right
            else:
                pre = cur.left
                while pre.right and pre.right is not cur:
                    pre = pre.right
                if pre.right is None:
                    pre.right = cur
                    cur = cur.left
                else:
                    pre.right = None
                    out.append(cur.val)
                    cur = cur.right
        return out
```

## Interview choice
Approach 1 when O(1) space is asked; otherwise a stack [Likely].
