# 2192. All Ancestors of a Node in a Directed Acyclic Graph: solutions

[LeetCode 2192](https://leetcode.com/problems/all-ancestors-of-a-node-in-a-directed-acyclic-graph/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Propagate ancestor sets along every edge until stable.

**Complexity.** Time O(n · E · n) worst case, space O(n^2) [Certain].

```python
class Solution:
    def getAncestors(self, n: int, edges: List[List[int]]) -> List[List[int]]:
        anc = [set() for _ in range(n)]
        changed = True
        while changed:
            changed = False
            for u, v in edges:
                new = anc[u] | {u}
                if not new <= anc[v]:
                    anc[v] |= new
                    changed = True
        return [sorted(s) for s in anc]
```

## Approach 1: DFS from each source, in increasing order
**Idea.** Every node reached from s gets s appended; increasing s keeps lists sorted. Taught on Day 24.

**Why it works.** s is an ancestor of v exactly when v is reachable from s. Processing s in increasing order appends to each list in increasing order, and a fresh visited set per source visits each reachable node once [Certain].

**Complexity.** Time O(n·(n + E)), space O(n + E) besides the output [Certain].

```python
class Solution:
    def getAncestors(self, n: int, edges: List[List[int]]) -> List[List[int]]:
        adj = [[] for _ in range(n)]
        for u, v in edges:
            adj[u].append(v)
        ans = [[] for _ in range(n)]
        for s in range(n):
            seen = [False] * n
            seen[s] = True
            stack = [s]
            while stack:
                x = stack.pop()
                for y in adj[x]:
                    if not seen[y]:
                        seen[y] = True
                        ans[y].append(s)
                        stack.append(y)
        return ans
```

## Approach 2: Topological order with bitset ancestor sets
**Idea.** Process nodes in topological order; a node's ancestor set is the union of each parent's set plus the parent, stored as a Python integer bitmask. Topological sort is taught on Day 24, bit tricks on Day 36.

**Why it works.** In topological order every parent is finished before its child, so each parent's set is complete when it is merged; the union over parents of (parent's ancestors ∪ {parent}) is exactly the child's ancestors [Certain].

**Complexity.** Time O(E · n/64 + n^2) word operations (the n^2 is decoding the output), space O(n^2) bits [Certain].

```python
from collections import deque

class Solution:
    def getAncestors(self, n: int, edges: List[List[int]]) -> List[List[int]]:
        adj = [[] for _ in range(n)]
        indeg = [0] * n
        for u, v in edges:
            adj[u].append(v)
            indeg[v] += 1
        mask = [0] * n
        q = deque(i for i in range(n) if indeg[i] == 0)
        while q:
            u = q.popleft()
            for v in adj[u]:
                mask[v] |= mask[u] | (1 << u)
                indeg[v] -= 1
                if indeg[v] == 0:
                    q.append(v)
        return [[i for i in range(n) if m >> i & 1] for m in mask]
```

## Approach 3: Reverse traversal from each node, then sort
**Idea.** Reverse every edge; the nodes reachable from v in the reversed graph are v's ancestors.

**Why it works.** A path u → … → v in the graph is a path v → … → u in the reversed graph [Certain].

**Complexity.** Time O(n·(n + E) + n^2 log n) because of the sorts, space O(n + E) besides the output [Certain].

```python
class Solution:
    def getAncestors(self, n: int, edges: List[List[int]]) -> List[List[int]]:
        radj = [[] for _ in range(n)]
        for u, v in edges:
            radj[v].append(u)
        ans = []
        for v in range(n):
            seen, stack = {v}, [v]
            while stack:
                x = stack.pop()
                for y in radj[x]:
                    if y not in seen:
                        seen.add(y)
                        stack.append(y)
            seen.discard(v)
            ans.append(sorted(seen))
        return ans
```

## Interview choice
Approach 1 [Likely]: it is the simplest code and the sorted order falls out for free. Approach 3 is the first idea most people have; mention the sort it needs.
