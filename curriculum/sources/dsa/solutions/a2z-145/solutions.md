# Single Number - III: solutions

[Single Number III (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/single-number---iii?category=problems&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

Values may come in any order; the checker sorts them.

## Brute force
**Idea.** Hash-map counts.

**Complexity.** Time O(n), space O(n) [Certain].

```python
from collections import Counter

class Solution:
    def singleNumber(self, nums: List[int]) -> List[int]:
        return [x for x, c in Counter(nums).items() if c == 1]
```

## Approach 1: XOR and split by the lowest differing bit
**Idea.** Partition by one bit of a ^ b. Taught on Day 36.

**Why it works.** Equal values share every bit, so pairs stay together and cancel within their group; a and b differ at the chosen bit, so each group's XOR is one of them [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def singleNumber(self, nums: List[int]) -> List[int]:
        x = 0
        for v in nums:
            x ^= v
        low = x & -x
        a = 0
        for v in nums:
            if v & low:
                a ^= v
        return [a, x ^ a]
```

## Interview choice
Approach 1 [Likely].
