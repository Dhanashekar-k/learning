# 2466. Count Ways To Build Good Strings: solutions

[LeetCode 2466](https://leetcode.com/problems/count-ways-to-build-good-strings/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Build every string by appending blocks; count those in range.

**Complexity.** Time exponential in high / min(zero, one), space O(high) recursion [Certain].

```python
class Solution:
    def countGoodStrings(self, low: int, high: int, zero: int, one: int) -> int:
        def go(length):
            if length > high:
                return 0
            return (1 if length >= low else 0) + go(length + zero) + go(length + one)
        return go(0) % (10 ** 9 + 7)
```

## Approach 1: DP over lengths
**Idea.** Count strings by length, splitting on the last block. Taught on Day 29.

**Why it works.** Different block sequences give different strings (the first differing block puts a different character at the same position), so strings of length L correspond to block sequences, which end with a zero-block (leaving length L − zero) or a one-block (leaving L − one) [Certain].

**Complexity.** Time O(high), space O(high) [Certain].

```python
class Solution:
    def countGoodStrings(self, low: int, high: int, zero: int, one: int) -> int:
        M = 10 ** 9 + 7
        dp = [1] + [0] * high
        for L in range(1, high + 1):
            v = 0
            if L >= zero:
                v += dp[L - zero]
            if L >= one:
                v += dp[L - one]
            dp[L] = v % M
        return sum(dp[low:high + 1]) % M
```

## Approach 2: Push-forward DP
**Idea.** From each length with a non-zero count, push its count to L + zero and L + one.

**Why it works.** The same recurrence, applied in the forward direction; each length is final before it is pushed because all its predecessors are shorter [Certain].

**Complexity.** Time O(high), space O(high) [Certain].

```python
class Solution:
    def countGoodStrings(self, low: int, high: int, zero: int, one: int) -> int:
        M = 10 ** 9 + 7
        dp = [0] * (high + 1)
        dp[0] = 1
        for L in range(high + 1):
            if dp[L]:
                if L + zero <= high:
                    dp[L + zero] = (dp[L + zero] + dp[L]) % M
                if L + one <= high:
                    dp[L + one] = (dp[L + one] + dp[L]) % M
        return sum(dp[low:]) % M
```

## Interview choice
Approach 1 [Likely]; it is Climbing Stairs with step sizes zero and one, summed over a range.
