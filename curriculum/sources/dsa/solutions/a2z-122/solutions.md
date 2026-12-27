# Print root to leaf path in BT: solutions

[Root to Leaf Paths (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/root-to-leaf-paths/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Walk up from each leaf.

**Complexity.** Time O(n · h), space O(n) [Certain].

```python
class Solution:
    def Paths(self, root: Optional[TreeNode]) -> List[List[int]]:
        parent, leaves, st = {root: None}, [], [root]
        while st:
            x = st.pop()
            if not x.left and not x.right:
                leaves.append(x)
            for c in (x.right, x.left):
                if c:
                    parent[c] = x
                    st.append(c)
        out = []
        for leaf in leaves:
            path, cur = [], leaf
            while cur:
                path.append(cur.val)
                cur = parent[cur]
            out.append(path[::-1])
        return out
```

## Approach 1: DFS with a shared path
**Idea.** Push on entry, copy at leaves, pop on exit. Tree DFS is taught on Day 16.

**Why it works.** The path is exactly the root-to-node sequence while DFS is at that node, and left-before-right order visits leaves from left to right [Certain].

**Complexity.** Time O(n · h), space O(h) besides the output [Certain].

```python
class Solution:
    def Paths(self, root: Optional[TreeNode]) -> List[List[int]]:
        out, path = [], []

        def go(n):
            path.append(n.val)
            if not n.left and not n.right:
                out.append(path[:])
            else:
                if n.left:
                    go(n.left)
                if n.right:
                    go(n.right)
            path.pop()

        go(root)
        return out
```

## Interview choice
Approach 1 [Likely].
