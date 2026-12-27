# 352. Data Stream as Disjoint Intervals: solutions

[LeetCode 352](https://leetcode.com/problems/data-stream-as-disjoint-intervals/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Set of values, sorted on each query.

**Complexity.** Time O(k log k) per getIntervals, space O(k) [Certain].

```python
class SummaryRanges:
    def __init__(self):
        self.vals = set()

    def addNum(self, value: int) -> None:
        self.vals.add(value)

    def getIntervals(self) -> List[List[int]]:
        out = []
        for v in sorted(self.vals):
            if out and out[-1][1] + 1 == v:
                out[-1][1] = v
            else:
                out.append([v, v])
        return out
```

## Approach 1: Sorted interval lists with binary search
**Idea.** Find the neighbours with bisect. Ordered structures are taught on Day 38.

**Why it works.** Intervals are disjoint and non-adjacent, so v interacts only with the last interval starting at or before v and the next one; the four cases keep the invariant [Certain].

**Complexity.** Time O(log k + k) per add (list shift), O(k) per get; space O(k) [Certain].

```python
from bisect import bisect_right

class SummaryRanges:
    def __init__(self):
        self.starts, self.ends = [], []

    def addNum(self, value: int) -> None:
        S, E = self.starts, self.ends
        i = bisect_right(S, value) - 1
        if i >= 0 and E[i] >= value:
            return
        left = i >= 0 and E[i] + 1 == value
        right = i + 1 < len(S) and S[i + 1] == value + 1
        if left and right:
            E[i] = E[i + 1]
            del S[i + 1]
            del E[i + 1]
        elif left:
            E[i] = value
        elif right:
            S[i + 1] = value
        else:
            S.insert(i + 1, value)
            E.insert(i + 1, value)

    def getIntervals(self) -> List[List[int]]:
        return [[a, b] for a, b in zip(self.starts, self.ends)]
```

## Interview choice
Approach 1 [Likely].
