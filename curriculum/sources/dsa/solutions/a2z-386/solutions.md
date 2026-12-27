# Sum of First N Numbers: solutions

[Sum of First N Numbers (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/recursively-sum-n-numbers/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Recursion.

**Complexity.** Time O(n), space O(n) stack [Certain].

```python
import sys

class Solution:
    def sumOfNaturals(self, n: int) -> int:
        sys.setrecursionlimit(max(1000, n + 50))
        return 0 if n == 0 else n + self.sumOfNaturals(n - 1)
```

## Approach 1: Closed form
**Idea.** Pair the ends.

**Why it works.** Writing the sum forwards and backwards gives n columns each summing to n + 1, so twice the sum is n(n + 1) [Certain].

**Complexity.** Time O(1), space O(1) [Certain].

```python
class Solution:
    def sumOfNaturals(self, n: int) -> int:
        return n * (n + 1) // 2
```

## Interview choice
Write the recursion if asked to practise recursion, then give the formula [Likely].
