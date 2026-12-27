# 1557. Minimum Number of Vertices to Reach All Nodes: solutions

[LeetCode 1557](https://leetcode.com/problems/minimum-number-of-vertices-to-reach-all-nodes/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Nodes may be returned in any order; the checker sorts them.

## Brute force
**Idea.** Subsets in increasing size; the first that reaches everything wins.

**Complexity.** Time O(2^n · (n + E)), space O(n + E) [Certain].

```python
from itertools import combinations

class Solution:
    def findSmallestSetOfVertices(self, n: int, edges: List[List[int]]) -> List[int]:
        adj = [[] for _ in range(n)]
        for a, b in edges:
            adj[a].append(b)
        for size in range(1, n + 1):
            for start in combinations(range(n), size):
                seen, stack = set(start), list(start)
                while stack:
                    x = stack.pop()
                    for y in adj[x]:
                        if y not in seen:
                            seen.add(y)
                            stack.append(y)
                if len(seen) == n:
                    return list(start)
        return []
```

## Approach 1: Nodes with in-degree 0
**Idea.** Return every node that is never an edge target. In-degrees are taught on Day 24.

**Why it works.** A node with no incoming edge is reachable only from itself, so it must be chosen. Every other node has a parent; following parents backwards must stop (no cycles) at an in-degree-0 node, which then reaches it [Certain].

**Complexity.** Time O(n + E), space O(n) [Certain].

```python
class Solution:
    def findSmallestSetOfVertices(self, n: int, edges: List[List[int]]) -> List[int]:
        has_in = [False] * n
        for _, b in edges:
            has_in[b] = True
        return [v for v in range(n) if not has_in[v]]
```

## Approach 2: Set difference
**Idea.** All nodes minus the set of edge targets.

**Why it works.** Same argument as Approach 1 [Certain].

**Complexity.** Time O(n + E), space O(n) [Certain].

```python
class Solution:
    def findSmallestSetOfVertices(self, n: int, edges: List[List[int]]) -> List[int]:
        return list(set(range(n)) - {b for _, b in edges})
```

## Interview choice
Approach 1 [Likely], with the two-line necessity and sufficiency argument.
