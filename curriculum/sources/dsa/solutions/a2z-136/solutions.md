# Pre, Post, Inorder in one traversal: solutions

[Pre, Post, Inorder in one traversal (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/pre,-post,-inorder-in-one-traversal) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Three recursive traversals.

**Complexity.** Time O(n), space O(h) [Certain].

```python
class Solution:
    def treeTraversal(self, root: Optional[TreeNode]) -> List[List[int]]:
        ino, pre, post = [], [], []

        def go(n):
            if n is None:
                return
            pre.append(n.val)
            go(n.left)
            ino.append(n.val)
            go(n.right)
            post.append(n.val)

        go(root)
        return [ino, pre, post]
```

## Approach 1: One stack with visit states
**Idea.** Each node is met three times. Taught on Day 16.

**Why it works.** The (node, state) stack simulates the recursion exactly: state 1 is the entry (preorder), state 2 is the return from the left child (inorder), state 3 is the return from the right child (postorder) [Certain].

**Complexity.** Time O(n), space O(h) [Certain].

```python
class Solution:
    def treeTraversal(self, root: Optional[TreeNode]) -> List[List[int]]:
        ino, pre, post = [], [], []
        st = [(root, 1)] if root else []
        while st:
            node, s = st.pop()
            if s == 1:
                pre.append(node.val)
                st.append((node, 2))
                if node.left:
                    st.append((node.left, 1))
            elif s == 2:
                ino.append(node.val)
                st.append((node, 3))
                if node.right:
                    st.append((node.right, 1))
            else:
                post.append(node.val)
        return [ino, pre, post]
```

## Interview choice
Approach 1 [Likely].
