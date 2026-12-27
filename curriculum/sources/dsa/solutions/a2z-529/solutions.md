# Traversal Techniques: solutions

[Traversal Techniques (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/traversal-techniques?category=theory-and-traversals&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Same traversals with list queue and list visited set.

**Complexity.** Time O(V · (V + E)), space O(V) [Certain].

```python
class Solution:
    def bfsAndDfs(self, V: int, adj: List[List[int]]) -> List[List[int]]:
        bfs, queue, seen = [], [0], [0]
        while queue:
            u = queue.pop(0)
            bfs.append(u)
            for v in adj[u]:
                if v not in seen:
                    seen.append(v)
                    queue.append(v)
        dfs, seen2 = [], []

        def go(u):
            seen2.append(u)
            dfs.append(u)
            for v in adj[u]:
                if v not in seen2:
                    go(v)

        go(0)
        return [bfs, dfs]
```

## Approach 1: Deque BFS and explicit-stack DFS
**Idea.** O(1) queue and visited checks; DFS frames keep their position. Taught on Day 22.

**Why it works.** Marking on enqueue makes each vertex enter the BFS queue once; the DFS stack of (vertex, index) pairs advances exactly as the recursive calls would, so the orders match the recursive definitions [Certain].

**Complexity.** Time O(V + E), space O(V) [Certain].

```python
from collections import deque

class Solution:
    def bfsAndDfs(self, V: int, adj: List[List[int]]) -> List[List[int]]:
        seen = [False] * V
        seen[0] = True
        bfs, q = [], deque([0])
        while q:
            u = q.popleft()
            bfs.append(u)
            for v in adj[u]:
                if not seen[v]:
                    seen[v] = True
                    q.append(v)
        seen = [False] * V
        seen[0] = True
        dfs, stack = [0], [(0, 0)]
        while stack:
            u, i = stack[-1]
            if i == len(adj[u]):
                stack.pop()
                continue
            stack[-1] = (u, i + 1)
            v = adj[u][i]
            if not seen[v]:
                seen[v] = True
                dfs.append(v)
                stack.append((v, 0))
        return [bfs, dfs]
```

## Interview choice
Approach 1 [Likely]; recursive DFS is fine in an interview if you mention the depth limit.
