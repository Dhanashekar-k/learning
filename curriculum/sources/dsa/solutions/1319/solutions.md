# 1319. Number of Operations to Make Network Connected: solutions

[LeetCode 1319](https://leetcode.com/problems/number-of-operations-to-make-network-connected/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

**The counting argument.** A connected graph on n nodes needs at least n − 1 edges, so fewer cables means −1. Moving one cable can join at most two components, so c components need at least c − 1 moves. Conversely, a forest on n nodes with c components has n − c edges; with E ≥ n − 1 cables, at least E − (n − c) ≥ c − 1 cables lie on cycles, and removing a cycle edge never disconnects anything, so c − 1 such cables can each be moved to join two components [Certain].

## Brute force
**Idea.** Count components by label propagation, then apply the counting argument.

**Complexity.** Time O(n·E), space O(n) [Certain].

```python
class Solution:
    def makeConnected(self, n: int, connections: List[List[int]]) -> int:
        if len(connections) < n - 1:
            return -1
        label = list(range(n))
        changed = True
        while changed:
            changed = False
            for a, b in connections:
                m = min(label[a], label[b])
                if label[a] != m or label[b] != m:
                    label[a] = label[b] = m
                    changed = True
        return len(set(label)) - 1
```

## Approach 1: Union-find
**Idea.** Count successful unions to get the components. Taught on Day 25.

**Why it works.** The counting argument above, with components = n minus successful unions [Certain].

**Complexity.** Time O((n + E)·α(n)), space O(n) [Certain].

```python
class Solution:
    def makeConnected(self, n: int, connections: List[List[int]]) -> int:
        if len(connections) < n - 1:
            return -1
        parent = list(range(n))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        comps = n
        for a, b in connections:
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[ra] = rb
                comps -= 1
        return comps - 1
```

## Approach 2: DFS counting components
**Idea.** Count traversal starts. Taught on Day 24.

**Why it works.** Each traversal start marks one component; then the counting argument applies [Certain].

**Complexity.** Time O(n + E), space O(n + E) [Certain].

```python
class Solution:
    def makeConnected(self, n: int, connections: List[List[int]]) -> int:
        if len(connections) < n - 1:
            return -1
        adj = [[] for _ in range(n)]
        for a, b in connections:
            adj[a].append(b)
            adj[b].append(a)
        seen, comps = [False] * n, 0
        for s in range(n):
            if seen[s]:
                continue
            comps += 1
            seen[s] = True
            stack = [s]
            while stack:
                x = stack.pop()
                for y in adj[x]:
                    if not seen[y]:
                        seen[y] = True
                        stack.append(y)
        return comps - 1
```

## Interview choice
Approach 1 [Likely], with the counting argument stated before any code: it is what the interviewer is testing.
