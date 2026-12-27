# 20. Valid Parentheses: solutions

[LeetCode 20](https://leetcode.com/problems/valid-parentheses/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Delete adjacent matching pairs until none remain.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def isValid(self, s: str) -> bool:
        prev = None
        while prev != s:
            prev = s
            s = s.replace("()", "").replace("[]", "").replace("{}", "")
        return s == ""
```

## Approach 1: Stack of unmatched openers
**Idea.** Push openers; each closer must match and pop the top. Stacks are taught on Day 8.

**Why it works.** Invariant: the stack holds the unmatched openers in order of appearance. In a valid string every closer matches the most recent unmatched opener (brackets cannot cross), so a mismatch or an empty stack at a closer proves invalidity, and a non-empty stack at the end means unclosed openers [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def isValid(self, s: str) -> bool:
        pair = {")": "(", "]": "[", "}": "{"}
        st = []
        for c in s:
            if c in pair:
                if not st or st[-1] != pair[c]:
                    return False
                st.pop()
            else:
                st.append(c)
        return not st
```

## Interview choice
Approach 1 [Likely]. Mention the quick reject for odd length and that the stack is the minimum state needed: a single counter per type cannot detect crossing brackets like `"([)]"`.
