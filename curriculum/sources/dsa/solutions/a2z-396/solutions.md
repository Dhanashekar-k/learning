# Palindrome Check: solutions

[Palindrome Check (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/check-palindrome--141628/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Compare with the reverse.

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def isPalindrome(self, s: str) -> bool:
        return s == s[::-1]
```

## Approach 1: Two indices from both ends
**Idea.** Compare mirrored characters.

**Why it works.** A string is a palindrome exactly when s[i] == s[n − 1 − i] for every i < n / 2 [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def isPalindrome(self, s: str) -> bool:
        i, j = 0, len(s) - 1
        while i < j:
            if s[i] != s[j]:
                return False
            i += 1
            j -= 1
        return True
```

## Interview choice
Approach 1 [Likely].
