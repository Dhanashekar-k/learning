# Longest Substring With At Most K Distinct Characters: solutions

[Longest Substring with At Most K Distinct Characters (LeetCode 340, Striver A2Z item)](https://leetcode.com/problems/longest-substring-with-at-most-k-distinct-characters/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Extend from every start.

**Complexity.** Time O(n^2), space O(alphabet) [Certain].

```python
class Solution:
    def lengthOfLongestSubstringKDistinct(self, s: str, k: int) -> int:
        best = 0
        for i in range(len(s)):
            seen = set()
            for j in range(i, len(s)):
                seen.add(s[j])
                if len(seen) > k:
                    break
                best = max(best, j - i + 1)
        return best
```

## Approach 1: Sliding window with character counts
**Idea.** Grow right, shrink left past k distinct. Taught on Day 5.

**Why it works.** For each r the window is the longest valid one ending at r, by the same argument as Fruit Into Baskets with K = k [Certain].

**Complexity.** Time O(n), space O(k) [Certain].

```python
class Solution:
    def lengthOfLongestSubstringKDistinct(self, s: str, k: int) -> int:
        count = {}
        l = best = 0
        for r, c in enumerate(s):
            count[c] = count.get(c, 0) + 1
            while len(count) > k:
                d = s[l]
                count[d] -= 1
                if count[d] == 0:
                    del count[d]
                l += 1
            best = max(best, r - l + 1)
        return best
```

## Interview choice
Approach 1 [Likely].
