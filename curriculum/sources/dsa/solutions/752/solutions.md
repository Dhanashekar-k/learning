# 752. Open the Lock: solutions

[LeetCode 752](https://leetcode.com/problems/open-the-lock/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Dijkstra with a heap over codes, as for any weighted graph.

**Complexity.** Time O(V log V), V = 10^4, space O(V) [Certain].

```python
import heapq

class Solution:
    def openLock(self, deadends: List[str], target: str) -> int:
        dead = set(deadends)
        if "0000" in dead:
            return -1
        dist = {"0000": 0}
        heap = [(0, "0000")]
        while heap:
            d, code = heapq.heappop(heap)
            if code == target:
                return d
            if d > dist[code]:
                continue
            for i in range(4):
                for step in (1, -1):
                    nxt = code[:i] + str((int(code[i]) + step) % 10) + code[i + 1:]
                    if nxt not in dead and d + 1 < dist.get(nxt, 1 << 30):
                        dist[nxt] = d + 1
                        heapq.heappush(heap, (d + 1, nxt))
        return -1
```

## Approach 1: BFS over codes
**Idea.** Level-by-level BFS from `"0000"` with dead ends treated as visited. Taught on Day 23.

**Why it works.** All moves cost 1, so BFS levels are exact distances; dead ends are never entered because they are marked from the start [Certain].

**Complexity.** Time O(10^4 · 8 · 4) (building each neighbour string costs 4), space O(10^4) [Certain].

```python
from collections import deque

class Solution:
    def openLock(self, deadends: List[str], target: str) -> int:
        seen = set(deadends)
        if "0000" in seen:
            return -1
        seen.add("0000")
        q, steps = deque(["0000"]), 0
        while q:
            for _ in range(len(q)):
                code = q.popleft()
                if code == target:
                    return steps
                for i in range(4):
                    d = int(code[i])
                    for nd in ((d + 1) % 10, (d - 1) % 10):
                        nxt = code[:i] + str(nd) + code[i + 1:]
                        if nxt not in seen:
                            seen.add(nxt)
                            q.append(nxt)
            steps += 1
        return -1
```

## Approach 2: Bidirectional BFS
**Idea.** Grow frontiers from both `"0000"` and the target, always expanding the smaller one; stop when they meet.

**Why it works.** The graph is undirected (every turn can be undone), so a shortest path is found when the two searches first share a code; the number of expansions so far is its length [Certain].

**Complexity.** Time O(10^4 · 8 · 4) and space O(10^4) in the worst case, the same as Approach 1; in practice it explores far fewer codes [Certain].

```python
class Solution:
    def openLock(self, deadends: List[str], target: str) -> int:
        dead = set(deadends)
        if "0000" in dead or target in dead:
            return -1
        if target == "0000":
            return 0
        front, back, seen, steps = {"0000"}, {target}, {"0000", target}, 0
        while front and back:
            if len(front) > len(back):
                front, back = back, front
            steps += 1
            nxt_front = set()
            for code in front:
                for i in range(4):
                    d = int(code[i])
                    for nd in ((d + 1) % 10, (d - 1) % 10):
                        nxt = code[:i] + str(nd) + code[i + 1:]
                        if nxt in back:
                            return steps
                        if nxt not in seen and nxt not in dead:
                            seen.add(nxt)
                            nxt_front.add(nxt)
            front = nxt_front
        return -1
```

## Interview choice
Approach 1 [Likely]; mention bidirectional BFS as the speed-up when the state space is large.
