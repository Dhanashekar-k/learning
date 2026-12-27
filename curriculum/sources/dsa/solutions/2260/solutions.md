# 2260. Minimum Consecutive Cards to Pick Up: solutions

[LeetCode 2260](https://leetcode.com/problems/minimum-consecutive-cards-to-pick-up/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Check every pair of equal cards and keep the shortest span.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def minimumCardPickup(self, cards: List[int]) -> int:
        n = len(cards)
        best = n + 1
        for i in range(n):
            for j in range(i + 1, n):
                if cards[i] == cards[j]:
                    best = min(best, j - i + 1)
                    break
        return -1 if best == n + 1 else best
```

## Approach 1: Last-seen index map
**Idea.** Remember the latest index of each value; each repeat gives a candidate length. Taught on Day 3.

**Why it works.** The shortest stretch containing a pair has a pair at its two ends (otherwise it could be trimmed), and those two copies have no copy of the same value between them, so the earlier one is the most recent copy before the later one. The map supplies exactly that index [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def minimumCardPickup(self, cards: List[int]) -> int:
        last = {}
        best = len(cards) + 1
        for j, v in enumerate(cards):
            if v in last:
                best = min(best, j - last[v] + 1)
            last[v] = j
        return -1 if best == len(cards) + 1 else best
```

## Approach 2: Sliding window of distinct cards
**Idea.** Keep a window with all-distinct cards; when the new card is already inside, the window plus the new card contains a pair. Record its length after shrinking until the duplicate's earlier copy is at the left edge. Windows are taught on Day 5.

**Why it works.** When card v enters and the window holds v at position i, the window from i to j is the shortest stretch ending at j with a pair; shrinking past i restores distinctness for later steps [Certain].

**Complexity.** Time O(n), space O(n) [Certain]. Same result as Approach 1 with more code; shown because the "repeat inside a window" view is the cold-set skill being tested.

```python
class Solution:
    def minimumCardPickup(self, cards: List[int]) -> int:
        window = set()
        l = 0
        best = len(cards) + 1
        for j, v in enumerate(cards):
            while v in window:
                if cards[l] == v:
                    best = min(best, j - l + 1)
                window.remove(cards[l])
                l += 1
            window.add(v)
        return -1 if best == len(cards) + 1 else best
```

## Interview choice
Approach 1 [Likely]: one pass, and the trimming argument ("the optimal stretch has the pair at its ends") is the one-sentence proof.
