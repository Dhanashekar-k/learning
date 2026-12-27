# 2013. Detect Squares: solutions

[LeetCode 2013](https://leetcode.com/problems/detect-squares/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every stored point as the diagonal; count the other two corners by scanning.

**Complexity.** Time O(N^2) per query, space O(N) [Certain].

```python
class DetectSquares:
    def __init__(self):
        self.pts = []

    def add(self, point: List[int]) -> None:
        self.pts.append(tuple(point))

    def count(self, point: List[int]) -> int:
        x, y = point
        total = 0
        for px, py in self.pts:
            if abs(px - x) == abs(py - y) and px != x:
                total += self.pts.count((x, py)) * self.pts.count((px, y))
        return total
```

## Approach 1: Counter, iterate over distinct diagonal points
**Idea.** Count points by coordinates; each distinct diagonal point contributes a product of three counts. Counting is taught on Day 3.

**Why it works.** An axis-aligned square with the query as a corner is fixed by its opposite corner, which must be at equal non-zero horizontal and vertical distance; the number of ways to pick the three stored corners is the product of their multiplicities [Certain].

**Complexity.** Time O(D) per query for D distinct points, O(1) per add; space O(D) [Certain].

```python
from collections import Counter

class DetectSquares:
    def __init__(self):
        self.cnt = Counter()

    def add(self, point: List[int]) -> None:
        self.cnt[tuple(point)] += 1

    def count(self, point: List[int]) -> int:
        x, y = point
        total = 0
        for (px, py), c in self.cnt.items():
            if px != x and abs(px - x) == abs(py - y):
                total += c * self.cnt[(x, py)] * self.cnt[(px, y)]
        return total
```

## Approach 2: Index by x, look up the two squares per vertical neighbour
**Idea.** For each stored point on the query's vertical line (same x, different y), the side d = |py − y| gives two possible squares (to the left and to the right); look up their corners in the counter.

**Why it works.** Every square with corner q has exactly one other corner on q's vertical line; enumerating those corners and both horizontal directions covers each square once [Certain].

**Complexity.** Time O(points sharing the query's x) per query, space O(D) [Certain]. Often much faster than Approach 1.

```python
from collections import Counter, defaultdict

class DetectSquares:
    def __init__(self):
        self.cnt = Counter()
        self.by_x = defaultdict(Counter)

    def add(self, point: List[int]) -> None:
        x, y = point
        self.cnt[(x, y)] += 1
        self.by_x[x][y] += 1

    def count(self, point: List[int]) -> int:
        x, y = point
        total = 0
        for py, c in self.by_x[x].items():
            d = py - y
            if d == 0:
                continue
            for px in (x - d, x + d):
                total += c * self.cnt[(px, y)] * self.cnt[(px, py)]
        return total
```

## Interview choice
Approach 1 [Likely]; mention Approach 2 if asked to speed up queries.
