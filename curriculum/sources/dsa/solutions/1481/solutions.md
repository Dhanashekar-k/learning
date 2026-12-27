# 1481. Least Number of Unique Integers after K Removals: solutions

[LeetCode 1481](https://leetcode.com/problems/least-number-of-unique-integers-after-k-removals/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every set of k positions to remove.

**Complexity.** Time O(C(n, k) · n), space O(n) [Certain].

```python
from itertools import combinations

class Solution:
    def findLeastNumOfUniqueInts(self, arr: List[int], k: int) -> int:
        n, best = len(arr), len(set(arr))
        for drop in combinations(range(n), k):
            gone = set(drop)
            best = min(best, len({arr[i] for i in range(n) if i not in gone}))
        return best
```

## Approach 1: Sort the counts, delete smallest first
**Idea.** Count, sort counts, spend k on whole values from the smallest count. Greedy is taught on Day 32.

**Why it works.** Deleting d distinct values costs at least the sum of the d smallest counts, so the d achievable by smallest-first is the largest possible; leftover removals go to copies of surviving values without changing the count [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
from collections import Counter

class Solution:
    def findLeastNumOfUniqueInts(self, arr: List[int], k: int) -> int:
        counts = sorted(Counter(arr).values())
        left = len(counts)
        for c in counts:
            if c > k:
                break
            k -= c
            left -= 1
        return left
```

## Approach 2: Bucket counts by frequency
**Idea.** Count how many values have each frequency f, then delete values from f = 1 upward. Counting is taught on Day 3.

**Why it works.** Same greedy as Approach 1; frequencies are at most n, so a bucket array replaces the sort [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
from collections import Counter

class Solution:
    def findLeastNumOfUniqueInts(self, arr: List[int], k: int) -> int:
        cnt = Counter(arr)
        freq = [0] * (len(arr) + 1)
        for c in cnt.values():
            freq[c] += 1
        left = len(cnt)
        for f in range(1, len(arr) + 1):
            if not freq[f]:
                continue
            take = min(freq[f], k // f)
            left -= take
            k -= take * f
            if take < freq[f]:
                break
        return left
```

## Interview choice
Approach 1 [Likely]; mention Approach 2 if asked for linear time.
