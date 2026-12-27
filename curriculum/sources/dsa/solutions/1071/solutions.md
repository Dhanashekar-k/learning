# 1071. Greatest Common Divisor of Strings: solutions

[LeetCode 1071](https://leetcode.com/problems/greatest-common-divisor-of-strings/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Try every prefix length.

**Complexity.** Time O(min · (n + m)), space O(n + m) [Certain].

```python
class Solution:
    def gcdOfStrings(self, str1: str, str2: str) -> str:
        for L in range(min(len(str1), len(str2)), 0, -1):
            x = str1[:L]
            if len(str1) % L == 0 and len(str2) % L == 0 and x * (len(str1) // L) == str1 and x * (len(str2) // L) == str2:
                return x
        return ""
```

## Approach 1: Concatenation test and gcd of lengths
**Idea.** Commuting words share a root. gcd is taught on Day 36.

**Why it works.** Two words commute under concatenation exactly when they are powers of the same word (Lyndon-Schützenberger); then any common divisor's length divides both lengths, so the longest has length gcd(n, m) [Certain].

**Complexity.** Time O(n + m), space O(n + m) [Certain].

```python
from math import gcd

class Solution:
    def gcdOfStrings(self, str1: str, str2: str) -> str:
        if str1 + str2 != str2 + str1:
            return ""
        return str1[:gcd(len(str1), len(str2))]
```

## Interview choice
Approach 1 [Likely].
