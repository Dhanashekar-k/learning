# Check if the Number is Armstrong: solutions

[Armstrong Number (LeetCode 1134, Striver A2Z item)](https://leetcode.com/problems/armstrong-number/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** String digits.

**Complexity.** Time O(k), space O(k) [Certain].

```python
class Solution:
    def isArmstrong(self, n: int) -> bool:
        s = str(n)
        return sum(int(d) ** len(s) for d in s) == n
```

## Approach 1: Arithmetic digits
**Idea.** Count digits, then peel them with divmod. Digit arithmetic is taught with the Day 36 number theory.

**Why it works.** divmod by 10 visits each decimal digit once, so the sum is exactly Σ d^k [Certain].

**Complexity.** Time O(k), space O(1) [Certain].

```python
class Solution:
    def isArmstrong(self, n: int) -> bool:
        k, x = 0, n
        while x:
            x //= 10
            k += 1
        total, x = 0, n
        while x:
            x, d = divmod(x, 10)
            total += d ** k
        return total == n
```

## Interview choice
Either [Likely]; say which one avoids strings if asked.
