# 863. All Nodes Distance K in Binary Tree: solutions

[LeetCode 863](https://leetcode.com/problems/all-nodes-distance-k-in-binary-tree/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Values may be returned in any order; the checker sorts them.

## Brute force
**Idea.** Distance from every node to target via their lowest common ancestor.

**Complexity.** Time O(n·h), space O(n) [Certain].

```python
class Solution:
    def distanceK(self, root: TreeNode, target: TreeNode, k: int) -> List[int]:
        parent, depth, nodes, stack = {root: None}, {root: 0}, [], [root]
        while stack:
            x = stack.pop()
            nodes.append(x)
            for c in (x.left, x.right):
                if c:
                    parent[c], depth[c] = x, depth[x] + 1
                    stack.append(c)

        def dist(a, b):
            d = 0
            while depth[a] > depth[b]:
                a, d = parent[a], d + 1
            while depth[b] > depth[a]:
                b, d = parent[b], d + 1
            while a is not b:
                a, b, d = parent[a], parent[b], d + 2
            return d

        return [x.val for x in nodes if dist(x, target) == k]
```

## Approach 1: Parent links plus BFS for k levels
**Idea.** Make the tree undirected and BFS from target. Taught on Days 17 and 23.

**Why it works.** In a tree the graph distance equals the number of edges on the unique path; BFS level i holds exactly the nodes at distance i [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
from collections import deque

class Solution:
    def distanceK(self, root: TreeNode, target: TreeNode, k: int) -> List[int]:
        parent, stack = {root: None}, [root]
        while stack:
            x = stack.pop()
            for c in (x.left, x.right):
                if c:
                    parent[c] = x
                    stack.append(c)
        seen, q = {target}, deque([target])
        for _ in range(k):
            for _ in range(len(q)):
                x = q.popleft()
                for y in (x.left, x.right, parent[x]):
                    if y and y not in seen:
                        seen.add(y)
                        q.append(y)
        return [x.val for x in q]
```

## Approach 2: DFS that returns the distance to target
**Idea.** A recursive call returns the distance from its node to target if target is in its subtree, else −1. When an ancestor at distance d is found, collect nodes at depth `k − d − 1` in its other subtree (and the ancestor itself when d = k).

**Why it works.** Every node at distance k is either below target (depth k in target's subtree) or reached through the first common ancestor on target's root path, going down the side that does not contain target [Certain].

**Complexity.** Time O(n), space O(h) stack [Certain].

```python
class Solution:
    def distanceK(self, root: TreeNode, target: TreeNode, k: int) -> List[int]:
        out = []

        def collect(node, depth):
            if node is None or depth < 0:
                return
            if depth == 0:
                out.append(node.val)
                return
            collect(node.left, depth - 1)
            collect(node.right, depth - 1)

        def dfs(node):
            if node is None:
                return -1
            if node is target:
                collect(node, k)
                return 0
            for here, other in ((node.left, node.right), (node.right, node.left)):
                d = dfs(here)
                if d >= 0:
                    if d + 1 == k:
                        out.append(node.val)
                    else:
                        collect(other, k - d - 2)
                    return d + 1
            return -1

        dfs(root)
        return out
```

## Interview choice
Approach 1 [Likely]; it reuses the "tree as graph" idea from the infection problem.
