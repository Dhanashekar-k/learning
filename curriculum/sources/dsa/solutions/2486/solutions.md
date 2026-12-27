# 2486. Append Characters to String to Make Subsequence: solutions

[LeetCode 2486](https://leetcode.com/problems/append-characters-to-string-to-make-subsequence/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Try prefixes of `t` from longest to shortest; the first that is a subsequence of `s` decides the answer.

**Complexity.** Time O(|t|·|s|), space O(1) [Certain].

```python
class Solution:
    def appendCharacters(self, s: str, t: str) -> int:
        def is_subseq(p):
            j = 0
            for c in s:
                if j < p and c == t[j]:
                    j += 1
            return j == p

        for p in range(len(t), -1, -1):
            if is_subseq(p):
                return len(t) - p
        return len(t)
```

## Approach 1: Greedy two pointers
**Idea.** Walk `s` once, advancing a pointer into `t` on each match. Two sequences walked together are taught on Day 4.

**Why it works.** Invariant: after reading `s[:i]`, `j` is the longest prefix of `t` that is a subsequence of `s[:i]`. Exchange argument: if some matching uses a later position of `s` for `t[j]`, moving that match to the earliest position keeps every later match available, so greedy earliest matching is optimal. Every character of `t` from `j` on must be appended [Certain].

**Complexity.** Time O(|s|), space O(1) [Certain].

```python
class Solution:
    def appendCharacters(self, s: str, t: str) -> int:
        j = 0
        for c in s:
            if j < len(t) and c == t[j]:
                j += 1
        return len(t) - j
```

## Approach 2: Positions per letter and binary search
**Idea.** Record the sorted positions of each letter in `s`; then for each character of `t`, binary-search the first position after the previous match. Binary search is taught on Day 10.

**Why it works.** It performs the same greedy earliest matching as Approach 1, but jumps straight to the next usable position [Certain].

**Complexity.** Time O(|s|) preprocessing, then O(|t| log |s|) per query string; space O(|s|) for the position lists [Certain]. Worth it only when many different `t` strings are checked against the same `s` (the follow-up of LeetCode 392).

```python
from bisect import bisect_left
from collections import defaultdict

class Solution:
    def appendCharacters(self, s: str, t: str) -> int:
        pos = defaultdict(list)
        for i, c in enumerate(s):
            pos[c].append(i)
        at = 0
        for j, c in enumerate(t):
            lst = pos.get(c)
            if not lst:
                return len(t) - j
            k = bisect_left(lst, at)
            if k == len(lst):
                return len(t) - j
            at = lst[k] + 1
        return 0
```

## Interview choice
Approach 1 [Likely]. State the greedy claim and its exchange argument in one sentence; that is the only thing to prove. Offer Approach 2 if asked about many queries.
