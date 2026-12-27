# 1514. Path with Maximum Probability: solutions

[LeetCode 1514](https://leetcode.com/problems/path-with-maximum-probability/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Bellman-Ford relaxation with products, n − 1 rounds.

**Complexity.** Time O(n·E), space O(n) [Certain].

```python
class Solution:
    def maxProbability(self, n: int, edges: List[List[int]], succProb: List[float], start_node: int, end_node: int) -> float:
        best = [0.0] * n
        best[start_node] = 1.0
        for _ in range(n - 1):
            changed = False
            for (a, b), p in zip(edges, succProb):
                if best[a] * p > best[b]:
                    best[b] = best[a] * p
                    changed = True
                if best[b] * p > best[a]:
                    best[a] = best[b] * p
                    changed = True
            if not changed:
                break
        return best[end_node]
```

## Approach 1: Dijkstra with a max-heap
**Idea.** Pop the node with the largest probability so far; it is final. Taught on Day 25.

**Why it works.** All edge factors are in [0, 1], so extending a path never raises its value. When u is popped with value P, any other path to u leaves the settled set through some unsettled node with value at most P and can only shrink from there [Certain].

**Complexity.** Time O((n + E) log n), space O(n + E) [Certain].

```python
import heapq

class Solution:
    def maxProbability(self, n: int, edges: List[List[int]], succProb: List[float], start_node: int, end_node: int) -> float:
        adj = [[] for _ in range(n)]
        for (a, b), p in zip(edges, succProb):
            if p > 0:
                adj[a].append((b, p))
                adj[b].append((a, p))
        best = [0.0] * n
        best[start_node] = 1.0
        heap = [(-1.0, start_node)]
        while heap:
            neg, u = heapq.heappop(heap)
            if -neg < best[u]:
                continue
            if u == end_node:
                return -neg
            for v, p in adj[u]:
                cand = -neg * p
                if cand > best[v]:
                    best[v] = cand
                    heapq.heappush(heap, (-cand, v))
        return 0.0
```

## Approach 2: Standard Dijkstra on −log probabilities
**Idea.** Maximising a product of p equals minimising the sum of −log p, which is non-negative; run ordinary shortest-path Dijkstra and convert back with exp. Edges with p = 0 are dropped.

**Why it works.** log is increasing, so the order of path values is preserved, and the weights −log p ≥ 0 meet Dijkstra's requirement [Certain]. The answer is recovered with rounding error around 10^−15 relative [Likely].

**Complexity.** Time O((n + E) log n), space O(n + E) [Certain].

```python
import heapq, math

class Solution:
    def maxProbability(self, n: int, edges: List[List[int]], succProb: List[float], start_node: int, end_node: int) -> float:
        adj = [[] for _ in range(n)]
        for (a, b), p in zip(edges, succProb):
            if p > 0:
                w = -math.log(p)
                adj[a].append((b, w))
                adj[b].append((a, w))
        dist = [math.inf] * n
        dist[start_node] = 0.0
        heap = [(0.0, start_node)]
        while heap:
            d, u = heapq.heappop(heap)
            if d > dist[u]:
                continue
            if u == end_node:
                return math.exp(-d)
            for v, w in adj[u]:
                if d + w < dist[v]:
                    dist[v] = d + w
                    heapq.heappush(heap, (d + w, v))
        return 0.0
```

## Interview choice
Approach 1 [Likely]; state the monotonicity argument, since Dijkstra on products needs it, and mention Approach 2 as the reduction to the textbook version.
