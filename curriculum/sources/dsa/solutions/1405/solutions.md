# 1405. Longest Happy String: solutions

[LeetCode 1405](https://leetcode.com/problems/longest-happy-string/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Several answers can be correct; the checker accepts any string that respects the counts, has no triple, and has the maximum length found by the exact search.

## Brute force
**Idea.** Memoised exact search over (remaining counts, last letter, its run length).

**Complexity.** Time O(a·b·c) states × 3 choices (each state builds a string, so O(a + b + c) extra per state), space likewise [Certain].

```python
from functools import lru_cache

class Solution:
    def longestDiverseString(self, a: int, b: int, c: int) -> str:
        @lru_cache(maxsize=None)
        def best(na, nb, nc, last, run):
            out = ""
            for ch, rest in (("a", (na - 1, nb, nc)), ("b", (na, nb - 1, nc)), ("c", (na, nb, nc - 1))):
                if min(rest) < 0:
                    continue
                r = run + 1 if ch == last else 1
                if r == 3:
                    continue
                cand = ch + best(*rest, ch, r)
                if len(cand) > len(out):
                    out = cand
            return out

        return best(a, b, c, "", 0)
```

## Approach 1: Greedy with a max-heap
**Idea.** Always place the letter with the most remaining copies unless it would make a triple; then place the runner-up. Heaps are taught on Day 18.

**Why it works.** Spending the largest pile first keeps it from being stranded later without separators; if the largest pile is blocked, placing the runner-up is the only way to continue and unblocks the largest pile. The greedy stops only when the largest pile is blocked and no other letter remains, at which point no longer string exists [Likely] (standard exchange argument; the checker confirms maximality against the exact search on random inputs) [Certain].

**Complexity.** Time O(a + b + c) (heap of at most 3), space O(a + b + c) for the output [Certain].

```python
import heapq

class Solution:
    def longestDiverseString(self, a: int, b: int, c: int) -> str:
        heap = [(-n, ch) for n, ch in ((a, "a"), (b, "b"), (c, "c")) if n]
        heapq.heapify(heap)
        out = []
        while heap:
            n1, c1 = heapq.heappop(heap)
            if len(out) >= 2 and out[-1] == out[-2] == c1:
                if not heap:
                    break
                n2, c2 = heapq.heappop(heap)
                out.append(c2)
                if n2 + 1:
                    heapq.heappush(heap, (n2 + 1, c2))
                heapq.heappush(heap, (n1, c1))
            else:
                out.append(c1)
                if n1 + 1:
                    heapq.heappush(heap, (n1 + 1, c1))
        return "".join(out)
```

## Approach 2: Recursive chunks
**Idea.** Order the counts so x ≥ y ≥ z. If y = 0, return up to two copies of x's letter. Otherwise place up to two of x's letter, then one of y's letter if x still has more left than y (otherwise none, so the piles balance), and recurse on the new counts.

**Why it works.** Each chunk uses the largest pile as fast as the rule allows and spends a separator only when the largest pile still dominates, which is the same policy as the greedy, applied in blocks [Likely]; the checker confirms it against the exact search [Certain].

**Complexity.** Time O(a + b + c) (each call places at least one letter), space O(a + b + c) [Certain].

```python
class Solution:
    def longestDiverseString(self, a: int, b: int, c: int) -> str:
        def build(x, cx, y, cy, z, cz):
            if x < y:
                return build(y, cy, x, cx, z, cz)
            if y < z:
                return build(x, cx, z, cz, y, cy)
            if y == 0:
                return cx * min(2, x)
            use_x = min(2, x)
            use_y = 1 if x - use_x >= y else 0
            return cx * use_x + cy * use_y + build(x - use_x, cx, y - use_y, cy, z, cz)

        return build(a, "a", b, "b", c, "c")
```

## Interview choice
Approach 1 [Likely]; state the rule "largest pile first, runner-up when blocked" and why stopping is forced.
