# 1203. Sort Items by Groups Respecting Dependencies: solutions

[LeetCode 1203](https://leetcode.com/problems/sort-items-by-groups-respecting-dependencies/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Any valid order is accepted; the checker verifies dependencies and contiguity, and [] exactly when the brute force finds none.

## Brute force
**Idea.** All permutations.

**Complexity.** Time O(n! · n), space O(n) [Certain].

```python
from itertools import permutations

class Solution:
    def sortItems(self, n: int, m: int, group: List[int], beforeItems: List[List[int]]) -> List[int]:
        def ok(order):
            pos = {v: i for i, v in enumerate(order)}
            if any(pos[a] > pos[b] for b in range(n) for a in beforeItems[b]):
                return False
            seen, last = set(), None
            for v in order:
                g = group[v]
                if g == -1:
                    last = None
                    continue
                if g != last:
                    if g in seen:
                        return False
                    seen.add(g)
                last = g
            return True

        for p in permutations(range(n)):
            if ok(p):
                return list(p)
        return []
```

## Approach 1: Two-level topological sort
**Idea.** Sort groups, then items within groups. Topological order is Day 24; ordering with structure is Day 40.

**Why it works.** Contiguity forces groups to appear as blocks, so cross-group edges constrain the block order and inner edges the order within a block; Kahn's algorithm finds orders for both or reports a cycle [Certain].

**Complexity.** Time O(n + m + E), space O(n + m + E) [Certain].

```python
from collections import defaultdict, deque

class Solution:
    def sortItems(self, n: int, m: int, group: List[int], beforeItems: List[List[int]]) -> List[int]:
        group = group[:]
        for i in range(n):
            if group[i] == -1:
                group[i] = m
                m += 1

        def topo(nodes, edges):
            indeg = {u: 0 for u in nodes}
            adj = defaultdict(list)
            for a, b in edges:
                adj[a].append(b)
                indeg[b] += 1
            q = deque(u for u in nodes if indeg[u] == 0)
            out = []
            while q:
                u = q.popleft()
                out.append(u)
                for v in adj[u]:
                    indeg[v] -= 1
                    if indeg[v] == 0:
                        q.append(v)
            return out if len(out) == len(nodes) else None

        inner, cross = defaultdict(list), []
        for b in range(n):
            for a in beforeItems[b]:
                if group[a] == group[b]:
                    inner[group[b]].append((a, b))
                else:
                    cross.append((group[a], group[b]))
        gorder = topo(list(range(m)), cross)
        if gorder is None:
            return []
        members = defaultdict(list)
        for i in range(n):
            members[group[i]].append(i)
        out = []
        for g in gorder:
            o = topo(members[g], inner[g])
            if o is None:
                return []
            out.extend(o)
        return out
```

## Interview choice
Approach 1 [Likely].
