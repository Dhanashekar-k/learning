# 2316. Count Unreachable Pairs of Nodes in an Undirected Graph: solutions

[LeetCode 2316](https://leetcode.com/problems/count-unreachable-pairs-of-nodes-in-an-undirected-graph/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Label components, then compare every pair of labels.

**Complexity.** Time O(n^2 + E), space O(n + E) [Certain].

```python
class Solution:
    def countPairs(self, n: int, edges: List[List[int]]) -> int:
        adj = [[] for _ in range(n)]
        for a, b in edges:
            adj[a].append(b)
            adj[b].append(a)
        label = [-1] * n
        for s in range(n):
            if label[s] >= 0:
                continue
            label[s] = s
            stack = [s]
            while stack:
                x = stack.pop()
                for y in adj[x]:
                    if label[y] < 0:
                        label[y] = s
                        stack.append(y)
        return sum(1 for i in range(n) for j in range(i + 1, n) if label[i] != label[j])
```

## Approach 1: Component sizes by iterative DFS
**Idea.** Each component of size s pairs with all nodes of earlier components. Graph traversal is taught on Day 24.

**Why it works.** A pair is unreachable exactly when its nodes are in different components; ordering the components and counting each pair at its later component counts every unordered pair once [Certain].

**Complexity.** Time O(n + E), space O(n + E) [Certain].

```python
class Solution:
    def countPairs(self, n: int, edges: List[List[int]]) -> int:
        adj = [[] for _ in range(n)]
        for a, b in edges:
            adj[a].append(b)
            adj[b].append(a)
        seen_mark = [False] * n
        ans = seen = 0
        for s in range(n):
            if seen_mark[s]:
                continue
            seen_mark[s] = True
            stack, size = [s], 0
            while stack:
                x = stack.pop()
                size += 1
                for y in adj[x]:
                    if not seen_mark[y]:
                        seen_mark[y] = True
                        stack.append(y)
            ans += size * seen
            seen += size
        return ans
```

## Approach 2: Union-find with sizes
**Idea.** Union every edge with union by size; then sum over roots. Union-find is taught on Day 25.

**Why it works.** The roots' sizes are the component sizes; the total pairs minus pairs within components is the answer: `n(n − 1)/2 − Σ s(s − 1)/2` [Certain].

**Complexity.** Time O((n + E)·α(n)), space O(n) [Certain].

```python
class Solution:
    def countPairs(self, n: int, edges: List[List[int]]) -> int:
        parent, size = list(range(n)), [1] * n

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for a, b in edges:
            ra, rb = find(a), find(b)
            if ra != rb:
                if size[ra] < size[rb]:
                    ra, rb = rb, ra
                parent[rb] = ra
                size[ra] += size[rb]
        within = sum(size[r] * (size[r] - 1) // 2 for r in range(n) if find(r) == r)
        return n * (n - 1) // 2 - within
```

## Interview choice
Approach 1 [Likely]; the counting identity is the part worth saying out loud.
