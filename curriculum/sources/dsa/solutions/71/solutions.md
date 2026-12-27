# 71. Simplify Path: solutions

[LeetCode 71](https://leetcode.com/problems/simplify-path/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Rewrite the string until stable.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
import re

class Solution:
    def simplifyPath(self, path: str) -> str:
        s = path + "/"
        while True:
            t = re.sub(r"/+", "/", s)
            while "/./" in t:
                t = t.replace("/./", "/")
            t = re.sub(r"^/\.\./", "/", t)
            t = re.sub(r"/(?!\.\./)(?!\./)[^/]+/\.\./", "/", t, count=1)
            if t == s:
                break
            s = t
        return s.rstrip("/") or "/"
```

## Approach 1: Stack of directory names
**Idea.** Push names, pop on '..'. Stacks are taught on Day 8.

**Why it works.** Each '..' cancels exactly the most recent directory still in effect, which is the stack's top; other components never interact with earlier ones [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def simplifyPath(self, path: str) -> str:
        st = []
        for part in path.split("/"):
            if part == "..":
                if st:
                    st.pop()
            elif part and part != ".":
                st.append(part)
        return "/" + "/".join(st)
```

## Interview choice
Approach 1 [Likely].
