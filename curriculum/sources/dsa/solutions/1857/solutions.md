# 1857. Largest Color Value in a Directed Graph: solutions

[LeetCode 1857](https://leetcode.com/problems/largest-color-value-in-a-directed-graph/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Cycle check, then every path from every node.

**Complexity.** Time exponential, space O(n) [Certain].

```python
from collections import Counter

class Solution:
    def largestPathValue(self, colors: str, edges: List[List[int]]) -> int:
        n = len(colors)
        adj = [[] for _ in range(n)]
        for a, b in edges:
            adj[a].append(b)
        state = [0] * n

        def has_cycle(u):
            state[u] = 1
            for v in adj[u]:
                if state[v] == 1 or (state[v] == 0 and has_cycle(v)):
                    return True
            state[u] = 2
            return False

        if any(state[u] == 0 and has_cycle(u) for u in range(n)):
            return -1
        best = 0

        def walk(u, cnt):
            nonlocal best
            cnt[colors[u]] += 1
            best = max(best, cnt[colors[u]])
            for v in adj[u]:
                walk(v, cnt)
            cnt[colors[u]] -= 1

        for s in range(n):
            walk(s, Counter())
        return best
```

## Approach 1: Kahn's order with 26 counts per node
**Idea.** Topological DP of colour counts; unpopped nodes mean a cycle. Topological sort is taught on Day 24.

**Why it works.** Kahn's algorithm pops all nodes exactly when the graph is acyclic. In that order every predecessor of v is final before v, so dp[v][c] is the max over predecessors plus v's own contribution, covering every path ending at v [Certain].

**Complexity.** Time O(26 · (n + m)), space O(26 n) [Certain].

```python
from collections import deque

class Solution:
    def largestPathValue(self, colors: str, edges: List[List[int]]) -> int:
        n = len(colors)
        adj = [[] for _ in range(n)]
        indeg = [0] * n
        for a, b in edges:
            adj[a].append(b)
            indeg[b] += 1
        col = [ord(c) - 97 for c in colors]
        dp = [[0] * 26 for _ in range(n)]
        q = deque(i for i in range(n) if indeg[i] == 0)
        seen = best = 0
        while q:
            u = q.popleft()
            seen += 1
            du = dp[u]
            du[col[u]] += 1
            if du[col[u]] > best:
                best = du[col[u]]
            for v in adj[u]:
                dv = dp[v]
                for c in range(26):
                    if du[c] > dv[c]:
                        dv[c] = du[c]
                indeg[v] -= 1
                if indeg[v] == 0:
                    q.append(v)
        return best if seen == n else -1
```

## Approach 2: Iterative DFS with colouring and post-order DP
**Idea.** dp[v][c] = best count of colour c on a path starting at v, computed in post-order; a grey node reached again means a cycle. DFS is taught on Day 24.

**Why it works.** Post-order finishes all successors before v; the three-colour DFS detects back edges, which exist exactly when there is a cycle [Certain].

**Complexity.** Time O(26 · (n + m)), space O(26 n) [Certain].

```python
class Solution:
    def largestPathValue(self, colors: str, edges: List[List[int]]) -> int:
        n = len(colors)
        adj = [[] for _ in range(n)]
        for a, b in edges:
            adj[a].append(b)
        col = [ord(c) - 97 for c in colors]
        dp = [None] * n
        state = [0] * n
        for s in range(n):
            if state[s]:
                continue
            stack = [(s, 0)]
            state[s] = 1
            while stack:
                u, k = stack[-1]
                if k < len(adj[u]):
                    stack[-1] = (u, k + 1)
                    v = adj[u][k]
                    if state[v] == 1:
                        return -1
                    if state[v] == 0:
                        state[v] = 1
                        stack.append((v, 0))
                else:
                    stack.pop()
                    row = [0] * 26
                    for v in adj[u]:
                        dv = dp[v]
                        for c in range(26):
                            if dv[c] > row[c]:
                                row[c] = dv[c]
                    row[col[u]] += 1
                    dp[u] = row
                    state[u] = 2
        return max(max(r) for r in dp)
```

## Interview choice
Approach 1 [Likely]: cycle detection and DP come from the same pass.
