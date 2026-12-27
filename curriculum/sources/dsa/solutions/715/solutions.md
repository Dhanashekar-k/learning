# 715. Range Module: solutions

[LeetCode 715](https://leetcode.com/problems/range-module/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Set of unit cells.

**Complexity.** Time O(right − left) per call, space O(cells) [Certain].

```python
class RangeModule:
    def __init__(self):
        self.cells = set()

    def addRange(self, left: int, right: int) -> None:
        self.cells.update(range(left, right))

    def queryRange(self, left: int, right: int) -> bool:
        return all(x in self.cells for x in range(left, right))

    def removeRange(self, left: int, right: int) -> None:
        self.cells.difference_update(range(left, right))
```

## Approach 1: Sorted boundary list with parity
**Idea.** Alternating starts and ends, edited by bisect. Ordered structures from Day 38.

**Why it works.** The parity of the number of boundaries ≤ x tells whether x is covered; replacing the boundaries inside the updated range by the ones implied by parity at its two ends leaves a valid alternating list for the new coverage [Certain].

**Complexity.** Time O(log k + k) per update, O(log k) per query; space O(k) [Certain].

```python
from bisect import bisect_left, bisect_right

class RangeModule:
    def __init__(self):
        self.iv = []

    def addRange(self, left: int, right: int) -> None:
        i, j = bisect_left(self.iv, left), bisect_right(self.iv, right)
        new = []
        if i % 2 == 0:
            new.append(left)
        if j % 2 == 0:
            new.append(right)
        self.iv[i:j] = new

    def queryRange(self, left: int, right: int) -> bool:
        i, j = bisect_right(self.iv, left), bisect_left(self.iv, right)
        return i == j and i % 2 == 1

    def removeRange(self, left: int, right: int) -> None:
        i, j = bisect_left(self.iv, left), bisect_right(self.iv, right)
        new = []
        if i % 2 == 1:
            new.append(left)
        if j % 2 == 1:
            new.append(right)
        self.iv[i:j] = new
```

## Interview choice
Approach 1 [Likely].
