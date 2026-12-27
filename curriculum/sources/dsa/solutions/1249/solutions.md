# 1249. Minimum Remove to Make Valid Parentheses: solutions

[LeetCode 1249](https://leetcode.com/problems/minimum-remove-to-make-valid-parentheses/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Several outputs can be correct; the checker accepts any valid string that keeps every letter, is a subsequence of `s` and has the minimum length found by the brute force.

## Brute force
**Idea.** Delete k parentheses for k = 0, 1, 2, ... in every combination; return the first valid result.

**Complexity.** Time exponential in the number of parentheses, space O(n) [Certain].

```python
from itertools import combinations

class Solution:
    def minRemoveToMakeValid(self, s: str) -> str:
        def valid(t):
            bal = 0
            for c in t:
                bal += (c == "(") - (c == ")")
                if bal < 0:
                    return False
            return bal == 0

        parens = [i for i, c in enumerate(s) if c in "()"]
        for k in range(len(parens) + 1):
            for drop in combinations(parens, k):
                d = set(drop)
                t = "".join(c for i, c in enumerate(s) if i not in d)
                if valid(t):
                    return t
        return ""
```

## Approach 1: Stack of unmatched indices
**Idea.** Match parentheses with a stack of `(` indices; delete unmatched `)` immediately and leftover `(` at the end. Taught on Day 8.

**Why it works.** Lower bound: if the running balance first hits −1 at a `)`, some parenthesis at or before it must go, and each unmatched `)` forces one deletion; symmetrically each leftover `(` forces one. Upper bound: after deleting exactly those, every prefix has a non-negative balance and the total is zero, so the result is valid. The counts match, so the deletion is minimum [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def minRemoveToMakeValid(self, s: str) -> str:
        stack, drop = [], set()
        for i, c in enumerate(s):
            if c == "(":
                stack.append(i)
            elif c == ")":
                if stack:
                    stack.pop()
                else:
                    drop.add(i)
        drop.update(stack)
        return "".join(c for i, c in enumerate(s) if i not in drop)
```

## Approach 2: Two passes with a counter
**Idea.** Left to right, skip every `)` that would make the balance negative; the final balance `bal` is the number of surplus `(`. Then scan that result from the right and skip the first `bal` openers met, i.e. the last `bal` `(` characters.

**Why it works.** Call the first-pass string u; all its prefixes have balance ≥ 0 and its total is `bal`. Take any prefix Q of u containing r of the removed openers and let S be the rest. If r = 0 the prefix keeps its balance. If r ≥ 1, every opener in S is also removed (the removed ones are the last openers), so S has `bal − r` openers and the prefix's new balance is `bal(Q) − r = (bal − (bal − r) + closes(S)) − r = closes(S) ≥ 0`. The total becomes zero, so the result is valid, with the same number of deletions as Approach 1 [Certain].

**Complexity.** Time O(n), space O(n) [Certain]. No set of indices, only a counter.

```python
class Solution:
    def minRemoveToMakeValid(self, s: str) -> str:
        first, bal = [], 0
        for c in s:
            if c == ")":
                if bal == 0:
                    continue
                bal -= 1
            elif c == "(":
                bal += 1
            first.append(c)
        out = []
        for c in reversed(first):
            if c == "(" and bal > 0:
                bal -= 1
                continue
            out.append(c)
        return "".join(reversed(out))
```

## Interview choice
Approach 1 [Likely]; the stack makes the matching explicit. Approach 2 is a good follow-up if asked to avoid the extra index set.
