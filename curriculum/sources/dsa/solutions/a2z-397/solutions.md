# Reverse a String II: solutions

[Reverse a String II (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/reverse-a-string/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Prepend each character.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def reverseString(self, s: str) -> str:
        res = ""
        for c in s:
            res = c + res
        return res
```

## Approach 1: Two-index swap on a list
**Idea.** Swap the ends inward, then join.

**Why it works.** Each swap puts two characters in their final places [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def reverseString(self, s: str) -> str:
        a = list(s)
        i, j = 0, len(a) - 1
        while i < j:
            a[i], a[j] = a[j], a[i]
            i += 1
            j -= 1
        return "".join(a)
```

## Approach 2: Slicing
**Idea.** `s[::-1]`.

**Why it works.** A step of −1 reads the string from the end [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def reverseString(self, s: str) -> str:
        return s[::-1]
```

## Interview choice
Approach 2 in Python; Approach 1 to show the algorithm [Likely].
