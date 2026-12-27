# Rearrange array elements by sign: solutions

[Rearrange Array Elements by Sign (LeetCode 2149, Striver A2Z item)](https://leetcode.com/problems/rearrange-array-elements-by-sign/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Split by sign, then interleave.

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def rearrangeArray(self, nums: List[int]) -> List[int]:
        pos = [x for x in nums if x > 0]
        neg = [x for x in nums if x < 0]
        out = []
        for a, b in zip(pos, neg):
            out += [a, b]
        return out
```

## Approach 1: Direct placement by sign
**Idea.** Positives to even slots, negatives to odd slots, in reading order.

**Why it works.** The k-th positive belongs at index 2k and the k-th negative at 2k + 1; reading in order assigns k correctly [Certain].

**Complexity.** Time O(n), space O(n) for the output [Certain].

```python
class Solution:
    def rearrangeArray(self, nums: List[int]) -> List[int]:
        out = [0] * len(nums)
        p, q = 0, 1
        for x in nums:
            if x > 0:
                out[p] = x
                p += 2
            else:
                out[q] = x
                q += 2
        return out
```

## Interview choice
Approach 1 [Likely].
