# Floyd warshall algorithm: solutions

[Floyd Warshall (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/implementing-floyd-warshall2042/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

The checker returns the matrix after the call.

## Brute force
**Idea.** Bellman-Ford from every source.

**Complexity.** Time O(n² · E), space O(n²) [Certain].

```python
class Solution:
    def shortestDistance(self, matrix: List[List[int]]) -> None:
        n = len(matrix)
        INF = float("inf")
        edges = [(i, j, matrix[i][j]) for i in range(n) for j in range(n) if i != j and matrix[i][j] != -1]
        res = []
        for s in range(n):
            dist = [INF] * n
            dist[s] = 0
            for _ in range(n - 1):
                for u, v, w in edges:
                    if dist[u] + w < dist[v]:
                        dist[v] = dist[u] + w
            res.append(dist)
        for i in range(n):
            for j in range(n):
                matrix[i][j] = -1 if res[i][j] == INF else res[i][j]
```

## Approach 1: Floyd-Warshall
**Idea.** Add intermediate vertices one at a time. Taught on Day 39.

**Why it works.** A shortest path using intermediates up to k either avoids k (old value) or passes through k once (d[i][k] + d[k][j]), both already optimal for intermediates up to k − 1 [Certain].

**Complexity.** Time O(n³), space O(n²) [Certain].

```python
class Solution:
    def shortestDistance(self, matrix: List[List[int]]) -> None:
        n = len(matrix)
        INF = float("inf")
        d = [[0 if i == j else (INF if matrix[i][j] == -1 else matrix[i][j]) for j in range(n)] for i in range(n)]
        for k in range(n):
            dk = d[k]
            for i in range(n):
                dik = d[i][k]
                if dik == INF:
                    continue
                di = d[i]
                for j in range(n):
                    v = dik + dk[j]
                    if v < di[j]:
                        di[j] = v
        for i in range(n):
            for j in range(n):
                matrix[i][j] = -1 if d[i][j] == INF else d[i][j]
```

## Interview choice
Approach 1 [Likely].
