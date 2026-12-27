# 787. Cheapest Flights Within K Stops: solutions

[LeetCode 787](https://leetcode.com/problems/cheapest-flights-within-k-stops/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** DFS over all routes with at most k + 1 flights.

**Complexity.** Time exponential in k (up to O(E^(k+1)) routes), space O(k) [Certain].

```python
class Solution:
    def findCheapestPrice(self, n: int, flights: List[List[int]], src: int, dst: int, k: int) -> int:
        adj = [[] for _ in range(n)]
        for u, v, w in flights:
            adj[u].append((v, w))
        best = float("inf")

        def go(u, cost, used):
            nonlocal best
            if u == dst:
                best = min(best, cost)
                return
            if used == k + 1:
                return
            for v, w in adj[u]:
                go(v, cost + w, used + 1)

        go(src, 0, 0)
        return best if best < float("inf") else -1
```

## Approach 1: Bellman-Ford limited to k + 1 rounds
**Idea.** Each round allows one more flight, relaxing from the previous round's prices. Taught on Day 25.

**Why it works.** By induction on i: after round i, `price[v]` is the cheapest cost using at most i flights, because any such route is a route with at most i − 1 flights plus one flight, and relaxing from the previous copy considers exactly those [Certain].

**Complexity.** Time O(k·E), space O(n) [Certain].

```python
class Solution:
    def findCheapestPrice(self, n: int, flights: List[List[int]], src: int, dst: int, k: int) -> int:
        INF = float("inf")
        price = [INF] * n
        price[src] = 0
        for _ in range(k + 1):
            nxt = price[:]
            for u, v, w in flights:
                if price[u] + w < nxt[v]:
                    nxt[v] = price[u] + w
            price = nxt
        return price[dst] if price[dst] < INF else -1
```

## Approach 2: Dijkstra over (city, flights used) states
**Idea.** Push `(cost, city, flights)`; a state may be expanded if it uses fewer flights than any cheaper state already expanded at that city. Heaps are taught on Day 18.

**Why it works.** States are popped in cost order, so the first pop of dst is cheapest among routes within the limit. A city reached again at higher cost is still useful only with fewer flights, which the `fewest` table allows [Certain].

**Complexity.** Time O(k·E·log(k·E)) worst case, space O(k·n) [Certain].

```python
import heapq

class Solution:
    def findCheapestPrice(self, n: int, flights: List[List[int]], src: int, dst: int, k: int) -> int:
        adj = [[] for _ in range(n)]
        for u, v, w in flights:
            adj[u].append((v, w))
        fewest = [float("inf")] * n
        heap = [(0, src, 0)]
        while heap:
            cost, u, used = heapq.heappop(heap)
            if u == dst:
                return cost
            if used >= fewest[u] or used > k:
                continue
            fewest[u] = used
            for v, w in adj[u]:
                heapq.heappush(heap, (cost + w, v, used + 1))
        return -1
```

## Interview choice
Approach 1 [Likely]; it is short and its invariant is easy to state. Explain why plain Dijkstra fails first.
