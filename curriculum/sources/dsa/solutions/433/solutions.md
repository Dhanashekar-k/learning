# 433. Minimum Genetic Mutation: solutions

[LeetCode 433](https://leetcode.com/problems/minimum-genetic-mutation/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** DFS over simple paths.

**Complexity.** Time exponential in the bank size, space O(b) [Certain].

```python
class Solution:
    def minMutation(self, startGene: str, endGene: str, bank: List[str]) -> int:
        def diff1(a, b):
            return sum(x != y for x, y in zip(a, b)) == 1

        best = [float("inf")]
        used = set()

        def go(g, steps):
            if g == endGene:
                best[0] = min(best[0], steps)
                return
            for w in bank:
                if w not in used and diff1(g, w):
                    used.add(w)
                    go(w, steps + 1)
                    used.discard(w)

        go(startGene, 0)
        return -1 if best[0] == float("inf") else best[0]
```

## Approach 1: BFS over one-letter mutations
**Idea.** Shortest path with unit steps. BFS shortest paths are taught on Day 23.

**Why it works.** BFS visits genes in order of distance, so the first time endGene is dequeued its distance is minimal [Certain].

**Complexity.** Time O(b · L · 4), space O(b) [Certain].

```python
from collections import deque

class Solution:
    def minMutation(self, startGene: str, endGene: str, bank: List[str]) -> int:
        valid = set(bank)
        q, seen = deque([(startGene, 0)]), {startGene}
        while q:
            g, d = q.popleft()
            if g == endGene:
                return d
            for i in range(len(g)):
                for ch in "ACGT":
                    if ch != g[i]:
                        nxt = g[:i] + ch + g[i + 1:]
                        if nxt in valid and nxt not in seen:
                            seen.add(nxt)
                            q.append((nxt, d + 1))
        return -1
```

## Interview choice
Approach 1 [Likely].
