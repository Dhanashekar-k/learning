# 1371. Find the Longest Substring Containing Vowels in Even Counts: solutions

[LeetCode 1371](https://leetcode.com/problems/find-the-longest-substring-containing-vowels-in-even-counts/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every start, extended with a running parity mask.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def findTheLongestSubstring(self, s: str) -> int:
        bit = {"a": 1, "e": 2, "i": 4, "o": 8, "u": 16}
        best = 0
        for i in range(len(s)):
            mask = 0
            for j in range(i, len(s)):
                mask ^= bit.get(s[j], 0)
                if mask == 0:
                    best = max(best, j - i + 1)
        return best
```

## Approach 1: Prefix masks with first occurrences in a dict
**Idea.** Equal prefix masks bound a valid substring. Prefix sums are taught on Day 6, bitmasks on Day 36.

**Why it works.** The parity vector of s[i + 1..j] is mask(j) XOR mask(i), which is zero exactly when the two masks are equal; for a fixed j the longest such substring uses the earliest i with that mask [Certain].

**Complexity.** Time O(n), space O(32) [Certain].

```python
class Solution:
    def findTheLongestSubstring(self, s: str) -> int:
        bit = {"a": 1, "e": 2, "i": 4, "o": 8, "u": 16}
        first = {0: -1}
        mask = best = 0
        for j, c in enumerate(s):
            mask ^= bit.get(c, 0)
            if mask in first:
                if j - first[mask] > best:
                    best = j - first[mask]
            else:
                first[mask] = j
        return best
```

## Approach 2: Array of 32 first indices
**Idea.** The same scan with a list indexed by mask.

**Why it works.** As in Approach 1; a sentinel marks unseen masks [Certain].

**Complexity.** Time O(n), space O(32) [Certain].

```python
class Solution:
    def findTheLongestSubstring(self, s: str) -> int:
        code = [0] * 26
        for k, c in enumerate("aeiou"):
            code[ord(c) - 97] = 1 << k
        first = [-2] * 32
        first[0] = -1
        mask = best = 0
        for j, c in enumerate(s):
            mask ^= code[ord(c) - 97]
            f = first[mask]
            if f == -2:
                first[mask] = j
            elif j - f > best:
                best = j - f
        return best
```

## Interview choice
Approach 1 [Likely]; it is the parity version of "subarray sum equals k".
