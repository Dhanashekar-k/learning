# 1047. Remove All Adjacent Duplicates In String: solutions

[LeetCode 1047](https://leetcode.com/problems/remove-all-adjacent-duplicates-in-string/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Delete the first adjacent pair and repeat.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def removeDuplicates(self, s: str) -> str:
        changed = True
        while changed:
            changed = False
            for i in range(len(s) - 1):
                if s[i] == s[i + 1]:
                    s = s[:i] + s[i + 2:]
                    changed = True
                    break
        return s
```

## Approach 1: Stack of kept characters
**Idea.** Cancel against the top of the stack. Stacks are taught on Day 8.

**Why it works.** Invariant: the stack is the fully reduced form of the processed prefix. Appending c to a reduced string can only create a pair at the end, which the top comparison removes; the removal leaves a reduced string again. The final result is unique because adjacent-pair cancellation is confluent (it behaves like free-group reduction), so the order of deletions does not matter [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def removeDuplicates(self, s: str) -> str:
        st = []
        for c in s:
            if st and st[-1] == c:
                st.pop()
            else:
                st.append(c)
        return "".join(st)
```

## Interview choice
Approach 1 [Likely].
