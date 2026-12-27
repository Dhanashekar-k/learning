# 902. Numbers At Most N Given Digit Set: solutions

[LeetCode 902](https://leetcode.com/problems/numbers-at-most-n-given-digit-set/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Enumerate candidates.

**Complexity.** Time O(|D|^L · L), space O(L) [Certain].

```python
from itertools import product

class Solution:
    def atMostNGivenDigitSet(self, digits: List[str], n: int) -> int:
        L = len(str(n))
        return sum(1 for l in range(1, L + 1) for p in product(digits, repeat=l) if int("".join(p)) <= n)
```

## Approach 1: Shorter lengths plus a tight walk
**Idea.** Count by length, then digit by digit. Digit DP is taught on Day 44.

**Why it works.** Numbers shorter than n are all smaller; among length-L numbers, the first position where a number differs from n decides the comparison, which the walk counts exactly once [Certain].

**Complexity.** Time O(L · |D|), space O(1) [Certain].

```python
class Solution:
    def atMostNGivenDigitSet(self, digits: List[str], n: int) -> int:
        s = str(n)
        L, k = len(s), len(digits)
        total = sum(k ** l for l in range(1, L))
        for i, ch in enumerate(s):
            total += sum(1 for d in digits if d < ch) * k ** (L - i - 1)
            if ch not in digits:
                return total
        return total + 1
```

## Interview choice
Approach 1 [Likely].
