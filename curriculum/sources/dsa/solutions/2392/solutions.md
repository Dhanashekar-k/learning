# 2392. Build a Matrix With Conditions: solutions

[LeetCode 2392](https://leetcode.com/problems/build-a-matrix-with-conditions/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Any valid matrix is accepted; the checker validates the answer and requires `[]` exactly when no matrix exists.

## Brute force
**Idea.** Try every pair of row order and column order.

**Complexity.** Time O((k!)^2 · conditions) worst case, space O(k^2) [Certain].

```python
from itertools import permutations

class Solution:
    def buildMatrix(self, k: int, rowConditions: List[List[int]], colConditions: List[List[int]]) -> List[List[int]]:
        def first_order(conds):
            for perm in permutations(range(1, k + 1)):
                pos = {v: i for i, v in enumerate(perm)}
                if all(pos[a] < pos[b] for a, b in conds):
                    return pos
            return None

        rows, cols = first_order(rowConditions), first_order(colConditions)
        if rows is None or cols is None:
            return []
        mat = [[0] * k for _ in range(k)]
        for v in range(1, k + 1):
            mat[rows[v]][cols[v]] = v
        return mat
```

## Approach 1: Two Kahn topological sorts
**Idea.** Order rows and columns independently. Topological sort is taught on Day 24.

**Why it works.** A valid matrix gives each number a distinct row and column; row conditions only compare rows and column conditions only compare columns, so a valid placement exists exactly when both condition sets are acyclic, and a topological order of each gives one [Certain].

**Complexity.** Time O(k^2 + conditions), space O(k^2 + conditions) [Certain].

```python
from collections import deque

class Solution:
    def buildMatrix(self, k: int, rowConditions: List[List[int]], colConditions: List[List[int]]) -> List[List[int]]:
        def order(conds):
            adj = [[] for _ in range(k + 1)]
            indeg = [0] * (k + 1)
            for a, b in conds:
                adj[a].append(b)
                indeg[b] += 1
            q = deque(v for v in range(1, k + 1) if indeg[v] == 0)
            pos, idx = {}, 0
            while q:
                u = q.popleft()
                pos[u] = idx
                idx += 1
                for v in adj[u]:
                    indeg[v] -= 1
                    if indeg[v] == 0:
                        q.append(v)
            return pos if idx == k else None

        rows, cols = order(rowConditions), order(colConditions)
        if rows is None or cols is None:
            return []
        mat = [[0] * k for _ in range(k)]
        for v in range(1, k + 1):
            mat[rows[v]][cols[v]] = v
        return mat
```

## Approach 2: DFS topological sorts with cycle detection
**Idea.** Reverse post-order of a three-colour DFS gives a topological order; reaching a grey node means a cycle. DFS is taught on Day 24.

**Why it works.** In a DAG, every edge u → v has v finished before u, so reverse finishing order respects all edges; a back edge exists exactly when there is a cycle [Certain].

**Complexity.** Time O(k^2 + conditions), space O(k^2 + conditions) [Certain].

```python
class Solution:
    def buildMatrix(self, k: int, rowConditions: List[List[int]], colConditions: List[List[int]]) -> List[List[int]]:
        def order(conds):
            adj = [[] for _ in range(k + 1)]
            for a, b in conds:
                adj[a].append(b)
            state = [0] * (k + 1)
            post = []
            for s in range(1, k + 1):
                if state[s]:
                    continue
                state[s] = 1
                stack = [(s, 0)]
                while stack:
                    u, i = stack[-1]
                    if i < len(adj[u]):
                        stack[-1] = (u, i + 1)
                        v = adj[u][i]
                        if state[v] == 1:
                            return None
                        if state[v] == 0:
                            state[v] = 1
                            stack.append((v, 0))
                    else:
                        stack.pop()
                        state[u] = 2
                        post.append(u)
            return {v: i for i, v in enumerate(reversed(post))}

        rows, cols = order(rowConditions), order(colConditions)
        if rows is None or cols is None:
            return []
        mat = [[0] * k for _ in range(k)]
        for v in range(1, k + 1):
            mat[rows[v]][cols[v]] = v
        return mat
```

## Interview choice
Approach 1 [Likely]; say up front that rows and columns are independent.
