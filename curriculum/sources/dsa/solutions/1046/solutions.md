# 1046. Last Stone Weight: solutions

[LeetCode 1046](https://leetcode.com/problems/last-stone-weight/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Sort every round.

**Complexity.** Time O(n^2 log n), space O(n) [Certain].

```python
class Solution:
    def lastStoneWeight(self, stones: List[int]) -> int:
        s = list(stones)
        while len(s) > 1:
            s.sort()
            y, x = s.pop(), s.pop()
            if y > x:
                s.append(y - x)
        return s[0] if s else 0
```

## Approach 1: Max-heap by negation
**Idea.** Pop the two heaviest, push back the difference. Taught on Day 18.

**Why it works.** The heap always holds exactly the current stones, so each round smashes the two heaviest as required [Certain].

**Complexity.** Time O(n log n) (each round removes at least one stone), space O(n) [Certain].

```python
import heapq

class Solution:
    def lastStoneWeight(self, stones: List[int]) -> int:
        heap = [-s for s in stones]
        heapq.heapify(heap)
        while len(heap) > 1:
            y = -heapq.heappop(heap)
            x = -heapq.heappop(heap)
            if y > x:
                heapq.heappush(heap, x - y)
        return -heap[0] if heap else 0
```

## Approach 2: Counting by weight
**Idea.** Count stones per weight (at most 1000) and walk a pointer down from the heaviest weight. Pairs of equal stones cancel; a single heaviest stone is smashed with the next heaviest, and the difference goes into a lower bucket.

**Why it works.** At weight w with count c: c // 2 equal pairs destroy each other, leaving c mod 2. If one remains, the next heaviest stone y < w is found by moving down; the result w − y is smaller than w, so it lands in a bucket the pointer has not passed (it is below w). Each move either lowers the pointer or removes a stone [Certain].

**Complexity.** Time O(n · W) in the worst case, with W = 1000 (each round lowers the pointer, but the search for the next heaviest stone can rescan an empty stretch more than once), space O(W) [Certain]. A counting-sort view of the same simulation; it wins only when n is large and W small.

```python
class Solution:
    def lastStoneWeight(self, stones: List[int]) -> int:
        cnt = [0] * (max(stones) + 1)
        for s in stones:
            cnt[s] += 1
        w = len(cnt) - 1
        while w > 0:
            cnt[w] %= 2
            if cnt[w] == 0:
                w -= 1
                continue
            y = w - 1
            while y > 0 and cnt[y] == 0:
                y -= 1
            if y == 0:
                return w
            cnt[w] -= 1
            cnt[y] -= 1
            cnt[w - y] += 1
            w = max(y, w - y)
        return 0
```

## Interview choice
Approach 1 [Likely]; mention negation as Python's max-heap idiom.
