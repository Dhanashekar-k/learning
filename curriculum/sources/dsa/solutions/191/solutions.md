# 191. Number of 1 Bits: solutions

[LeetCode 191](https://leetcode.com/problems/number-of-1-bits/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Count "1" characters in the binary string.

**Complexity.** Time O(31), space O(31) [Certain].

```python
class Solution:
    def hammingWeight(self, n: int) -> int:
        return bin(n).count("1")
```

## Approach 1: Kernighan's trick
**Idea.** Clear the lowest set bit until nothing is left. Bit tricks are taught on Day 36.

**Why it works.** n − 1 flips the lowest set bit and every zero below it; AND-ing with n clears exactly that bit and leaves the rest unchanged [Certain].

**Complexity.** Time O(set bits), space O(1) [Certain].

```python
class Solution:
    def hammingWeight(self, n: int) -> int:
        count = 0
        while n:
            n &= n - 1
            count += 1
        return count
```

## Approach 2: Shift and test each bit
**Idea.** Look at the low bit and shift right, 31 times at most.

**Why it works.** Each shift exposes the next bit as the lowest [Certain].

**Complexity.** Time O(31), space O(1) [Certain].

```python
class Solution:
    def hammingWeight(self, n: int) -> int:
        count = 0
        while n:
            count += n & 1
            n >>= 1
        return count
```

## Interview choice
Approach 1 [Likely]; mention `int.bit_count()` (Python 3.10+) as the library answer.
