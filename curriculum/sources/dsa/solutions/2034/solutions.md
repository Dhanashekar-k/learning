# 2034. Stock Price Fluctuation: solutions

[LeetCode 2034](https://leetcode.com/problems/stock-price-fluctuation/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** A dict; scan for max and min.

**Complexity.** Time O(1) per update and current, O(n) per maximum or minimum; space O(n) [Certain].

```python
class StockPrice:
    def __init__(self):
        self.prices = {}
        self.latest = 0

    def update(self, timestamp: int, price: int) -> None:
        self.prices[timestamp] = price
        self.latest = max(self.latest, timestamp)

    def current(self) -> int:
        return self.prices[self.latest]

    def maximum(self) -> int:
        return max(self.prices.values())

    def minimum(self) -> int:
        return min(self.prices.values())
```

## Approach 1: Dict plus two lazy heaps
**Idea.** Push every update to a max-heap and a min-heap; discard stale tops on query. Lazy deletion is taught with heaps on Day 18 and used in sweeps on Day 38.

**Why it works.** Every live (timestamp, price) pair is in both heaps. A heap entry is live exactly when the dict still maps its timestamp to its price, so popping non-live tops leaves a live extreme on top. Each pushed entry is popped at most once, so the cost is amortised O(log n) [Certain].

**Complexity.** Time O(log n) amortised per call, space O(number of updates) [Certain].

```python
import heapq

class StockPrice:
    def __init__(self):
        self.prices = {}
        self.latest = 0
        self.maxh = []
        self.minh = []

    def update(self, timestamp: int, price: int) -> None:
        self.prices[timestamp] = price
        if timestamp > self.latest:
            self.latest = timestamp
        heapq.heappush(self.maxh, (-price, timestamp))
        heapq.heappush(self.minh, (price, timestamp))

    def current(self) -> int:
        return self.prices[self.latest]

    def maximum(self) -> int:
        while self.prices[self.maxh[0][1]] != -self.maxh[0][0]:
            heapq.heappop(self.maxh)
        return -self.maxh[0][0]

    def minimum(self) -> int:
        while self.prices[self.minh[0][1]] != self.minh[0][0]:
            heapq.heappop(self.minh)
        return self.minh[0][0]
```

## Interview choice
Approach 1 [Likely]; mention a sorted container (balanced tree) as the alternative where available.
