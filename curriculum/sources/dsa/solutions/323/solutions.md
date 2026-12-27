# 323. Number of Connected Components in an Undirected Graph: solutions

[LeetCode 323](https://leetcode.com/problems/number-of-connected-components-in-an-undirected-graph/) (Premium) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Minimum-label propagation over the edges until stable.

**Complexity.** Time O(n·E), space O(n) [Certain].

```python
class Solution:
    def countComponents(self, n: int, edges: List[List[int]]) -> int:
        label = list(range(n))
        changed = True
        while changed:
            changed = False
            for a, b in edges:
                m = min(label[a], label[b])
                if label[a] != m or label[b] != m:
                    label[a] = label[b] = m
                    changed = True
        return len(set(label))
```

## Approach 1: Union-find counting merges
**Idea.** Every successful union removes one component. Taught on Day 25.

**Why it works.** Components start at n and each union of two different components reduces the number by exactly one [Certain].

**Complexity.** Time O((n + E)·α(n)), space O(n) [Certain].

```python
class Solution:
    def countComponents(self, n: int, edges: List[List[int]]) -> int:
        parent = list(range(n))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        count = n
        for a, b in edges:
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[ra] = rb
                count -= 1
        return count
```

## Approach 2: DFS from each unvisited node
**Idea.** Count traversal starts. Taught on Day 24.

**Why it works.** Each traversal marks exactly one component [Certain].

**Complexity.** Time O(n + E), space O(n + E) [Certain].

```python
class Solution:
    def countComponents(self, n: int, edges: List[List[int]]) -> int:
        adj = [[] for _ in range(n)]
        for a, b in edges:
            adj[a].append(b)
            adj[b].append(a)
        seen, count = [False] * n, 0
        for s in range(n):
            if seen[s]:
                continue
            count += 1
            seen[s] = True
            stack = [s]
            while stack:
                x = stack.pop()
                for y in adj[x]:
                    if not seen[y]:
                        seen[y] = True
                        stack.append(y)
        return count
```

## Interview choice
Either [Likely]; union-find is shorter and needs no adjacency lists.
