# Divide two numbers without multiplication and division: solutions

[Divide Two Integers (LeetCode 29, Striver A2Z item)](https://leetcode.com/problems/divide-two-integers/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Repeated subtraction.

**Complexity.** Time O(|quotient|), space O(1) [Certain].

```python
class Solution:
    def divide(self, dividend: int, divisor: int) -> int:
        if dividend == -2 ** 31 and divisor == -1:
            return 2 ** 31 - 1
        neg = (dividend < 0) != (divisor < 0)
        a, b, q = abs(dividend), abs(divisor), 0
        while a >= b:
            a -= b
            q += 1
        return -q if neg else q
```

## Approach 1: Shift and subtract
**Idea.** Long division in base 2. Bits are taught on Day 36.

**Why it works.** Writing q in binary, q = Σ 2^s over its set bits; scanning s downward, divisor << s fits into the remainder exactly when bit s of q is 1 [Certain].

**Complexity.** Time O(32), space O(1) [Certain].

```python
class Solution:
    def divide(self, dividend: int, divisor: int) -> int:
        if dividend == -2 ** 31 and divisor == -1:
            return 2 ** 31 - 1
        neg = (dividend < 0) != (divisor < 0)
        a, b, q = abs(dividend), abs(divisor), 0
        for s in range(31, -1, -1):
            if (a >> s) >= b:
                a -= b << s
                q += 1 << s
        return -q if neg else q
```

## Interview choice
Approach 1 [Likely].
