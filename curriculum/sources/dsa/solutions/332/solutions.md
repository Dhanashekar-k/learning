# 332. Reconstruct Itinerary: solutions

[LeetCode 332](https://leetcode.com/problems/reconstruct-itinerary/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Backtracking DFS over tickets in sorted order.

**Complexity.** Time exponential in the worst case, space O(E) [Certain].

```python
class Solution:
    def findItinerary(self, tickets: List[List[str]]) -> List[str]:
        order = sorted(range(len(tickets)), key=lambda i: tickets[i][1])
        used = [False] * len(tickets)
        route = ["JFK"]

        def dfs():
            if len(route) == len(tickets) + 1:
                return True
            last_tried = None
            for i in order:
                if used[i] or tickets[i][0] != route[-1] or tickets[i][1] == last_tried:
                    continue
                last_tried = tickets[i][1]
                used[i] = True
                route.append(tickets[i][1])
                if dfs():
                    return True
                route.pop()
                used[i] = False
            return False

        dfs()
        return route
```

## Approach 1: Hierholzer's algorithm, smallest edge first
**Idea.** Walk smallest-first and emit airports in post-order. Eulerian paths are covered with the graph-structure material.

**Why it works.** An airport is emitted only when all its tickets are used, so the emitted sequence reversed is a valid Eulerian path. Taking the smallest edge first means any detour that must be finished later (a dead end) is emitted first and so lands at the end of the reversed route, which leaves the lexicographically smallest possible prefix [Likely]; the checker confirms the result against exhaustive backtracking on random valid inputs [Certain].

**Complexity.** Time O(E log E), space O(E) [Certain].

```python
from collections import defaultdict

class Solution:
    def findItinerary(self, tickets: List[List[str]]) -> List[str]:
        adj = defaultdict(list)
        for a, b in sorted(tickets, reverse=True):
            adj[a].append(b)
        route, stack = [], ["JFK"]
        while stack:
            top = stack[-1]
            if adj[top]:
                stack.append(adj[top].pop())
            else:
                route.append(stack.pop())
        return route[::-1]
```

## Interview choice
Approach 1 [Likely]; mention that the post-order trick is what removes backtracking.
