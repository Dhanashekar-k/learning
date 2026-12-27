# 2001. Number of Pairs of Interchangeable Rectangles: solutions

[LeetCode 2001](https://leetcode.com/problems/number-of-pairs-of-interchangeable-rectangles/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every pair, compared by cross-multiplication.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def interchangeableRectangles(self, rectangles: List[List[int]]) -> int:
        n = len(rectangles)
        return sum(1 for i in range(n) for j in range(i + 1, n)
                   if rectangles[i][0] * rectangles[j][1] == rectangles[j][0] * rectangles[i][1])
```

## Approach 1: Count reduced ratios
**Idea.** Reduce each ratio by the gcd and count equal keys. Hash counting is taught on Day 3, gcd on Day 36.

**Why it works.** Two fractions are equal exactly when their reduced forms are equal, so the key is exact. Adding the current count before incrementing counts each unordered pair once, at its later member [Certain].

**Complexity.** Time O(n log V), space O(n) [Certain].

```python
from math import gcd

class Solution:
    def interchangeableRectangles(self, rectangles: List[List[int]]) -> int:
        count, total = {}, 0
        for w, h in rectangles:
            g = gcd(w, h)
            key = (w // g, h // g)
            c = count.get(key, 0)
            total += c
            count[key] = c + 1
        return total
```

## Interview choice
Approach 1 [Likely]; say why float division is unsafe.
