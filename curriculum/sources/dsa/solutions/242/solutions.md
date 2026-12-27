# 242. Valid Anagram: solutions

[LeetCode 242](https://leetcode.com/problems/valid-anagram/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Match each character of `s` to one unused character of `t` by searching a list copy and removing the match.

**Complexity.** Time O(n·m), space O(m) [Certain].

```python
class Solution:
    def isAnagram(self, s: str, t: str) -> bool:
        pool = list(t)
        for c in s:
            for i, d in enumerate(pool):
                if d == c:
                    pool.pop(i)
                    break
            else:
                return False
        return not pool
```

## Approach 1: Counter (hash map of counts)
**Idea.** Count both strings and compare the two maps. Works for any alphabet, which answers the Unicode follow-up. `Counter` is covered on Day 1; counting as a technique on Day 3.

**Why it works.** Two strings are anagrams exactly when every character has the same count in both; `Counter` equality compares exactly those counts [Certain].

**Complexity.** Time O(n + m) on average, space O(k) for k distinct characters [Certain].

```python
from collections import Counter

class Solution:
    def isAnagram(self, s: str, t: str) -> bool:
        return len(s) == len(t) and Counter(s) == Counter(t)
```

## Approach 2: Fixed 26-slot counting array
**Idea.** Lowercase letters only, so one list of 26 counts: add for `s`, subtract for `t`, then check all zeros.

**Why it works.** Invariant: after both passes, `cnt[c]` = (copies of letter c in `s`) − (copies in `t`); all zero exactly when the multisets match [Certain].

**Complexity.** Time O(n + m), space O(1) (26 slots) [Certain].

```python
class Solution:
    def isAnagram(self, s: str, t: str) -> bool:
        if len(s) != len(t):
            return False
        cnt = [0] * 26
        for c in s:
            cnt[ord(c) - 97] += 1
        for c in t:
            cnt[ord(c) - 97] -= 1
        return not any(cnt)
```

## Approach 3: Sort both strings
**Idea.** Anagrams become identical after sorting their characters.

**Why it works.** Sorting maps every arrangement of the same multiset of characters to the same sequence, and different multisets to different sequences [Certain].

**Complexity.** Time O(n log n + m log m), space O(n + m) for the sorted copies [Certain].

```python
class Solution:
    def isAnagram(self, s: str, t: str) -> bool:
        return sorted(s) == sorted(t)
```

## Interview choice
Approach 2 for the stated alphabet, or Approach 1 if you want one line that also handles Unicode [Likely]. Say the length check out loud and mention that Approach 3 is the "no extra structure" fallback at O(n log n).
