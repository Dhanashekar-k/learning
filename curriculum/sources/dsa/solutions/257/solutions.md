# 257. Binary Tree Paths: solutions

[LeetCode 257](https://leetcode.com/problems/binary-tree-paths/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Paths may be in any order; the checker sorts them.

## Brute force
**Idea.** Parent map, then walk up from each leaf.

**Complexity.** Time O(n · h), space O(n) [Certain].

```python
class Solution:
    def binaryTreePaths(self, root: Optional[TreeNode]) -> List[str]:
        parent, leaves, stack = {root: None}, [], [root]
        while stack:
            x = stack.pop()
            kids = [c for c in (x.left, x.right) if c]
            if not kids:
                leaves.append(x)
            for c in kids:
                parent[c] = x
                stack.append(c)
        out = []
        for leaf in leaves:
            path, cur = [], leaf
            while cur:
                path.append(str(cur.val))
                cur = parent[cur]
            out.append("->".join(reversed(path)))
        return out
```

## Approach 1: Top-down DFS with the current path
**Idea.** Extend the path and emit at leaves. Taught on Day 16.

**Why it works.** Each root-to-leaf path is the stack of values when DFS reaches that leaf, and every leaf is reached once [Certain].

**Complexity.** Time O(n · h), space O(h) besides the output [Certain].

```python
class Solution:
    def binaryTreePaths(self, root: Optional[TreeNode]) -> List[str]:
        out, path = [], []

        def go(node):
            path.append(str(node.val))
            if not node.left and not node.right:
                out.append("->".join(path))
            for c in (node.left, node.right):
                if c:
                    go(c)
            path.pop()

        go(root)
        return out
```

## Interview choice
Approach 1 [Likely].
