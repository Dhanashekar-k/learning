# Topological sort or Kahn's algorithm: solutions

[Topological sort (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/topological-sort/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

Any valid topological order is accepted.

## Brute force
**Idea.** Repeatedly scan for a remaining source.

**Complexity.** Time O(V² · E), space O(V) [Certain].

```python
class Solution:
    def topoSort(self, V: int, edges: List[List[int]]) -> List[int]:
        left, order = set(range(V)), []
        while left:
            for u in sorted(left):
                if not any(a in left and b == u for a, b in edges):
                    order.append(u)
                    left.remove(u)
                    break
        return order
```

## Approach 1: Kahn's algorithm
**Idea.** Queue of current sources. Taught on Day 24.

**Why it works.** A vertex is output only after all its predecessors, because its count reaches 0 only then; in a DAG some vertex always has count 0, so all V are output [Certain].

**Complexity.** Time O(V + E), space O(V + E) [Certain].

```python
from collections import deque

class Solution:
    def topoSort(self, V: int, edges: List[List[int]]) -> List[int]:
        adj = [[] for _ in range(V)]
        indeg = [0] * V
        for a, b in edges:
            adj[a].append(b)
            indeg[b] += 1
        q = deque(u for u in range(V) if indeg[u] == 0)
        out = []
        while q:
            u = q.popleft()
            out.append(u)
            for v in adj[u]:
                indeg[v] -= 1
                if indeg[v] == 0:
                    q.append(v)
        return out
```

## Approach 2: Reversed DFS post-order
**Idea.** A vertex finishes after everything reachable from it. Taught on Day 24.

**Why it works.** In a DAG, when u finishes every successor has already finished, so reversing the finish order puts u before all its successors [Certain].

**Complexity.** Time O(V + E), space O(V + E) [Certain].

```python
class Solution:
    def topoSort(self, V: int, edges: List[List[int]]) -> List[int]:
        adj = [[] for _ in range(V)]
        for a, b in edges:
            adj[a].append(b)
        seen = [False] * V
        post = []
        for s in range(V):
            if seen[s]:
                continue
            seen[s] = True
            stack = [(s, 0)]
            while stack:
                u, i = stack[-1]
                if i == len(adj[u]):
                    post.append(u)
                    stack.pop()
                    continue
                stack[-1] = (u, i + 1)
                v = adj[u][i]
                if not seen[v]:
                    seen[v] = True
                    stack.append((v, 0))
        return post[::-1]
```

## Interview choice
Approach 1 [Likely]; it also detects cycles (output shorter than V).
