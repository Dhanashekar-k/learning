# 2286. Booking Concert Tickets in Groups: solutions

[LeetCode 2286](https://leetcode.com/problems/booking-concert-tickets-in-groups/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Used-seat counts with linear scans.

**Complexity.** Time O(n) per call, space O(n) [Certain].

```python
class BookMyShow:
    def __init__(self, n: int, m: int):
        self.m = m
        self.used = [0] * n

    def gather(self, k: int, maxRow: int) -> List[int]:
        for r in range(maxRow + 1):
            if self.m - self.used[r] >= k:
                c = self.used[r]
                self.used[r] += k
                return [r, c]
        return []

    def scatter(self, k: int, maxRow: int) -> bool:
        if sum(self.m - self.used[r] for r in range(maxRow + 1)) < k:
            return False
        for r in range(maxRow + 1):
            take = min(self.m - self.used[r], k)
            self.used[r] += take
            k -= take
            if not k:
                break
        return True
```

## Approach 1: Segment tree with max and sum
**Idea.** Descend on max for gather, prefix sum for scatter. Segment trees are taught on Day 41.

**Why it works.** The leftmost leaf with free ≥ k is found by always going left when the left child's max suffices; scatter's pointer only moves forward past full rows, so its total work is O((n + calls) log n) [Certain].

**Complexity.** Time O(log n) per gather, amortised O(log n) per scatter; space O(n) [Certain].

```python
class BookMyShow:
    def __init__(self, n: int, m: int):
        self.m = m
        size = 1
        while size < n:
            size *= 2
        self.size = size
        self.mx = [0] * (2 * size)
        self.sm = [0] * (2 * size)
        for i in range(n):
            self.mx[size + i] = self.sm[size + i] = m
        for i in range(size - 1, 0, -1):
            self.mx[i] = max(self.mx[2 * i], self.mx[2 * i + 1])
            self.sm[i] = self.sm[2 * i] + self.sm[2 * i + 1]
        self.first = 0

    def _set(self, row, v):
        p = self.size + row
        self.mx[p] = self.sm[p] = v
        p //= 2
        while p:
            self.mx[p] = max(self.mx[2 * p], self.mx[2 * p + 1])
            self.sm[p] = self.sm[2 * p] + self.sm[2 * p + 1]
            p //= 2

    def _sum(self, r):
        lo, hi, s = self.size, self.size + r + 1, 0
        while lo < hi:
            if lo & 1:
                s += self.sm[lo]
                lo += 1
            if hi & 1:
                hi -= 1
                s += self.sm[hi]
            lo //= 2
            hi //= 2
        return s

    def gather(self, k: int, maxRow: int) -> List[int]:
        if self.mx[1] < k:
            return []
        p = 1
        while p < self.size:
            p = 2 * p if self.mx[2 * p] >= k else 2 * p + 1
        row = p - self.size
        if row > maxRow:
            return []
        free = self.sm[p]
        self._set(row, free - k)
        return [row, self.m - free]

    def scatter(self, k: int, maxRow: int) -> bool:
        if self._sum(maxRow) < k:
            return False
        while k:
            r = self.first
            free = self.sm[self.size + r]
            take = min(free, k)
            self._set(r, free - take)
            k -= take
            if free - take == 0:
                self.first += 1
        return True
```

## Interview choice
Approach 1 [Likely].
