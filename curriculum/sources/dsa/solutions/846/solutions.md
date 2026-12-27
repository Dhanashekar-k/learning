# 846. Hand of Straights: solutions

[LeetCode 846](https://leetcode.com/problems/hand-of-straights/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Any remaining card may start a group; try them all with backtracking.

**Complexity.** Time exponential, space O(n) [Certain].

```python
from collections import Counter

class Solution:
    def isNStraightHand(self, hand: List[int], groupSize: int) -> bool:
        if len(hand) % groupSize:
            return False

        def go(cnt):
            if not +cnt:
                return True
            for x in list(+cnt):
                run = range(x, x + groupSize)
                if all(cnt[v] > 0 for v in run):
                    for v in run:
                        cnt[v] -= 1
                    ok = go(cnt)
                    for v in run:
                        cnt[v] += 1
                    if ok:
                        return True
            return False

        return go(Counter(hand))
```

## Approach 1: Smallest card starts its group
**Idea.** Sorted distinct values; each value's remaining copies start that many groups. Greedy is taught on Day 32.

**Why it works.** The smallest remaining value x cannot be the middle or end of a group (nothing smaller is left), so all c copies of x start groups x..x + groupSize − 1; removing them leaves an equivalent smaller problem [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
from collections import Counter

class Solution:
    def isNStraightHand(self, hand: List[int], groupSize: int) -> bool:
        if len(hand) % groupSize:
            return False
        cnt = Counter(hand)
        for x in sorted(cnt):
            c = cnt[x]
            if c == 0:
                continue
            for v in range(x, x + groupSize):
                if cnt[v] < c:
                    return False
                cnt[v] -= c
        return True
```

## Approach 2: Start from the beginning of each run
**Idea.** For each value whose predecessor is absent from the hand, it begins a run; walk forward from it, starting groups as above. Avoids sorting all keys.

**Why it works.** A value with no predecessor in the hand plays the role of "smallest remaining" for its run, and runs separated by a gap cannot share groups; within a run, walking forward keeps processing the smallest remaining value [Certain].

**Complexity.** Time O(n · groupSize) worst case with no sort, space O(n) [Certain].

```python
from collections import Counter

class Solution:
    def isNStraightHand(self, hand: List[int], groupSize: int) -> bool:
        if len(hand) % groupSize:
            return False
        cnt = Counter(hand)
        for start in list(cnt):
            if start - 1 in cnt:                 # key test: counts drop to 0 but keys stay
                continue
            x = start
            while x in cnt:
                c = cnt[x]
                if c:
                    for v in range(x, x + groupSize):
                        if cnt[v] < c:
                            return False
                        cnt[v] -= c
                x += 1
        return True
```

## Interview choice
Approach 1 [Likely]; the one-sentence argument about the smallest card is the whole proof.
