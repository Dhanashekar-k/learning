# 901. Online Stock Span: solutions

[LeetCode 901](https://leetcode.com/problems/online-stock-span/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Keep every price; walk back from today while prices are at most today's.

**Complexity.** Time O(n) per call, space O(n) [Certain].

```python
class StockSpanner:
    def __init__(self):
        self.prices = []

    def next(self, price: int) -> int:
        self.prices.append(price)
        span = 0
        for p in reversed(self.prices):
            if p > price:
                break
            span += 1
        return span
```

## Approach 1: Monotonic stack of (price, span)
**Idea.** Each stack entry stands for its day and every day it absorbed; a new price absorbs entries with price at most its own. Taught on Day 9.

**Why it works.** Invariant: stack prices strictly decrease from bottom to top, and each entry's span counts exactly the consecutive days it covers. A new price p covers an entry's whole span exactly when that entry's price is at most p (every day inside the span was at most the entry's price); the first higher entry stops the span. Each day is pushed once and popped at most once [Certain].

**Complexity.** Time O(1) amortised per call, space O(n) [Certain].

```python
class StockSpanner:
    def __init__(self):
        self.st = []

    def next(self, price: int) -> int:
        span = 1
        while self.st and self.st[-1][0] <= price:
            span += self.st.pop()[1]
        self.st.append((price, span))
        return span
```

## Approach 2: Previous-greater index with jumps
**Idea.** Store all prices and, for each day, the index of the previous strictly greater day; to find today's, jump from yesterday along those links until a greater price appears. The span is today's index minus that index.

**Why it works.** If day j's price is at most today's, every day between day j's previous-greater day and day j is also at most today's, so jumping to `prev[j]` skips only days inside today's span [Certain].

**Complexity.** Time O(1) amortised per call (each link is jumped over at most once overall, as in the stack argument), space O(n) [Certain]. It keeps the full history, which helps if later queries need it.

```python
class StockSpanner:
    def __init__(self):
        self.prices = []
        self.prev = []

    def next(self, price: int) -> int:
        i = len(self.prices)
        j = i - 1
        while j >= 0 and self.prices[j] <= price:
            j = self.prev[j]
        self.prices.append(price)
        self.prev.append(j)
        return i - j
```

## Interview choice
Approach 1 [Likely]: it is the "previous greater element" stack, made online. State the amortised bound: every day is pushed once and popped at most once.
