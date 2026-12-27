# 261. Graph Valid Tree: solutions

[LeetCode 261](https://leetcode.com/problems/graph-valid-tree/) (Premium) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Edge count n − 1, plus connectivity by repeated edge scans.

**Complexity.** Time O(n·E), space O(n) [Certain].

```python
class Solution:
    def validTree(self, n: int, edges: List[List[int]]) -> bool:
        if len(edges) != n - 1:
            return False
        reached = {0}
        changed = True
        while changed:
            changed = False
            for a, b in edges:
                if (a in reached) != (b in reached):
                    reached.update((a, b))
                    changed = True
        return len(reached) == n
```

## Approach 1: Edge count plus union-find cycle check
**Idea.** n − 1 edges and no cycle. Taught on Day 25.

**Why it works.** An acyclic graph with n nodes and c components has n − c edges; with n − 1 edges, c = 1, so it is connected. Union-find detects a cycle as an edge inside one component [Certain].

**Complexity.** Time O((n + E)·α(n)), space O(n) [Certain].

```python
class Solution:
    def validTree(self, n: int, edges: List[List[int]]) -> bool:
        if len(edges) != n - 1:
            return False
        parent = list(range(n))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for a, b in edges:
            ra, rb = find(a), find(b)
            if ra == rb:
                return False
            parent[ra] = rb
        return True
```

## Approach 2: Edge count plus one DFS
**Idea.** With n − 1 edges, the graph is a tree exactly when it is connected; check with one traversal from node 0. Taught on Day 24.

**Why it works.** A connected graph with n − 1 edges has no cycle (a spanning tree already uses n − 1 edges) [Certain].

**Complexity.** Time O(n + E), space O(n + E) [Certain].

```python
class Solution:
    def validTree(self, n: int, edges: List[List[int]]) -> bool:
        if len(edges) != n - 1:
            return False
        adj = [[] for _ in range(n)]
        for a, b in edges:
            adj[a].append(b)
            adj[b].append(a)
        seen, stack = {0}, [0]
        while stack:
            x = stack.pop()
            for y in adj[x]:
                if y not in seen:
                    seen.add(y)
                    stack.append(y)
        return len(seen) == n
```

## Interview choice
Approach 1 or 2 [Likely]; the key is to state the n − 1 edge fact first.
