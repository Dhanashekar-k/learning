# 2353. Design a Food Rating System: solutions

[LeetCode 2353](https://leetcode.com/problems/design-a-food-rating-system/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Scan the cuisine's foods for each query.

**Complexity.** Time O(1) per change and O(n) per query, space O(n) [Certain].

```python
class FoodRatings:
    def __init__(self, foods: List[str], cuisines: List[str], ratings: List[int]):
        self.cuisine = dict(zip(foods, cuisines))
        self.rating = dict(zip(foods, ratings))

    def changeRating(self, food: str, newRating: int) -> None:
        self.rating[food] = newRating

    def highestRated(self, cuisine: str) -> str:
        return min((f for f, c in self.cuisine.items() if c == cuisine), key=lambda f: (-self.rating[f], f))
```

## Approach 1: One lazy heap per cuisine
**Idea.** Heap of (−rating, name) per cuisine; skip stale entries on query. Heaps are taught on Day 18.

**Why it works.** The heap order (−rating, name) is exactly the required order. Every food's current entry is present, so after discarding entries whose rating no longer matches, the top is the correct answer; each entry is discarded at most once [Certain].

**Complexity.** Time O(log n) amortised per call, space O(foods + changes) [Certain].

```python
import heapq
from collections import defaultdict

class FoodRatings:
    def __init__(self, foods: List[str], cuisines: List[str], ratings: List[int]):
        self.cuisine = {}
        self.rating = {}
        self.heaps = defaultdict(list)
        for f, c, r in zip(foods, cuisines, ratings):
            self.cuisine[f] = c
            self.rating[f] = r
            self.heaps[c].append((-r, f))
        for h in self.heaps.values():
            heapq.heapify(h)

    def changeRating(self, food: str, newRating: int) -> None:
        self.rating[food] = newRating
        heapq.heappush(self.heaps[self.cuisine[food]], (-newRating, food))

    def highestRated(self, cuisine: str) -> str:
        h = self.heaps[cuisine]
        while -h[0][0] != self.rating[h[0][1]]:
            heapq.heappop(h)
        return h[0][1]
```

## Interview choice
Approach 1 [Likely].
