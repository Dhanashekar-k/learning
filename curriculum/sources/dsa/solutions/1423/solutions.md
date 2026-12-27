# 1423. Maximum Points You Can Obtain from Cards: solutions

[LeetCode 1423](https://leetcode.com/problems/maximum-points-you-can-obtain-from-cards/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Take from either end, k times, all choices.

**Complexity.** Time O(2^k), space O(k) recursion [Certain].

```python
class Solution:
    def maxScore(self, cardPoints: List[int], k: int) -> int:
        def go(lo, hi, left):
            if left == 0:
                return 0
            return max(cardPoints[lo] + go(lo + 1, hi, left - 1), cardPoints[hi] + go(lo, hi - 1, left - 1))
        return go(0, len(cardPoints) - 1, k)
```

## Approach 1: Slide the split from all-left to all-right
**Idea.** Start with the first k cards and move one card at a time from the left part to the right end. Sliding windows are taught on Day 5.

**Why it works.** Any pick sequence takes some i cards from the left and k − i from the right, and the total depends only on i; the loop visits every i from k down to 0 [Certain].

**Complexity.** Time O(k), space O(1) [Certain].

```python
class Solution:
    def maxScore(self, cardPoints: List[int], k: int) -> int:
        n = len(cardPoints)
        cur = best = sum(cardPoints[:k])
        for i in range(1, k + 1):
            cur += cardPoints[n - i] - cardPoints[k - i]
            if cur > best:
                best = cur
        return best
```

## Approach 2: Total minus the smallest window of length n − k
**Idea.** The untaken cards are a contiguous window of length n − k; minimise its sum.

**Why it works.** Taking i from the left and k − i from the right leaves exactly the window starting at i of length n − k, and every such window corresponds to one split [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def maxScore(self, cardPoints: List[int], k: int) -> int:
        n = len(cardPoints)
        w = n - k
        total = sum(cardPoints)
        if w == 0:
            return total
        cur = low = sum(cardPoints[:w])
        for i in range(w, n):
            cur += cardPoints[i] - cardPoints[i - w]
            if cur < low:
                low = cur
        return total - low
```

## Interview choice
Either [Likely]; Approach 2 is the cleaner way to explain why only splits matter.
