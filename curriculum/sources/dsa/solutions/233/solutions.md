# 233. Number of Digit One: solutions

[LeetCode 233](https://leetcode.com/problems/number-of-digit-one/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Count per number.

**Complexity.** Time O(n log n), space O(1) [Certain].

```python
class Solution:
    def countDigitOne(self, n: int) -> int:
        return sum(str(i).count("1") for i in range(n + 1))
```

## Approach 1: Per-position block counting
**Idea.** Full blocks plus a partial block. Digit counting is taught on Day 44.

**Why it works.** Numbers 0..n at position p cycle through digits in blocks of 10p; each complete block has p ones there, and the incomplete block contributes according to cur and low [Certain].

**Complexity.** Time O(log n), space O(1) [Certain].

```python
class Solution:
    def countDigitOne(self, n: int) -> int:
        count, p = 0, 1
        while p <= n:
            high, cur, low = n // (p * 10), n // p % 10, n % p
            if cur == 0:
                count += high * p
            elif cur == 1:
                count += high * p + low + 1
            else:
                count += (high + 1) * p
            p *= 10
        return count
```

## Approach 2: Digit DP with a tight flag
**Idea.** Count (numbers, ones) for each suffix under the tight bound. Taught on Day 44.

**Why it works.** Each state (position, tight) summarises all prefixes that share it; summing over the next digit adds that digit's ones times the number of completions [Certain].

**Complexity.** Time O(10 · log n), space O(log n) [Certain].

```python
from functools import lru_cache

class Solution:
    def countDigitOne(self, n: int) -> int:
        s = str(n)

        @lru_cache(maxsize=None)
        def go(i, tight):
            if i == len(s):
                return 1, 0
            lim = int(s[i]) if tight else 9
            nums = ones = 0
            for d in range(lim + 1):
                c, o = go(i + 1, tight and d == lim)
                nums += c
                ones += o + (c if d == 1 else 0)
            return nums, ones

        return go(0, True)[1]
```

## Interview choice
Approach 1 is shortest; Approach 2 generalises to other digit questions [Likely].
