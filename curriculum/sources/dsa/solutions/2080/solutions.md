# 2080. Range Frequency Queries: solutions

[LeetCode 2080](https://leetcode.com/problems/range-frequency-queries/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Count the slice per query.

**Complexity.** Time O(n) per query, space O(n) [Certain].

```python
class RangeFreqQuery:
    def __init__(self, arr: List[int]):
        self.arr = arr

    def query(self, left: int, right: int, value: int) -> int:
        return self.arr[left:right + 1].count(value)
```

## Approach 1: Sorted positions per value with bisect
**Idea.** Two binary searches over the value's positions. Hashing is taught on Day 3, binary search on Day 10.

**Why it works.** pos[v] is sorted; bisect_left(pos[v], left) counts positions < left and bisect_right(pos[v], right) counts positions ≤ right, so the difference counts positions in [left, right] [Certain].

**Complexity.** Time O(n) to build and O(log n) per query, space O(n) [Certain].

```python
from bisect import bisect_left, bisect_right
from collections import defaultdict

class RangeFreqQuery:
    def __init__(self, arr: List[int]):
        self.pos = defaultdict(list)
        for i, v in enumerate(arr):
            self.pos[v].append(i)

    def query(self, left: int, right: int, value: int) -> int:
        p = self.pos.get(value)
        if not p:
            return 0
        return bisect_right(p, right) - bisect_left(p, left)
```

## Interview choice
Approach 1 [Likely].
