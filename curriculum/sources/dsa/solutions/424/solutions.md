# 424. Longest Repeating Character Replacement: solutions

[LeetCode 424](https://leetcode.com/problems/longest-repeating-character-replacement/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** For each start, extend with incremental counts while `length − maxCount ≤ k`.

**Complexity.** Time O(n^2), space O(26) [Certain].

```python
class Solution:
    def characterReplacement(self, s: str, k: int) -> int:
        n = len(s)
        best = 0
        for i in range(n):
            cnt = [0] * 26
            top = 0
            for j in range(i, n):
                c = ord(s[j]) - 65
                cnt[c] += 1
                top = max(top, cnt[c])
                if j - i + 1 - top > k:
                    break
                best = max(best, j - i + 1)
        return best
```

## Approach 1: Sliding window with the exact maximum
**Idea.** Shrink while the window needs more than k changes, recomputing the maximum count over 26 letters. Taught on Day 5.

**Why it works.** Shrinking from the left lowers the length by one and the largest count by at most one, so `length − maxCount` never increases as the window shrinks: validity is monotone in the left edge. The left edge moves only while the window is invalid, so after shrinking `[l, r]` is the longest valid window ending at `r` [Certain].

**Complexity.** Time O(26·n), space O(26) [Certain].

```python
class Solution:
    def characterReplacement(self, s: str, k: int) -> int:
        cnt = [0] * 26
        l = best = 0
        for r, ch in enumerate(s):
            cnt[ord(ch) - 65] += 1
            while (r - l + 1) - max(cnt) > k:
                cnt[ord(s[l]) - 65] -= 1
                l += 1
            best = max(best, r - l + 1)
        return best
```

## Approach 2: Non-shrinking window with a stale maximum
**Idea.** Keep `top`, the largest count ever seen in any window, and never decrease it. When the window becomes invalid, slide it (move `l` by one) instead of shrinking it, so its length never decreases; the final length is the answer.

**Why it works.** The answer only improves when some window has a larger count of one letter than any window before it (length ≤ top + k). The window's length is always `top + k` or smaller, and it grows exactly when a new `top` appears; a stale `top` can make the test say "valid" too late, but then the window just slides at its current length, which was already achieved by a valid window, so the recorded length is never an invalid answer [Certain].

**Complexity.** Time O(n), space O(26) [Certain].

```python
class Solution:
    def characterReplacement(self, s: str, k: int) -> int:
        cnt = [0] * 26
        l = top = 0
        for r, ch in enumerate(s):
            c = ord(ch) - 65
            cnt[c] += 1
            top = max(top, cnt[c])
            if (r - l + 1) - top > k:
                cnt[ord(s[l]) - 65] -= 1
                l += 1
        return len(s) - l
```

## Approach 3: One window per target letter
**Idea.** For each letter X, find the longest window with at most k characters that are not X (the "at most k bad elements" window, as in Max Consecutive Ones III). Take the best over all 26 letters.

**Why it works.** The optimal substring is made of some letter X; for that X, the longest window with at most k non-X characters is exactly that substring's length or longer [Certain].

**Complexity.** Time O(26·n), space O(1) [Certain]. Easiest to prove correct; slower in practice.

```python
class Solution:
    def characterReplacement(self, s: str, k: int) -> int:
        best = 0
        for x in set(s):
            l = bad = 0
            for r, ch in enumerate(s):
                if ch != x:
                    bad += 1
                while bad > k:
                    if s[l] != x:
                        bad -= 1
                    l += 1
                best = max(best, r - l + 1)
        return best
```

## Interview choice
Approach 1 [Likely]: O(26·n) is linear, and its proof is the plain monotone-window argument. If the interviewer asks for strict O(n), give Approach 2 and explain why the stale maximum is safe; that explanation is what they are testing.
