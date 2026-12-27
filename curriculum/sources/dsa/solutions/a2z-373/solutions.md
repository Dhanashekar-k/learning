# LCM of two numbers: solutions

[LCM of two numbers (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/lcm-of-two-numbers/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Step through multiples of the larger number.

**Complexity.** Time O(min(a, b)), space O(1) [Certain].

```python
class Solution:
    def lcm(self, a: int, b: int) -> int:
        big, small = max(a, b), min(a, b)
        m = big
        while m % small:
            m += big
        return m
```

## Approach 1: Via the gcd
**Idea.** a · b = gcd · lcm. Taught on Day 36.

**Why it works.** For each prime, the exponents in gcd and lcm are the min and max of those in a and b, which add up to the exponent in a · b [Certain].

**Complexity.** Time O(log min(a, b)), space O(1) [Certain].

```python
class Solution:
    def lcm(self, a: int, b: int) -> int:
        x, y = a, b
        while y:
            x, y = y, x % y
        return a // x * b
```

## Interview choice
Approach 1 [Likely].
