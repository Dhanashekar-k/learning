# Print Longest Increasing Subsequence: solutions

[Print Longest Increasing Subsequence](https://takeuforward.org/practice/dsa/print-longest-increasing-subsequence?category=lis-dp&source=strivers-a2z-dsa-sheet) (takeUforward) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

Any longest strictly increasing subsequence is accepted; the checker validates order, strictness, membership and length. The signature `longestIncreasingSubsequence(self, arr)` is chosen here [Unclear].

## Brute force
**Idea.** Every subsequence; keep a longest increasing one.

**Complexity.** Time O(2^n · n), space O(n) [Certain].

```python
class Solution:
    def longestIncreasingSubsequence(self, arr: List[int]) -> List[int]:
        n, best = len(arr), []
        for mask in range(1, 1 << n):
            seq = [arr[i] for i in range(n) if mask >> i & 1]
            if len(seq) > len(best) and all(a < b for a, b in zip(seq, seq[1:])):
                best = seq
        return best
```

## Approach 1: O(n^2) DP with parent pointers
**Idea.** Best length and predecessor per end index. LIS DP is taught on Day 30.

**Why it works.** length[i] is the LIS length ending at i by the standard recurrence, and parent[i] records a j achieving it, so the chain i, parent[i], parent[parent[i]], … is strictly decreasing in value going back and has length length[i] [Certain].

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def longestIncreasingSubsequence(self, arr: List[int]) -> List[int]:
        n = len(arr)
        length, parent = [1] * n, [-1] * n
        for i in range(n):
            for j in range(i):
                if arr[j] < arr[i] and length[j] + 1 > length[i]:
                    length[i], parent[i] = length[j] + 1, j
        i = max(range(n), key=length.__getitem__)
        out = []
        while i != -1:
            out.append(arr[i])
            i = parent[i]
        return out[::-1]
```

## Approach 2: Patience sorting with index parents
**Idea.** Keep, for each tail position, the index of the element there; each placed element's parent is the index at the previous position. Patience sorting is taught on Day 44.

**Why it works.** When x lands at position p, the element currently at position p − 1 came earlier and is smaller (bisect_left), so x extends a chain of length p ending there; the final tail index of the last position therefore heads a chain of maximum length [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
from bisect import bisect_left

class Solution:
    def longestIncreasingSubsequence(self, arr: List[int]) -> List[int]:
        tails, tail_idx, parent = [], [], [-1] * len(arr)
        for i, x in enumerate(arr):
            p = bisect_left(tails, x)
            if p:
                parent[i] = tail_idx[p - 1]
            if p == len(tails):
                tails.append(x)
                tail_idx.append(i)
            else:
                tails[p] = x
                tail_idx[p] = i
        out, i = [], tail_idx[-1]
        while i != -1:
            out.append(arr[i])
            i = parent[i]
        return out[::-1]
```

## Interview choice
Approach 1, then Approach 2 if n is large [Likely]; warn that `tails` itself is not the answer.
