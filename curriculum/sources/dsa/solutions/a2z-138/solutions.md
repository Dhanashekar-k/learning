# Morris Preorder Traversal: solutions

[Morris Preorder Traversal (Striver A2Z item; LeetCode 144's contract)](https://leetcode.com/problems/binary-tree-inorder-traversal/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

The checker also verifies that the tree is unchanged after the call.

## Brute force
**Idea.** Recursive preorder.

**Complexity.** Time O(n), space O(h) [Certain].

```python
import sys

class Solution:
    def preorderTraversal(self, root: Optional[TreeNode]) -> List[int]:
        sys.setrecursionlimit(30000)
        out = []

        def go(n):
            if n:
                out.append(n.val)
                go(n.left)
                go(n.right)

        go(root)
        return out
```

## Approach 1: Morris threading, visit on the way down
**Idea.** Same threads, earlier visit.

**Why it works.** A node with a left child is reached first via its parent, which is exactly the preorder moment; visiting then, and only then, lists each node once in preorder, and all threads are removed [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def preorderTraversal(self, root: Optional[TreeNode]) -> List[int]:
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
                    out.append(cur.val)
                    pre.right = cur
                    cur = cur.left
                else:
                    pre.right = None
                    cur = cur.right
        return out
```

## Interview choice
Approach 1 when O(1) space is asked [Likely].
