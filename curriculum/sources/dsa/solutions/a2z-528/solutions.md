# Connected Components: solutions

[Number of Provinces (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/number-of-provinces/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Floyd-Warshall closure and smallest-reachable-index count.

**Complexity.** Time O(V³), space O(V²) [Certain].

```python
class Solution:
    def numProvinces(self, adj: List[List[int]]) -> int:
        n = len(adj)
        reach = [[bool(adj[i][j]) or i == j for j in range(n)] for i in range(n)]
        for k in range(n):
            for i in range(n):
                if reach[i][k]:
                    for j in range(n):
                        if reach[k][j]:
                            reach[i][j] = True
        return sum(1 for i in range(n) if min(j for j in range(n) if reach[i][j]) == i)
```

## Approach 1: Traversal per unvisited vertex
**Idea.** Count the traversals started. Taught on Day 22.

**Why it works.** A traversal from s marks exactly the vertices reachable from s, which is its component; components are disjoint, so each is counted once [Certain].

**Complexity.** Time O(V²) on a matrix, space O(V) [Certain].

```python
class Solution:
    def numProvinces(self, adj: List[List[int]]) -> int:
        n = len(adj)
        seen = [False] * n
        count = 0
        for s in range(n):
            if seen[s]:
                continue
            count += 1
            seen[s] = True
            stack = [s]
            while stack:
                u = stack.pop()
                row = adj[u]
                for v in range(n):
                    if row[v] and not seen[v]:
                        seen[v] = True
                        stack.append(v)
        return count
```

## Approach 2: Union-find
**Idea.** Unite each edge's endpoints; count successful unions. Taught on Day 25.

**Why it works.** Each successful union merges two components into one, so components = V − successful unions [Certain].

**Complexity.** Time O(V² α(V)), space O(V) [Certain].

```python
class Solution:
    def numProvinces(self, adj: List[List[int]]) -> int:
        n = len(adj)
        parent = list(range(n))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        comps = n
        for i in range(n):
            for j in range(i + 1, n):
                if adj[i][j]:
                    a, b = find(i), find(j)
                    if a != b:
                        parent[a] = b
                        comps -= 1
        return comps
```

## Interview choice
Approach 1 [Likely].
