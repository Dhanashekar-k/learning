# 241. Different Ways to Add Parentheses: solutions

[LeetCode 241](https://leetcode.com/problems/different-ways-to-add-parentheses/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Results may be in any order; the checker sorts them.

## Brute force
**Idea.** Recursion over operator splits, no cache.

**Complexity.** Time O(Catalan(k) · k), space O(k) recursion [Certain].

```python
class Solution:
    def diffWaysToCompute(self, expression: str) -> List[int]:
        def ways(s):
            out = []
            for i, c in enumerate(s):
                if c in "+-*":
                    for x in ways(s[:i]):
                        for y in ways(s[i + 1:]):
                            out.append(x + y if c == "+" else x - y if c == "-" else x * y)
            return out or [int(s)]
        return ways(expression)
```

## Approach 1: Divide at each operator, memoised
**Idea.** Same recursion with a cache. Recursion is taught on Day 15.

**Why it works.** Every full parenthesisation has a last operator that splits the expression into two independently parenthesised parts, so the combination over all splits lists every value exactly once per tree [Certain].

**Complexity.** Time O(Catalan(k) · k), space O(n^2 + output) for the cache [Certain].

```python
from functools import lru_cache

class Solution:
    def diffWaysToCompute(self, expression: str) -> List[int]:
        @lru_cache(maxsize=None)
        def ways(s):
            out = []
            for i, c in enumerate(s):
                if c in "+-*":
                    for x in ways(s[:i]):
                        for y in ways(s[i + 1:]):
                            out.append(x + y if c == "+" else x - y if c == "-" else x * y)
            return tuple(out) if out else (int(s),)
        return list(ways(expression))
```

## Interview choice
Approach 1 [Likely].
