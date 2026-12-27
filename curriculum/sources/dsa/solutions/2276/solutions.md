# 2276. Count Integers in Intervals: solutions

[LeetCode 2276](https://leetcode.com/problems/count-integers-in-intervals/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** A set of every covered integer.

**Complexity.** Time O(right − left) per add and O(1) per count, space O(covered) [Certain].

```python
class CountIntervals:
    def __init__(self):
        self.cells = set()

    def add(self, left: int, right: int) -> None:
        self.cells.update(range(left, right + 1))

    def count(self) -> int:
        return len(self.cells)
```

## Approach 1: Sorted disjoint intervals with a running total
**Idea.** Merge each new interval with the stored ones it overlaps. Interval merging is taught on Day 13.

**Why it works.** Invariant: stored intervals are disjoint and sorted, and total is the sum of their lengths. The stored intervals meeting [l, r] are contiguous (from the first ending at or after l to the last starting at or before r); replacing them with their union keeps the invariant and changes total by exactly the newly covered integers [Certain].

**Complexity.** Time amortised O(log n + k) per add (plus O(n) list shifting in the worst case) and O(1) per count, space O(n) intervals [Certain].

```python
from bisect import bisect_left, bisect_right

class CountIntervals:
    def __init__(self):
        self.starts = []
        self.ends = []
        self.total = 0

    def add(self, left: int, right: int) -> None:
        i = bisect_left(self.ends, left)
        j = bisect_right(self.starts, right)
        if i < j:
            left = min(left, self.starts[i])
            right = max(right, self.ends[j - 1])
            for k in range(i, j):
                self.total -= self.ends[k] - self.starts[k] + 1
            del self.starts[i:j]
            del self.ends[i:j]
        self.starts.insert(i, left)
        self.ends.insert(i, right)
        self.total += right - left + 1

    def count(self) -> int:
        return self.total
```

## Approach 2: Dynamic segment tree with "fully covered" nodes
**Idea.** Create nodes only where an add reaches; a node that becomes fully covered stores its whole length and is never split again. Segment trees are taught on Day 41.

**Why it works.** Coverage only grows, so a fully covered node needs no children; each node's count is its length if covered, else the sum of its children's counts [Certain].

**Complexity.** Time O(log R) amortised per add with R = 10^9 and O(1) per count, space proportional to the created nodes [Likely].

```python
class CountIntervals:
    def __init__(self):
        self.lc = [0]
        self.rc = [0]
        self.cnt = [0]
        self._new()                              # node 1 is the root over [1, 10^9]

    def _new(self):
        self.lc.append(0)
        self.rc.append(0)
        self.cnt.append(0)
        return len(self.cnt) - 1

    def add(self, left: int, right: int) -> None:
        stack = [(1, 1, 10 ** 9, False)]
        while stack:
            node, lo, hi, done = stack.pop()
            if done:
                self.cnt[node] = self.cnt[self.lc[node]] + self.cnt[self.rc[node]]
                continue
            if self.cnt[node] == hi - lo + 1 or right < lo or hi < left:
                continue
            if left <= lo and hi <= right:
                self.cnt[node] = hi - lo + 1
                continue
            if not self.lc[node]:
                self.lc[node] = self._new()
                self.rc[node] = self._new()
            mid = (lo + hi) // 2
            stack.append((node, lo, hi, True))
            stack.append((self.lc[node], lo, mid, False))
            stack.append((self.rc[node], mid + 1, hi, False))

    def count(self) -> int:
        return self.cnt[1]
```

## Interview choice
Approach 1 [Likely]; the amortised argument (each interval is merged away once) is what to explain.
