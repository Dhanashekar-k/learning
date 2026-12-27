# 7. Reverse Integer: solutions

[LeetCode 7](https://leetcode.com/problems/reverse-integer/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Reverse the digit string and range-check afterwards.

**Complexity.** Time O(d), space O(d) [Certain].

```python
class Solution:
    def reverse(self, x: int) -> int:
        r = int(str(abs(x))[::-1]) * (-1 if x < 0 else 1)
        return r if -2 ** 31 <= r <= 2 ** 31 - 1 else 0
```

## Approach 1: Digit popping with a pre-push overflow check
**Idea.** Build the result digit by digit, refusing any push that would leave 32 bits.

**Why it works.** rev · 10 + d ≤ LIMIT exactly when rev < LIMIT // 10, or rev == LIMIT // 10 and d ≤ LIMIT % 10; the check uses only values within the limit, so it is valid in fixed-width arithmetic [Certain].

**Complexity.** Time O(d), space O(1) [Certain].

```python
class Solution:
    def reverse(self, x: int) -> int:
        sign = -1 if x < 0 else 1
        n = abs(x)
        limit = 2 ** 31 if sign < 0 else 2 ** 31 - 1
        rev = 0
        while n:
            d = n % 10
            n //= 10
            if rev > limit // 10 or (rev == limit // 10 and d > limit % 10):
                return 0
            rev = rev * 10 + d
        return sign * rev
```

## Interview choice
Approach 1 [Likely]: the pre-push check is the whole question.
