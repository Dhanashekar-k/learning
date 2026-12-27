# 344. Reverse String: solutions

[LeetCode 344](https://leetcode.com/problems/reverse-string/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

The checker returns s after the call.

## Brute force
**Idea.** Recursive swap of the ends.

**Complexity.** Time O(n), space O(n) recursion [Certain].

```python
import sys

class Solution:
    def reverseString(self, s: List[str]) -> None:
        sys.setrecursionlimit(max(1000, len(s)))

        def go(i, j):
            if i < j:
                s[i], s[j] = s[j], s[i]
                go(i + 1, j - 1)

        go(0, len(s) - 1)
```

## Approach 1: Two indices
**Idea.** The iterative form of the recursion.

**Why it works.** Each swap fixes two positions; the loop ends when the unfixed middle is empty or one character [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def reverseString(self, s: List[str]) -> None:
        i, j = 0, len(s) - 1
        while i < j:
            s[i], s[j] = s[j], s[i]
            i += 1
            j -= 1
```

## Interview choice
Approach 1 [Likely]; say that the recursive version is the same idea with a stack.
