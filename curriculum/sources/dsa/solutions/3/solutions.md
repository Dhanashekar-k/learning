# 3. Longest Substring Without Repeating Characters: solutions

[LeetCode 3](https://leetcode.com/problems/longest-substring-without-repeating-characters/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Check every substring for distinct characters.

**Complexity.** Time O(n^3), space O(σ) [Certain].

```python
class Solution:
    def lengthOfLongestSubstring(self, s: str) -> int:
        best = 0
        n = len(s)
        for i in range(n):
            for j in range(i, n):
                if len(set(s[i:j + 1])) == j - i + 1:
                    best = max(best, j - i + 1)
        return best
```

## Approach 1: Sliding window with a set, shrink on a repeat
**Idea.** Extend the window to the right; while the new character is already inside, remove characters from the left. Taught on Day 5.

**Why it works.** Invariant: the set holds exactly the characters of `s[l..r − 1]`, all distinct. Shrinking until `s[r]` is absent makes `[l, r]` the longest repeat-free window ending at `r`, because any start left of `l` contains the earlier copy of a character that is in the window [Certain].

**Complexity.** Time O(n): each index is added and removed at most once. Space O(σ) [Certain].

```python
class Solution:
    def lengthOfLongestSubstring(self, s: str) -> int:
        window = set()
        l = best = 0
        for r, c in enumerate(s):
            while c in window:
                window.remove(s[l])
                l += 1
            window.add(c)
            best = max(best, r - l + 1)
        return best
```

## Approach 2: Sliding window with last-seen indices, jump the left edge
**Idea.** Store each character's last index; on a repeat inside the window, jump `l` directly past the earlier copy. Same idea as Approach 1 without the inner loop.

**Why it works.** Invariant: `s[l..r]` has no repeats, and `last[c]` is the latest index of `c` before `r`. If that index is at or after `l`, no valid window ending at `r` can start at or before it; if it is before `l`, the earlier copy is already outside and `l` stays [Certain].

**Complexity.** Time O(n), space O(σ) [Certain].

```python
class Solution:
    def lengthOfLongestSubstring(self, s: str) -> int:
        last = {}
        l = best = 0
        for r, c in enumerate(s):
            if last.get(c, -1) >= l:
                l = last[c] + 1
            last[c] = r
            best = max(best, r - l + 1)
        return best
```

## Approach 3: Scan from every start, bounded by the alphabet
**Idea.** The brute force's smarter form: from each start, extend with a set until a repeat. Each scan stops after at most σ + 1 characters.

**Why it works.** A repeat-free substring has at most σ distinct characters, so each start's scan is bounded; the longest scan found is the answer [Certain].

**Complexity.** Time O(n·σ) with σ ≈ 95 (about 5·10^6 steps at n = 5·10^4), space O(σ) [Certain]. Worth knowing as a sanity check; the window is still better.

```python
class Solution:
    def lengthOfLongestSubstring(self, s: str) -> int:
        best = 0
        n = len(s)
        for i in range(n):
            seen = set()
            j = i
            while j < n and s[j] not in seen:
                seen.add(s[j])
                j += 1
            best = max(best, j - i)
        return best
```

## Interview choice
Approach 2 [Likely]: one pass, no inner loop, and the `last[c] >= l` guard is exactly the subtlety interviewers test with `"abba"`. Approach 1 is the safer first draft if you prefer to reason with a set.
