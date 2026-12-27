# Minimum Bit Flips to Convert Number: solutions

[Minimum Bit Flips to Convert Number (LeetCode 2220, Striver A2Z item)](https://leetcode.com/problems/minimum-bit-flips-to-convert-number/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Padded binary strings.

**Complexity.** Time O(log max), space O(log max) [Certain].

```python
class Solution:
    def minBitFlips(self, start: int, goal: int) -> int:
        a, b = bin(start)[2:], bin(goal)[2:]
        L = max(len(a), len(b))
        return sum(x != y for x, y in zip(a.zfill(L), b.zfill(L)))
```

## Approach 1: XOR and popcount
**Idea.** Differences are the XOR's set bits. Taught on Day 36.

**Why it works.** Bit i of start ^ goal is 1 exactly when the bits differ, and each differing bit needs one flip [Certain].

**Complexity.** Time O(1) for 32-bit values, space O(1) [Certain].

```python
class Solution:
    def minBitFlips(self, start: int, goal: int) -> int:
        return (start ^ goal).bit_count()
```

## Approach 2: Kernighan's loop
**Idea.** Clear the lowest set bit until zero. Taught on Day 36.

**Why it works.** x & (x − 1) removes exactly the lowest set bit, so the loop runs once per set bit [Certain].

**Complexity.** Time O(set bits), space O(1) [Certain].

```python
class Solution:
    def minBitFlips(self, start: int, goal: int) -> int:
        x, c = start ^ goal, 0
        while x:
            x &= x - 1
            c += 1
        return c
```

## Interview choice
Approach 1, and explain Approach 2 if asked how popcount works [Likely].
