# 371. Sum of Two Integers: solutions

[LeetCode 371](https://leetcode.com/problems/sum-of-two-integers/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** A 32-bit ripple-carry adder, one bit at a time.

**Complexity.** Time O(32), space O(1) [Certain].

```python
class Solution:
    def getSum(self, a: int, b: int) -> int:
        a &= 0xFFFFFFFF
        b &= 0xFFFFFFFF
        res = carry = 0
        for i in range(32):
            x, y = (a >> i) & 1, (b >> i) & 1
            s = x ^ y ^ carry
            carry = (x & y) | (x & carry) | (y & carry)
            res |= s << i
        return res if res < 0x80000000 else ~(res ^ 0xFFFFFFFF)
```

## Approach 1: XOR for sums, AND-shift for carries
**Idea.** Repeat "sum without carry, carry shifted left" until the carry is zero. Bit tricks are taught on Day 36.

**Why it works.** For any a and b, a + b = (a ^ b) + ((a & b) << 1), since XOR adds each position without carry and AND marks the positions that carry. Modulo 2^32 the carry shifts left each round and vanishes after at most 32 rounds. The final 32-bit pattern is the two's-complement sum, and `~(a ^ M)` sets the infinite high bits for negatives [Certain].

**Complexity.** Time O(32), space O(1) [Certain].

```python
class Solution:
    def getSum(self, a: int, b: int) -> int:
        M = 0xFFFFFFFF
        a &= M
        b &= M
        while b:
            a, b = (a ^ b) & M, ((a & b) << 1) & M
        return a if a < 0x80000000 else ~(a ^ M)
```

## Interview choice
Approach 1 [Likely]; explain why Python needs the mask when other languages do not.
