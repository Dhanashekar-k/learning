# 307. Range Sum Query - Mutable: solutions

[LeetCode 307](https://leetcode.com/problems/range-sum-query-mutable/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Plain list; sum the slice per query.

**Complexity.** Time O(1) per update and O(n) per query, space O(n) [Certain].

```python
class NumArray:
    def __init__(self, nums: List[int]):
        self.a = list(nums)

    def update(self, index: int, val: int) -> None:
        self.a[index] = val

    def sumRange(self, left: int, right: int) -> int:
        return sum(self.a[left:right + 1])
```

## Approach 1: Fenwick tree
**Idea.** Prefix sums over power-of-two blocks. Taught on Day 41.

**Why it works.** Index i covers (i − lowbit(i), i]; stripping lowbits from i partitions [1, i] into disjoint covered blocks, and the indices reached by adding lowbits from i are exactly the blocks containing i [Certain].

**Complexity.** Time O(n) to build and O(log n) per update or query, space O(n) [Certain].

```python
class NumArray:
    def __init__(self, nums: List[int]):
        self.n = len(nums)
        self.a = list(nums)
        self.t = [0] + list(nums)
        for i in range(1, self.n + 1):
            j = i + (i & -i)
            if j <= self.n:
                self.t[j] += self.t[i]

    def _prefix(self, i):
        s = 0
        while i > 0:
            s += self.t[i]
            i -= i & -i
        return s

    def update(self, index: int, val: int) -> None:
        d = val - self.a[index]
        self.a[index] = val
        i = index + 1
        while i <= self.n:
            self.t[i] += d
            i += i & -i

    def sumRange(self, left: int, right: int) -> int:
        return self._prefix(right + 1) - self._prefix(left)
```

## Approach 2: Iterative segment tree
**Idea.** Leaves at positions n..2n − 1, each internal node the sum of its two children; queries climb from both ends. Segment trees are taught on Day 41.

**Why it works.** Node i covers the union of its children's ranges; for [l, r) the loop adds every node whose range lies entirely inside the query at the boundary, climbing one level each step, so each element is counted once [Certain].

**Complexity.** Time O(n) to build and O(log n) per update or query, space O(n) [Certain].

```python
class NumArray:
    def __init__(self, nums: List[int]):
        self.n = n = len(nums)
        self.t = [0] * n + list(nums)
        for i in range(n - 1, 0, -1):
            self.t[i] = self.t[2 * i] + self.t[2 * i + 1]

    def update(self, index: int, val: int) -> None:
        i = index + self.n
        self.t[i] = val
        while i > 1:
            i //= 2
            self.t[i] = self.t[2 * i] + self.t[2 * i + 1]

    def sumRange(self, left: int, right: int) -> int:
        s = 0
        l, r = left + self.n, right + self.n + 1
        while l < r:
            if l & 1:
                s += self.t[l]
                l += 1
            if r & 1:
                r -= 1
                s += self.t[r]
            l //= 2
            r //= 2
        return s
```

## Interview choice
Approach 1 [Likely]: shortest correct code; Approach 2 when the operation is not invertible (max, min).
