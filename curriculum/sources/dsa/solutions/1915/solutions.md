# 1915. Number of Wonderful Substrings: solutions

[LeetCode 1915](https://leetcode.com/problems/number-of-wonderful-substrings/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every start, extended with a running parity mask.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def wonderfulSubstrings(self, word: str) -> int:
        total = 0
        for i in range(len(word)):
            mask = 0
            for j in range(i, len(word)):
                mask ^= 1 << (ord(word[j]) - 97)
                if mask & (mask - 1) == 0:
                    total += 1
        return total
```

## Approach 1: Count prefix masks in a 1024-entry array
**Idea.** Pair each prefix with earlier prefixes whose mask differs in at most one bit. Prefix sums are taught on Day 6, bitmasks on Day 36.

**Why it works.** The parity mask of word[i..j − 1] is mask(j) XOR mask(i); it has at most one set bit exactly when mask(i) equals mask(j) or differs in one bit. Summing those counts over every j counts each wonderful substring once, at its right end [Certain].

**Complexity.** Time O(10 n), space O(1024) [Certain].

```python
class Solution:
    def wonderfulSubstrings(self, word: str) -> int:
        cnt = [0] * 1024
        cnt[0] = 1
        mask = total = 0
        for c in word:
            mask ^= 1 << (ord(c) - 97)
            total += cnt[mask]
            for b in range(10):
                total += cnt[mask ^ (1 << b)]
            cnt[mask] += 1
        return total
```

## Interview choice
Approach 1 [Likely]; it is "subarray sum equals k" with XOR and an at-most-one-bit target.
