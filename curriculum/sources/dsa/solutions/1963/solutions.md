# 1963. Minimum Number of Swaps to Make the String Balanced: solutions

[LeetCode 1963](https://leetcode.com/problems/minimum-number-of-swaps-to-make-the-string-balanced/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** BFS over strings; one move swaps two positions.

**Complexity.** Time and space exponential in n (up to C(n, n/2) strings) [Certain].

```python
from collections import deque

class Solution:
    def minSwaps(self, s: str) -> int:
        def ok(t):
            bal = 0
            for c in t:
                bal += 1 if c == "[" else -1
                if bal < 0:
                    return False
            return True

        seen, q = {s}, deque([(s, 0)])
        while q:
            t, d = q.popleft()
            if ok(t):
                return d
            for i in range(len(t)):
                for j in range(i + 1, len(t)):
                    if t[i] != t[j]:
                        u = t[:i] + t[j] + t[i + 1:j] + t[i] + t[j + 1:]
                        if u not in seen:
                            seen.add(u)
                            q.append((u, d + 1))
        return -1
```

## Approach 1: Minimum balance, then ⌈m/2⌉
**Idea.** The deepest negative balance is the number of unmatched `]`; answer `(m + 1) // 2`. Bracket balance is taught with stacks on Day 8.

**Why it works.** Removing matched pairs leaves `]^m [^m`, and m equals minus the minimum prefix balance. A swap changes any prefix balance by at most 2, so at least ⌈m/2⌉ swaps are needed. Swapping the first unmatched `]` with the last unmatched `[` matches two pairs at once, so ⌈m/2⌉ swaps suffice [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def minSwaps(self, s: str) -> int:
        bal = low = 0
        for c in s:
            bal += 1 if c == "[" else -1
            low = min(low, bal)
        return (-low + 1) // 2
```

## Approach 2: Count unmatched closers with a stack counter
**Idea.** Count `[` waiting for a partner; a `]` either matches one or is unmatched. The unmatched count is m.

**Why it works.** This is the stack matching from Valid Parentheses with the stack replaced by its size; it computes the same m as Approach 1 [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def minSwaps(self, s: str) -> int:
        open_count = unmatched = 0
        for c in s:
            if c == "[":
                open_count += 1
            elif open_count:
                open_count -= 1
            else:
                unmatched += 1
        return (unmatched + 1) // 2
```

## Interview choice
Approach 1 [Likely]; the lower-bound sentence (a swap changes a prefix balance by at most 2) is what makes the answer convincing.
