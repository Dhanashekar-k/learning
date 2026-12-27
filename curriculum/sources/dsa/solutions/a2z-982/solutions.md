# Count and say: solutions

[Count and Say (LeetCode 38, Striver A2Z item)](https://leetcode.com/problems/count-and-say/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Recursion with concatenation.

**Complexity.** Time O(Σ L_k) plus copying, space O(n) stack [Certain].

```python
class Solution:
    def countAndSay(self, n: int) -> str:
        if n == 1:
            return "1"
        prev = self.countAndSay(n - 1)
        res, i = "", 0
        while i < len(prev):
            j = i
            while j < len(prev) and prev[j] == prev[i]:
                j += 1
            res += str(j - i) + prev[i]
            i = j
        return res
```

## Approach 1: Iterative run-length with groupby
**Idea.** itertools.groupby gives the maximal runs.

**Why it works.** groupby yields consecutive equal elements as one group, which is exactly a run [Certain].

**Complexity.** Time O(Σ L_k), space O(L_n) [Certain].

```python
from itertools import groupby

class Solution:
    def countAndSay(self, n: int) -> str:
        term = "1"
        for _ in range(n - 1):
            term = "".join(str(len(list(g))) + d for d, g in groupby(term))
        return term
```

## Interview choice
Approach 1 [Likely]; write the run loop by hand if groupby is unfamiliar to the interviewer.
