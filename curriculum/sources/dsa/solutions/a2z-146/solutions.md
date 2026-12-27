# XOR of numbers in a given range: solutions

[Find XOR of numbers from L to R (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/find-xor-of-numbers-from-l-to-r/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** XOR the range.

**Complexity.** Time O(r − l), space O(1) [Certain].

```python
class Solution:
    def findXOR(self, l: int, r: int) -> int:
        x = 0
        for v in range(l, r + 1):
            x ^= v
        return x
```

## Approach 1: Prefix XOR with the period-4 pattern
**Idea.** f(n) in O(1). Taught on Day 36.

**Why it works.** Each block 4k, 4k + 1, 4k + 2, 4k + 3 XORs to 0, so f(n) depends only on the last partial block, giving n, 1, n + 1, 0 [Certain].

**Complexity.** Time O(1), space O(1) [Certain].

```python
class Solution:
    def findXOR(self, l: int, r: int) -> int:
        def f(n):
            return (n, 1, n + 1, 0)[n % 4]
        return f(r) ^ f(l - 1)
```

## Interview choice
Approach 1 [Likely].
