# Pascal's Triangle I: solutions

[Pascal's Triangle (LeetCode 118, Striver A2Z item)](https://leetcode.com/problems/pascals-triangle/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Factorial formula per entry.

**Complexity.** Time O(numRows^3), space O(numRows^2) [Certain].

```python
from math import factorial

class Solution:
    def generate(self, numRows: int) -> List[List[int]]:
        return [[factorial(r) // (factorial(c) * factorial(r - c)) for c in range(r + 1)] for r in range(numRows)]
```

## Approach 1: Each row from the previous row
**Idea.** Pairwise sums.

**Why it works.** Pascal's rule C(r, c) = C(r − 1, c − 1) + C(r − 1, c) holds for 0 < c < r, and the ends are 1 [Certain].

**Complexity.** Time O(numRows^2), space O(numRows^2) for the output [Certain].

```python
class Solution:
    def generate(self, numRows: int) -> List[List[int]]:
        rows = [[1]]
        for _ in range(numRows - 1):
            prev = rows[-1]
            rows.append([1] + [prev[i] + prev[i + 1] for i in range(len(prev) - 1)] + [1])
        return rows
```

## Interview choice
Approach 1 [Likely].
