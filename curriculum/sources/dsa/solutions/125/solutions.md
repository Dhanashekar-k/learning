# 125. Valid Palindrome: solutions

[LeetCode 125](https://leetcode.com/problems/valid-palindrome/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Filter to lowercase letters and digits, then compare with the reverse.

**Complexity.** Time O(n), space O(n) [Certain]. Already optimal in time; it is the "brute force" only in memory.

```python
class Solution:
    def isPalindrome(self, s: str) -> bool:
        t = [c.lower() for c in s if c.isalnum()]
        return t == t[::-1]
```

## Approach 1: Two converging pointers, in place
**Idea.** Compare mirror characters from both ends, skipping anything that is not a letter or digit. Converging pointers are taught on Day 4.

**Why it works.** Invariant: every kept character outside `[lo, hi]` has been matched with its mirror. Skipping non-alphanumeric characters does not change which kept characters are mirrors, and the loop ends either at a mismatch (not a palindrome) or when the pointers meet (all pairs matched) [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def isPalindrome(self, s: str) -> bool:
        lo, hi = 0, len(s) - 1
        while lo < hi:
            while lo < hi and not s[lo].isalnum():
                lo += 1
            while lo < hi and not s[hi].isalnum():
                hi -= 1
            if s[lo].lower() != s[hi].lower():
                return False
            lo += 1
            hi -= 1
        return True
```

## Interview choice
Approach 1 [Likely]: it is the version interviewers expect, because it shows the skip loops with their bounds. Mention that `str.isalnum` accepts non-ASCII letters too, which is fine here because the input is ASCII; in an interview about Unicode text you would say how you define "letter".
