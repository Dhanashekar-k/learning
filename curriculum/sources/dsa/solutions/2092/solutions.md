# 2092. Find All People With Secret: solutions

[LeetCode 2092](https://leetcode.com/problems/find-all-people-with-secret/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

People may be returned in any order; the checker sorts them.

## Brute force
**Idea.** Spread the secret within each time group until stable.

**Complexity.** Time O(Σ group size^2), space O(n) [Certain].

```python
from itertools import groupby

class Solution:
    def findAllPeople(self, n: int, meetings: List[List[int]], firstPerson: int) -> List[int]:
        know = {0, firstPerson}
        for _, grp in groupby(sorted(meetings, key=lambda m: m[2]), key=lambda m: m[2]):
            grp = list(grp)
            changed = True
            while changed:
                changed = False
                for x, y, _ in grp:
                    if (x in know) != (y in know):
                        know.update((x, y))
                        changed = True
        return list(know)
```

## Approach 1: Union-find per time group with resets
**Idea.** Union each group's pairs, keep only what connects to 0. Union-find is taught on Day 25.

**Why it works.** Invariant: before each group, the set of person 0 is exactly the people who know. Within the group, a person learns exactly when connected to a knower through the group's meetings, i.e. joins 0's set after the unions. Resetting the others restores singletons, so links from this time cannot carry the secret at a later time [Certain].

**Complexity.** Time O(M log M + M α(n)), space O(n) [Certain].

```python
from itertools import groupby

class Solution:
    def findAllPeople(self, n: int, meetings: List[List[int]], firstPerson: int) -> List[int]:
        parent = list(range(n))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        parent[find(firstPerson)] = find(0)
        for _, grp in groupby(sorted(meetings, key=lambda m: m[2]), key=lambda m: m[2]):
            people = []
            for x, y, _ in grp:
                rx, ry = find(x), find(y)
                if rx != ry:
                    if ry == find(0):
                        rx, ry = ry, rx
                    parent[ry] = rx
                people += (x, y)
            root0 = find(0)
            for p in people:
                if find(p) != root0:
                    parent[p] = p
        root0 = find(0)
        return [p for p in range(n) if find(p) == root0]
```

## Approach 2: BFS per time group from the knowers in it
**Idea.** Build the group's graph and BFS from members who already know.

**Why it works.** People reached in the group's graph from a knower are exactly those who learn at that time [Certain].

**Complexity.** Time O(M log M + n + M), space O(n + M) [Certain].

```python
from collections import defaultdict, deque
from itertools import groupby

class Solution:
    def findAllPeople(self, n: int, meetings: List[List[int]], firstPerson: int) -> List[int]:
        know = [False] * n
        know[0] = know[firstPerson] = True
        for _, grp in groupby(sorted(meetings, key=lambda m: m[2]), key=lambda m: m[2]):
            adj = defaultdict(list)
            for x, y, _ in grp:
                adj[x].append(y)
                adj[y].append(x)
            q = deque(p for p in adj if know[p])
            while q:
                u = q.popleft()
                for v in adj[u]:
                    if not know[v]:
                        know[v] = True
                        q.append(v)
        return [p for p in range(n) if know[p]]
```

## Interview choice
Approach 2 is easier to get right [Likely]; Approach 1 shows the union-find reset trick.
