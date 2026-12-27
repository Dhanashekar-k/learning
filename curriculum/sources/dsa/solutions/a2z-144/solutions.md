# Single Number - II: solutions

[Single Number II (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/single-number---ii?category=problems&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Hash-map counts.

**Complexity.** Time O(n), space O(n) [Certain].

```python
from collections import Counter

class Solution:
    def singleNumber(self, nums: List[int]) -> int:
        return next(x for x, c in Counter(nums).items() if c == 1)
```

## Approach 1: Per-bit counts mod 3
**Idea.** Count ones in each of 32 positions. Taught on Day 36.

**Why it works.** Each position's count is 3a + b with b the single's bit, so count mod 3 recovers b; a 32-bit result with bit 31 set is negative in two's complement [Certain].

**Complexity.** Time O(32 n), space O(1) [Certain].

```python
class Solution:
    def singleNumber(self, nums: List[int]) -> int:
        res = 0
        for b in range(32):
            if sum(x >> b & 1 for x in nums) % 3:
                res |= 1 << b
        return res - (1 << 32) if res >> 31 else res
```

## Approach 2: Two-mask state machine
**Idea.** ones/twos encode each bit's count mod 3. Taught on Day 36.

**Why it works.** Per bit the pair (twos, ones) cycles 00 → 01 → 10 → 00 on each 1 seen; the update formulas implement that cycle for all bits at once, and Python's sign-extended integers keep negatives correct [Certain].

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
Approach 2 if you can derive it; Approach 1 is easier to explain [Likely].
