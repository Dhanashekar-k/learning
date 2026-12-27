# 1579. Remove Max Number of Edges to Keep Graph Fully Traversable: solutions

[LeetCode 1579](https://leetcode.com/problems/remove-max-number-of-edges-to-keep-graph-fully-traversable/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** All subsets of kept edges.

**Complexity.** Time O(2^E · E), space O(n) [Certain].

```python
class Solution:
    def maxNumEdgesToRemove(self, n: int, edges: List[List[int]]) -> int:
        def connected(sub, allowed):
            parent = list(range(n + 1))

            def find(x):
                while parent[x] != x:
                    x = parent[x]
                return x

            comps = n
            for t, u, v in sub:
                if t in allowed:
                    a, b = find(u), find(v)
                    if a != b:
                        parent[a] = b
                        comps -= 1
            return comps == 1

        E, best = len(edges), None
        for mask in range(1 << E):
            sub = [edges[i] for i in range(E) if mask >> i & 1]
            if connected(sub, (1, 3)) and connected(sub, (2, 3)):
                if best is None or len(sub) < best:
                    best = len(sub)
        return -1 if best is None else E - best
```

## Approach 1: Two union-finds, shared edges first
**Idea.** Greedy spanning forests. Union-find is Day 25; spanning trees are Day 40.

**Why it works.** Each person needs exactly n − 1 useful edges; every useful type-3 edge reduces both needs at once, so taking them first never increases the total kept (an exchange argument as in Kruskal) [Certain].

**Complexity.** Time O(E log E + E α(n)), space O(n) [Certain].

```python
class Solution:
    def maxNumEdgesToRemove(self, n: int, edges: List[List[int]]) -> int:
        A = list(range(n + 1))
        B = list(range(n + 1))

        def find(p, x):
            while p[x] != x:
                p[x] = p[p[x]]
                x = p[x]
            return x

        used, ca, cb = 0, n, n
        for t, u, v in sorted(edges, key=lambda e: -e[0]):
            if t == 3:
                a, b = find(A, u), find(A, v)
                if a != b:
                    A[a] = b
                    B[find(B, u)] = find(B, v)
                    used += 1
                    ca -= 1
                    cb -= 1
            elif t == 1:
                a, b = find(A, u), find(A, v)
                if a != b:
                    A[a] = b
                    used += 1
                    ca -= 1
            else:
                a, b = find(B, u), find(B, v)
                if a != b:
                    B[a] = b
                    used += 1
                    cb -= 1
        return len(edges) - used if ca == 1 and cb == 1 else -1
```

## Interview choice
Approach 1 [Likely].
