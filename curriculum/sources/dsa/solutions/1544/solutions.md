# 1544. Make The String Great: solutions

[LeetCode 1544](https://leetcode.com/problems/make-the-string-great/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Delete the first bad pair and restart.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def makeGood(self, s: str) -> str:
        changed = True
        while changed:
            changed = False
            for i in range(len(s) - 1):
                if s[i] != s[i + 1] and s[i].lower() == s[i + 1].lower():
                    s = s[:i] + s[i + 2:]
                    changed = True
                    break
        return s
```

## Approach 1: Stack of kept letters
**Idea.** Cancel against the top. Taught on Day 8.

**Why it works.** Invariant: the stack is the fully reduced processed prefix; appending a letter can only create a bad pair at the end, which the comparison removes [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def makeGood(self, s: str) -> str:
        st = []
        for c in s:
            if st and abs(ord(st[-1]) - ord(c)) == 32:
                st.pop()
            else:
                st.append(c)
        return "".join(st)
```

## Interview choice
Approach 1 [Likely].
