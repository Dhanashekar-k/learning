# Number of Substrings Containing All Three Characters: solutions

[Number of Substrings Containing All Three Characters (LeetCode 1358, Striver A2Z item)](https://leetcode.com/problems/number-of-substrings-containing-all-three-characters/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** For each start, find the first end where all three appear; count all ends from there.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def numberOfSubstrings(self, s: str) -> int:
        n, total = len(s), 0
        for i in range(n):
            seen = set()
            for j in range(i, n):
                seen.add(s[j])
                if len(seen) == 3:
                    total += n - j
                    break
        return total
```

## Approach 1: Last-seen indices per end
**Idea.** Count starts for each end in O(1).

**Why it works.** s[l..r] contains a letter exactly when that letter's last occurrence up to r is at or after l; so all three are present exactly when l ≤ min(last), giving min(last) + 1 starts [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def numberOfSubstrings(self, s: str) -> int:
        last = {"a": -1, "b": -1, "c": -1}
        total = 0
        for r, ch in enumerate(s):
            last[ch] = r
            total += min(last.values()) + 1
        return total
```

## Approach 2: Sliding window counting minimal windows
**Idea.** Shrink the left edge while the window still has all three; every start before l pairs with r. Taught on Day 5.

**Why it works.** After shrinking, l is the smallest start for which s[l..r] lacks a letter, so starts 0..l − 1 are exactly the valid ones for end r [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def numberOfSubstrings(self, s: str) -> int:
        count = {"a": 0, "b": 0, "c": 0}
        l = total = 0
        for ch in s:
            count[ch] += 1
            while count["a"] and count["b"] and count["c"]:
                count[s[l]] -= 1
                l += 1
            total += l
        return total
```

## Interview choice
Approach 1 [Likely]; Approach 2 is the general window pattern.
