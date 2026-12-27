# 678. Valid Parenthesis String: solutions

[LeetCode 678](https://leetcode.com/problems/valid-parenthesis-string/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every meaning for every star, checked for balance.

**Complexity.** Time O(3^k · n), space O(n) [Certain].

```python
from itertools import product

class Solution:
    def checkValidString(self, s: str) -> bool:
        stars = [i for i, c in enumerate(s) if c == "*"]
        for choice in product(["(", ")", ""], repeat=len(stars)):
            chars = list(s)
            for i, c in zip(stars, choice):
                chars[i] = c
            bal = 0
            for c in chars:
                bal += 1 if c == "(" else -1 if c == ")" else 0
                if bal < 0:
                    break
            else:
                if bal == 0:
                    return True
        return False
```

## Approach 1: Range of possible open counts
**Idea.** Keep the minimum and maximum open count over all star choices. Greedy is taught on Day 32.

**Why it works.** Invariant: the set of open counts reachable without ever going negative is exactly the integers in [lo, hi]. Each step shifts the range by −1, 0 or +1 per character type, and a star's three options fill the widened range without gaps; dropping negative counts is the clamp. The string is valid exactly when 0 is reachable at the end [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def checkValidString(self, s: str) -> bool:
        lo = hi = 0
        for c in s:
            if c == "(":
                lo += 1
                hi += 1
            elif c == ")":
                lo -= 1
                hi -= 1
            else:
                lo -= 1
                hi += 1
            if hi < 0:
                return False
            if lo < 0:
                lo = 0
        return lo == 0
```

## Approach 2: Memoised search on (index, open count)
**Idea.** Try the three meanings of a star with a cache. Memoised search is taught on Day 33.

**Why it works.** Whether the rest can be completed depends only on the position and the open count [Certain].

**Complexity.** Time O(n^2), space O(n^2) [Certain].

```python
from functools import cache

class Solution:
    def checkValidString(self, s: str) -> bool:
        @cache
        def go(i, open_):
            if open_ < 0:
                return False
            if i == len(s):
                return open_ == 0
            c = s[i]
            if c == "(":
                return go(i + 1, open_ + 1)
            if c == ")":
                return go(i + 1, open_ - 1)
            return go(i + 1, open_ + 1) or go(i + 1, open_ - 1) or go(i + 1, open_)
        return go(0, 0)
```

## Approach 3: Two stacks of indices
**Idea.** Push indices of "(" and "*"; match each ")" with a "(" first, else a star; at the end match remaining "(" with stars that come after them. Stacks are taught on Day 8.

**Why it works.** Using a real "(" for a ")" is never worse than using a star, since stars are more flexible. At the end, each leftover "(" needs a later star; matching from the top of both stacks pairs the latest "(" with the latest star, which is the best possible pairing [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def checkValidString(self, s: str) -> bool:
        opens, stars = [], []
        for i, c in enumerate(s):
            if c == "(":
                opens.append(i)
            elif c == "*":
                stars.append(i)
            elif opens:
                opens.pop()
            elif stars:
                stars.pop()
            else:
                return False
        while opens and stars:
            if opens.pop() > stars.pop():
                return False
        return not opens
```

## Interview choice
Approach 1 [Likely]; explain why the reachable counts form a range.
