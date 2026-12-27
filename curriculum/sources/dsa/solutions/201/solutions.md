# 201. Bitwise AND of Numbers Range: solutions

[LeetCode 201](https://leetcode.com/problems/bitwise-and-of-numbers-range/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** AND every number, stopping early at 0.

**Complexity.** Time O(right − left), space O(1) [Certain].

```python
class Solution:
    def rangeBitwiseAnd(self, left: int, right: int) -> int:
        res = left
        for x in range(left + 1, right + 1):
            res &= x
            if res == 0:
                break
        return res
```

## Approach 1: Common prefix by shifting
**Idea.** Strip low bits from both ends until they agree. Bit manipulation is taught on Day 36.

**Why it works.** Let b be the highest bit where left and right differ; left has 0 there and right has 1, so the range contains a number ending in 0111…1 at b and below and its successor 1000…0, whose AND clears bits b..0. Bits above b are the same in every number of the range. So the answer is the common prefix [Certain].

**Complexity.** Time O(log right), space O(1) [Certain].

```python
class Solution:
    def rangeBitwiseAnd(self, left: int, right: int) -> int:
        shift = 0
        while left < right:
            left >>= 1
            right >>= 1
            shift += 1
        return left << shift
```

## Approach 2: Clear the lowest set bit of right
**Idea.** While right > left, `right &= right − 1`.

**Why it works.** Clearing right's lowest set bit gives a number still ≥ left only while that bit is below the common prefix; the loop stops exactly when right equals the common prefix padded with zeros, which is ≤ left [Certain].

**Complexity.** Time O(number of set bits), space O(1) [Certain].

```python
class Solution:
    def rangeBitwiseAnd(self, left: int, right: int) -> int:
        while right > left:
            right &= right - 1
        return right
```

## Interview choice
Approach 1 [Likely], with the 0111…1 / 1000…0 argument.
