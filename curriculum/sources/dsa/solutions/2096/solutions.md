# 2096. Step-By-Step Directions From a Binary Tree Node to Another: solutions

[LeetCode 2096](https://leetcode.com/problems/step-by-step-directions-from-a-binary-tree-node-to-another/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Parent pointers, two walks to the root, the meeting point by list search.

**Complexity.** Time O(n · h), space O(n) [Certain].

```python
class Solution:
    def getDirections(self, root: Optional[TreeNode], startValue: int, destValue: int) -> str:
        parent, move, node_of = {root.val: None}, {}, {}
        stack = [root]
        while stack:
            x = stack.pop()
            node_of[x.val] = x
            for child, m in ((x.left, "L"), (x.right, "R")):
                if child:
                    parent[child.val] = x.val
                    move[child.val] = m
                    stack.append(child)

        def up(v):
            path = [v]
            while parent[path[-1]] is not None:
                path.append(parent[path[-1]])
            return path

        a, b = up(startValue), up(destValue)
        meet = next(v for v in a if v in b)
        ups = a.index(meet)
        down = [move[v] for v in reversed(b[:b.index(meet)])]
        return "U" * ups + "".join(down)
```

## Approach 1: Root paths and their common prefix
**Idea.** Find both root-to-node move strings with an iterative DFS; strip the common prefix. Tree paths are taught on Day 16.

**Why it works.** The tree path between two nodes goes up from start to their lowest common ancestor, then down to dest. The root paths agree exactly down to that ancestor, so the common prefix length marks it; the rest of start's path counts the "U" moves and the rest of dest's path is the way down [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def getDirections(self, root: Optional[TreeNode], startValue: int, destValue: int) -> str:
        parent, move = {}, {}
        stack = [root]
        while stack:
            x = stack.pop()
            for child, m in ((x.left, "L"), (x.right, "R")):
                if child:
                    parent[child.val] = x.val
                    move[child.val] = m
                    stack.append(child)

        def path(v):
            out = []
            while v in parent:
                out.append(move[v])
                v = parent[v]
            out.reverse()
            return out

        p, q = path(startValue), path(destValue)
        k = 0
        while k < len(p) and k < len(q) and p[k] == q[k]:
            k += 1
        return "U" * (len(p) - k) + "".join(q[k:])
```

## Approach 2: BFS from start over the tree as an undirected graph
**Idea.** Add parent edges labelled "U", run BFS from start, and rebuild the path to dest. BFS is taught on Day 17.

**Why it works.** A tree has exactly one simple path between two nodes, which BFS finds; the edge labels spell it [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
from collections import deque

class Solution:
    def getDirections(self, root: Optional[TreeNode], startValue: int, destValue: int) -> str:
        adj = {}
        stack = [root]
        while stack:
            x = stack.pop()
            adj.setdefault(x.val, [])
            for child, m in ((x.left, "L"), (x.right, "R")):
                if child:
                    adj[x.val].append((child.val, m))
                    adj.setdefault(child.val, []).append((x.val, "U"))
                    stack.append(child)
        prev = {startValue: None}
        q = deque([startValue])
        while q:
            u = q.popleft()
            if u == destValue:
                break
            for v, m in adj[u]:
                if v not in prev:
                    prev[v] = (u, m)
                    q.append(v)
        out, v = [], destValue
        while prev[v] is not None:
            u, m = prev[v]
            out.append(m)
            v = u
        return "".join(reversed(out))
```

## Interview choice
Approach 1 [Likely]; it avoids building a graph and shows the LCA structure.
