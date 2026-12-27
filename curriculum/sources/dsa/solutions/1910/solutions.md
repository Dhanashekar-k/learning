# 1910. Remove All Occurrences of a Substring: solutions

[LeetCode 1910](https://leetcode.com/problems/remove-all-occurrences-of-a-substring/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Repeated leftmost removal.

**Complexity.** Time O(n²), space O(n) [Certain].

```python
class Solution:
    def removeOccurrences(self, s: str, part: str) -> str:
        while part in s:
            i = s.index(part)
            s = s[:i] + s[i + len(part):]
        return s
```

## Approach 1: Stack with an end check
**Idea.** Push characters; pop part when the top matches. Stacks are taught on Day 8.

**Why it works.** Every occurrence in the reduced string ends at the newest character, so checking the top after each push finds removals in left-to-right order, the same order as the leftmost rule [Certain].

**Complexity.** Time O(n · m), space O(n) [Certain].

```python
class Solution:
    def removeOccurrences(self, s: str, part: str) -> str:
        m, out = len(part), []
        for ch in s:
            out.append(ch)
            if len(out) >= m and ch == part[-1] and "".join(out[-m:]) == part:
                del out[-m:]
        return "".join(out)
```

## Approach 2: Stack with KMP states
**Idea.** Store the automaton state with each character. The prefix function is taught on Day 37.

**Why it works.** The KMP state after a prefix depends only on that prefix, so after popping m characters the stored state of the new top is correct; each character is pushed and popped once [Certain].

**Complexity.** Time O(n + m), space O(n + m) [Certain].

```python
class Solution:
    def removeOccurrences(self, s: str, part: str) -> str:
        m = len(part)
        fail = [0] * m
        k = 0
        for i in range(1, m):
            while k and part[i] != part[k]:
                k = fail[k - 1]
            if part[i] == part[k]:
                k += 1
            fail[i] = k
        out, states = [], [0]
        for ch in s:
            k = states[-1]
            while k and ch != part[k]:
                k = fail[k - 1]
            if ch == part[k]:
                k += 1
            out.append(ch)
            states.append(k)
            if k == m:
                del out[-m:]
                del states[-m:]
        return "".join(out)
```

## Interview choice
Approach 1 at this size; Approach 2 if asked for linear time [Likely].
