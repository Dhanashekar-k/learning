# Palindrome Number: solutions

[Palindrome Number (LeetCode 9, Striver A2Z item)](https://leetcode.com/problems/palindrome-number/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** String comparison.

**Complexity.** Time O(d), space O(d) [Certain].

```python
class Solution:
    def isPalindrome(self, x: int) -> bool:
        s = str(x)
        return s == s[::-1]
```

## Approach 1: Reverse half the digits
**Idea.** Build the reversed right half until it meets the left half.

**Why it works.** While x > rev, at least half the digits remain in x. When the loop stops, rev holds the reversed right half (with the middle digit if the length is odd), so equality with x, or with rev // 10, is exactly the palindrome condition. Trailing zeros are excluded first because the reversed half would lose them [Certain].

**Complexity.** Time O(d), space O(1) [Certain].

```python
class Solution:
    def isPalindrome(self, x: int) -> bool:
        if x < 0 or (x % 10 == 0 and x != 0):
            return False
        rev = 0
        while x > rev:
            rev = rev * 10 + x % 10
            x //= 10
        return x == rev or x == rev // 10
```

## Interview choice
Approach 1 if strings are banned; otherwise the brute force is a fine one-liner [Likely].
