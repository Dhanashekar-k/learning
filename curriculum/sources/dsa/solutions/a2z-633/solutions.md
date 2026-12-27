# Longest Bitonic Subsequence: solutions

[Longest Bitonic Subsequence](https://www.geeksforgeeks.org/problems/longest-bitonic-subsequence0824/1) (GeeksforGeeks) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

Definition: strictly increasing, then strictly decreasing, either part possibly empty. The signature `longestBitonicSequence(self, nums)` is chosen here [Unclear].

## Brute force
**Idea.** Every subsequence, tested for the bitonic shape.

**Complexity.** Time O(2^n · n), space O(n) [Certain].

```python
class Solution:
    def longestBitonicSequence(self, nums: List[int]) -> int:
        n, best = len(nums), 0
        for mask in range(1, 1 << n):
            seq = [nums[i] for i in range(n) if mask >> i & 1]
            p = 0
            while p + 1 < len(seq) and seq[p] < seq[p + 1]:
                p += 1
            while p + 1 < len(seq) and seq[p] > seq[p + 1]:
                p += 1
            if p == len(seq) - 1:
                best = max(best, len(seq))
        return best
```

## Approach 1: Two O(n^2) LIS tables
**Idea.** Longest increasing ending at i, longest decreasing starting at i. LIS DP is taught on Day 30.

**Why it works.** A bitonic subsequence with peak at i is an increasing subsequence ending at i followed by a decreasing one starting at i, sharing i, and the two parts can be chosen independently because one lies left of i and the other right [Certain].

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def longestBitonicSequence(self, nums: List[int]) -> int:
        n = len(nums)
        inc = [1] * n
        dec = [1] * n
        for i in range(n):
            for j in range(i):
                if nums[j] < nums[i] and inc[j] + 1 > inc[i]:
                    inc[i] = inc[j] + 1
        for i in range(n - 1, -1, -1):
            for j in range(i + 1, n):
                if nums[j] < nums[i] and dec[j] + 1 > dec[i]:
                    dec[i] = dec[j] + 1
        return max(inc[i] + dec[i] - 1 for i in range(n))
```

## Approach 2: Patience sorting from both sides
**Idea.** The same two tables in O(n log n): the position where each value lands in the patience tails is the length of the longest increasing subsequence ending there. Taught on Day 44.

**Why it works.** In patience sorting with bisect_left, after placing x at index p, the tails up to p certify an increasing subsequence of length p + 1 ending with x, and no longer one ends at x [Certain]. Running it on the reversed array gives dec.

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
from bisect import bisect_left

class Solution:
    def longestBitonicSequence(self, nums: List[int]) -> int:
        def ending_lengths(a):
            tails, out = [], []
            for x in a:
                p = bisect_left(tails, x)
                if p == len(tails):
                    tails.append(x)
                else:
                    tails[p] = x
                out.append(p + 1)
            return out

        inc = ending_lengths(nums)
        dec = ending_lengths(nums[::-1])[::-1]
        return max(i + d - 1 for i, d in zip(inc, dec))
        # Variant requiring both parts non-empty: max((i + d - 1 for i, d in zip(inc, dec) if i > 1 and d > 1), default=0)
```

## Interview choice
Approach 1 unless n is large; mention Approach 2 [Likely].
