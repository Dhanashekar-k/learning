# Reverse a String I: solutions

[Reverse a String I (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/reverse-a-string-i?category=basic-recursion&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

The checker returns s after the call.

## Brute force
**Idea.** Recursive swap of the ends.

**Complexity.** Time O(n), space O(n) recursion [Certain].

```python
class Solution:
    def reverseString(self, s: List[str]) -> None:
        def go(i, j):
            if i < j:
                s[i], s[j] = s[j], s[i]
                go(i + 1, j - 1)
        go(0, len(s) - 1)
```

## Approach 1: Two indices
**Idea.** The loop form.

**Why it works.** Each swap fixes two positions [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def reverseString(self, s: List[str]) -> None:
        i, j = 0, len(s) - 1
        while i < j:
            s[i], s[j] = s[j], s[i]
            i, j = i + 1, j - 1
```

## Interview choice
Approach 1 [Likely].
