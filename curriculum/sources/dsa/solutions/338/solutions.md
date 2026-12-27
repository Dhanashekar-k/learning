# 338. Counting Bits: solutions

[LeetCode 338](https://leetcode.com/problems/counting-bits/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Count each number's bits separately.

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def countBits(self, n: int) -> List[int]:
        return [bin(i).count("1") for i in range(n + 1)]
```

## Approach 1: DP from i >> 1
**Idea.** Drop the lowest bit and reuse the smaller number's count. DP is taught on Day 29, bits on Day 36.

**Why it works.** i's binary representation is i >> 1's followed by the bit i & 1, so the counts differ by exactly that bit; i >> 1 < i is already computed [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def countBits(self, n: int) -> List[int]:
        ans = [0] * (n + 1)
        for i in range(1, n + 1):
            ans[i] = ans[i >> 1] + (i & 1)
        return ans
```

## Approach 2: DP from i & (i − 1)
**Idea.** Clearing the lowest set bit gives a smaller number with one fewer set bit.

**Why it works.** i & (i − 1) removes exactly one set bit and is smaller than i [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def countBits(self, n: int) -> List[int]:
        ans = [0] * (n + 1)
        for i in range(1, n + 1):
            ans[i] = ans[i & (i - 1)] + 1
        return ans
```

## Interview choice
Either [Likely]; state the recurrence and why the index is smaller.
