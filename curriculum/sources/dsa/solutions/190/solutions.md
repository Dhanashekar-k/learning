# 190. Reverse Bits: solutions

[LeetCode 190](https://leetcode.com/problems/reverse-bits/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

LeetCode's Python 3 signature is `reverseBits(self, n: int) -> int` [Likely].

## Brute force
**Idea.** Through a zero-padded binary string.

**Complexity.** Time O(32), space O(32) [Certain].

```python
class Solution:
    def reverseBits(self, n: int) -> int:
        return int(format(n, "032b")[::-1], 2)
```

## Approach 1: Shift one bit at a time
**Idea.** Move n's lowest bit onto the result 32 times. Bit manipulation is taught on Day 36.

**Why it works.** Invariant: after k steps, bit j of res (0 ≤ j < k) is bit k − 1 − j of the original n; after 32 steps that is the full reversal [Certain].

**Complexity.** Time O(32), space O(1) [Certain].

```python
class Solution:
    def reverseBits(self, n: int) -> int:
        res = 0
        for _ in range(32):
            res = (res << 1) | (n & 1)
            n >>= 1
        return res
```

## Approach 2: Swap halves, quarters, … with masks
**Idea.** Swap the 16-bit halves, then 8-bit blocks within each half, then 4, 2 and 1.

**Why it works.** Each step reverses the order of blocks at one level; after all five levels every bit has moved to its mirrored position (index i becomes 31 − i, built from the five bits of i flipped one at a time) [Certain].

**Complexity.** Time O(5) mask steps, space O(1) [Certain].

```python
class Solution:
    def reverseBits(self, n: int) -> int:
        n = ((n >> 16) | (n << 16)) & 0xFFFFFFFF
        n = ((n & 0xFF00FF00) >> 8) | ((n & 0x00FF00FF) << 8)
        n = ((n & 0xF0F0F0F0) >> 4) | ((n & 0x0F0F0F0F) << 4)
        n = ((n & 0xCCCCCCCC) >> 2) | ((n & 0x33333333) << 2)
        n = ((n & 0xAAAAAAAA) >> 1) | ((n & 0x55555555) << 1)
        return n
```

## Interview choice
Approach 1 [Likely]; for "called many times", mention Approach 2 or a 256-entry byte table.
