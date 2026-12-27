# 137. Single Number II: solutions

[LeetCode 137](https://leetcode.com/problems/single-number-ii/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Count every value.

**Complexity.** Time O(n), space O(n) [Certain].

```python
from collections import Counter

class Solution:
    def singleNumber(self, nums: List[int]) -> int:
        return next(v for v, c in Counter(nums).items() if c == 1)
```

## Approach 1: Count each bit mod 3
**Idea.** 32 column counts, each reduced mod 3. Bit counting is taught on Day 36.

**Why it works.** In column b, each tripled value adds 0 or 3 ones, so the count mod 3 is the single value's bit. Working on `x & 0xFFFFFFFF` gives two's-complement bits for negatives, and subtracting 2^32 when bit 31 is set turns the pattern back into a signed value [Certain].

**Complexity.** Time O(32 n), space O(1) [Certain].

```python
class Solution:
    def singleNumber(self, nums: List[int]) -> int:
        res = 0
        for b in range(32):
            cnt = sum((x >> b) & 1 for x in nums)
            if cnt % 3:
                res |= 1 << b
        return res - (1 << 32) if res >> 31 else res
```

## Approach 2: Two-bitmask state machine
**Idea.** `ones` and `twos` hold, for every bit position, the count of ones seen so far mod 3 (00 → 01 → 10 → 00).

**Why it works.** The updates `ones = (ones ^ x) & ~twos` and `twos = (twos ^ x) & ~ones` implement that 3-state counter in every bit position at once; after all numbers, `ones` holds exactly the bits whose count is 1 mod 3 [Certain]. Python's `&`, `^` and `~` on negative ints behave as infinite two's complement, so the signed answer comes out directly [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def singleNumber(self, nums: List[int]) -> int:
        ones = twos = 0
        for x in nums:
            ones = (ones ^ x) & ~twos
            twos = (twos ^ x) & ~ones
        return ones
```

## Interview choice
Approach 1 [Likely]: easy to explain and to get right; Approach 2 is the classic follow-up.
