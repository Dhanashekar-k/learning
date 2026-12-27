# 1012. Numbers With Repeated Digits: solutions

[LeetCode 1012](https://leetcode.com/problems/numbers-with-repeated-digits/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Check every number.

**Complexity.** Time O(n log n), space O(1) [Certain].

```python
class Solution:
    def numDupDigitsAtMostN(self, n: int) -> int:
        return sum(1 for i in range(1, n + 1) if len(set(str(i))) < len(str(i)))
```

## Approach 1: Complement count with permutations
**Idea.** Distinct-digit numbers below n + 1. Digit DP is taught on Day 44.

**Why it works.** Every distinct-digit number below n + 1 either has fewer digits (closed form) or first differs from n + 1 at some position with a smaller unused digit, after which the rest is a falling factorial [Certain].

**Complexity.** Time O(L · 10), space O(L) [Certain].

```python
class Solution:
    def numDupDigitsAtMostN(self, n: int) -> int:
        s = list(map(int, str(n + 1)))
        L = len(s)

        def perm(m, k):
            r = 1
            for i in range(k):
                r *= m - i
            return r

        distinct = sum(9 * perm(9, l - 1) for l in range(1, L))
        used = set()
        for i, d in enumerate(s):
            for x in range(1 if i == 0 else 0, d):
                if x not in used:
                    distinct += perm(9 - i, L - i - 1)
            if d in used:
                break
            used.add(d)
        return n - distinct
```

## Interview choice
Approach 1 [Likely].
