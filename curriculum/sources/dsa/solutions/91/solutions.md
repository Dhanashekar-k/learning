# 91. Decode Ways: solutions

[LeetCode 91](https://leetcode.com/problems/decode-ways/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Take a valid one-digit or two-digit piece and recurse.

**Complexity.** Time O(φ^n), space O(n) recursion [Certain].

```python
class Solution:
    def numDecodings(self, s: str) -> int:
        def ways(i):
            if i == len(s):
                return 1
            if s[i] == "0":
                return 0
            total = ways(i + 1)
            if i + 1 < len(s) and 10 <= int(s[i:i + 2]) <= 26:
                total += ways(i + 2)
            return total
        return ways(0)
```

## Approach 1: Two-variable DP over prefixes
**Idea.** Decodings of a prefix from the last one-digit and two-digit pieces. Taught on Day 29.

**Why it works.** A decoding of s[:i + 1] ends with the one-digit piece s[i] (valid when it is not "0") after a decoding of s[:i], or with the two-digit piece s[i − 1..i] (valid for 10–26) after a decoding of s[:i − 1]; these sets are disjoint [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def numDecodings(self, s: str) -> int:
        prev, cur = 1, (1 if s[0] != "0" else 0)
        for i in range(1, len(s)):
            nxt = cur if s[i] != "0" else 0
            if "10" <= s[i - 1:i + 1] <= "26":
                nxt += prev
            prev, cur = cur, nxt
        return cur
```

## Approach 2: Memoised recursion
**Idea.** The brute force with a cache on the position.

**Why it works.** ways(i) depends only on i; n + 1 states [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
from functools import cache

class Solution:
    def numDecodings(self, s: str) -> int:
        @cache
        def ways(i):
            if i == len(s):
                return 1
            if s[i] == "0":
                return 0
            total = ways(i + 1)
            if i + 1 < len(s) and 10 <= int(s[i:i + 2]) <= 26:
                total += ways(i + 2)
            return total
        return ways(0)
```

## Interview choice
Approach 1 [Likely]; walk through the zero cases out loud before coding.
