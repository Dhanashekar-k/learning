# 383. Ransom Note: solutions

[LeetCode 383](https://leetcode.com/problems/ransom-note/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Consume a matching magazine letter for each note letter by searching a list.

**Complexity.** Time O(n·m), space O(m) [Certain].

```python
class Solution:
    def canConstruct(self, ransomNote: str, magazine: str) -> bool:
        pool = list(magazine)
        for c in ransomNote:
            for i, d in enumerate(pool):
                if d == c:
                    pool.pop(i)
                    break
            else:
                return False
        return True
```

## Approach 1: Counter subtraction
**Idea.** `Counter(note) - Counter(magazine)` keeps only positive differences: letters the note needs more of than the magazine has. Empty means buildable. Counting is taught on Day 3 (`Counter` on Day 1).

**Why it works.** For each letter, the subtraction yields max(0, needed − supplied); the note is buildable exactly when that is zero for every letter [Certain].

**Complexity.** Time O(n + m) on average, space O(k) for k distinct letters [Certain].

```python
from collections import Counter

class Solution:
    def canConstruct(self, ransomNote: str, magazine: str) -> bool:
        return not (Counter(ransomNote) - Counter(magazine))
```

## Approach 2: 26-slot supply array with early exit
**Idea.** Count the magazine into 26 slots, then spend one per note letter and stop at the first shortage.

**Why it works.** Invariant: `cnt[c]` is the magazine's supply of letter c minus the note letters c consumed so far; a negative value means the note needs more than exists [Certain].

**Complexity.** Time O(n + m), space O(1) [Certain]. It also stops early, which helps when the note fails on its first letters.

```python
class Solution:
    def canConstruct(self, ransomNote: str, magazine: str) -> bool:
        if len(ransomNote) > len(magazine):
            return False
        cnt = [0] * 26
        for c in magazine:
            cnt[ord(c) - 97] += 1
        for c in ransomNote:
            i = ord(c) - 97
            cnt[i] -= 1
            if cnt[i] < 0:
                return False
        return True
```

## Approach 3: Sort both, then merge
**Idea.** Sort both strings and walk them together like a merge, matching each note letter to the next equal magazine letter. Two pointers are taught on Day 4.

**Why it works.** In sorted order, matching each note letter to the earliest unused equal magazine letter is optimal: skipping smaller magazine letters loses nothing because the note will never need them again [Certain].

**Complexity.** Time O(n log n + m log m), space O(n + m) [Certain]. Only worth it when hashing and counting arrays are unavailable.

```python
class Solution:
    def canConstruct(self, ransomNote: str, magazine: str) -> bool:
        a, b = sorted(ransomNote), sorted(magazine)
        j = 0
        for c in a:
            while j < len(b) and b[j] < c:
                j += 1
            if j == len(b) or b[j] != c:
                return False
            j += 1
        return True
```

## Interview choice
Approach 2 [Likely]: constant space for the stated alphabet, an early exit, and the invariant ("supply left") is easy to state. Approach 1 is the one-line version if the interviewer is happy with `Counter`.
