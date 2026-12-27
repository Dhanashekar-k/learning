# 567. Permutation in String: solutions

[LeetCode 567](https://leetcode.com/problems/permutation-in-string/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Compare the sorted letters of every window of length m with sorted `s1`.

**Complexity.** Time O(n·m log m), space O(m) [Certain].

```python
class Solution:
    def checkInclusion(self, s1: str, s2: str) -> bool:
        m = len(s1)
        target = sorted(s1)
        return any(sorted(s2[i:i + m]) == target for i in range(len(s2) - m + 1))
```

## Approach 1: Fixed window, compare 26-slot arrays
**Idea.** Slide a window of length m, updating a count array by one letter in and one out; compare it with `s1`'s counts. Taught on Day 5.

**Why it works.** Invariant: after each update `have` holds the letter counts of the current window; two strings of equal length are permutations of each other exactly when their counts match [Certain].

**Complexity.** Time O(26·n), space O(1) [Certain].

```python
class Solution:
    def checkInclusion(self, s1: str, s2: str) -> bool:
        m, n = len(s1), len(s2)
        if m > n:
            return False
        need, have = [0] * 26, [0] * 26
        for c in s1:
            need[ord(c) - 97] += 1
        for c in s2[:m]:
            have[ord(c) - 97] += 1
        if have == need:
            return True
        for i in range(m, n):
            have[ord(s2[i]) - 97] += 1
            have[ord(s2[i - m]) - 97] -= 1
            if have == need:
                return True
        return False
```

## Approach 2: Fixed window with a count of matching letters
**Idea.** Track `matches`, the number of letters (out of 26) whose window count equals `s1`'s; each slide changes at most two letters, so `matches` is updated in O(1) and the window is a hit when it reaches 26.

**Why it works.** Invariant: `matches = #{c : have[c] == need[c]}`. Changing one count can only flip that letter's equality, so adjusting `matches` before and after each change keeps it exact [Certain].

**Complexity.** Time O(n + 26), space O(1) [Certain]. Strictly linear; worth it when the alphabet is large.

```python
class Solution:
    def checkInclusion(self, s1: str, s2: str) -> bool:
        m, n = len(s1), len(s2)
        if m > n:
            return False
        need, have = [0] * 26, [0] * 26
        for c in s1:
            need[ord(c) - 97] += 1
        for c in s2[:m]:
            have[ord(c) - 97] += 1
        matches = sum(1 for i in range(26) if have[i] == need[i])

        def change(i, d):
            nonlocal matches
            if have[i] == need[i]:
                matches -= 1
            have[i] += d
            if have[i] == need[i]:
                matches += 1

        if matches == 26:
            return True
        for i in range(m, n):
            change(ord(s2[i]) - 97, 1)
            change(ord(s2[i - m]) - 97, -1)
            if matches == 26:
                return True
        return False
```

## Interview choice
Approach 1 [Likely]: comparing two 26-slot lists is O(26) and keeps the code short. Offer Approach 2 when the interviewer asks to remove the alphabet factor, and say the invariant on `matches`.
