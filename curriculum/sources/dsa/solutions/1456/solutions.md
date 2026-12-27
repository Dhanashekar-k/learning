# 1456. Maximum Number of Vowels in a Substring of Given Length: solutions

[LeetCode 1456](https://leetcode.com/problems/maximum-number-of-vowels-in-a-substring-of-given-length/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Count vowels in every window.

**Complexity.** Time O(n·k), space O(1) [Certain].

```python
class Solution:
    def maxVowels(self, s: str, k: int) -> int:
        v = set("aeiou")
        return max(sum(c in v for c in s[i:i + k]) for i in range(len(s) - k + 1))
```

## Approach 1: Fixed-size sliding window
**Idea.** Maintain the window's vowel count as it slides. Taught on Day 5.

**Why it works.** Invariant: after step i, `cnt` is the number of vowels in `s[i − k + 1 .. i]`, because each step adds the entering character's contribution and removes the leaving one's [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def maxVowels(self, s: str, k: int) -> int:
        v = set("aeiou")
        cnt = sum(c in v for c in s[:k])
        best = cnt
        for i in range(k, len(s)):
            cnt += (s[i] in v) - (s[i - k] in v)
            if cnt > best:
                best = cnt
                if best == k:
                    break
        return best
```

## Approach 2: Prefix counts of vowels
**Idea.** `pre[i]` = vowels in `s[:i]`; each window's count is `pre[i + k] − pre[i]`. Prefix sums are taught on Day 6.

**Why it works.** The difference of two prefixes counts exactly the characters between them [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def maxVowels(self, s: str, k: int) -> int:
        pre = [0]
        for c in s:
            pre.append(pre[-1] + (c in "aeiou"))
        return max(pre[i + k] - pre[i] for i in range(len(s) - k + 1))
```

## Interview choice
Approach 1 [Likely]; mention the early exit when the window is all vowels.
