# 1207. Unique Number of Occurrences: solutions

[LeetCode 1207](https://leetcode.com/problems/unique-number-of-occurrences/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Count each distinct value with `list.count`, then compare every pair of counts.

**Complexity.** Time O(n·d + d^2) for d distinct values, O(n^2) in the worst case; space O(d) [Certain].

```python
class Solution:
    def uniqueOccurrences(self, arr: List[int]) -> bool:
        values = list(dict.fromkeys(arr))          # distinct values, first-seen order
        counts = [arr.count(v) for v in values]
        for i in range(len(counts)):
            for j in range(i + 1, len(counts)):
                if counts[i] == counts[j]:
                    return False
        return True
```

## Approach 1: Frequency map and a set of counts
**Idea.** Count in one pass, then compare the number of distinct counts with the number of distinct values. Taught on Day 3.

**Why it works.** After the pass, `freq[v]` is the number of occurrences of `v` for every distinct `v`. A set keeps one copy of each count, so it is smaller than the map exactly when two values share a count [Certain].

**Complexity.** Time O(n), space O(d) [Certain].

```python
from collections import Counter

class Solution:
    def uniqueOccurrences(self, arr: List[int]) -> bool:
        freq = Counter(arr)
        return len(set(freq.values())) == len(freq)
```

## Approach 2: Counting arrays over the value range
**Idea.** Values lie in [-1000, 1000], so count into a list of 2001 slots (offset by 1000), then mark each count in a second list of n + 1 flags; a flag already set means a tie.

**Why it works.** Same invariant as Approach 1, with list indices instead of hashing: `cnt[v + 1000]` is the frequency of `v`, and `used[c]` records whether some earlier value already had count `c` [Certain].

**Complexity.** Time O(n + R) with R = 2001, space O(R + n) [Certain]. No hashing at all; this is what you would write in a language without a convenient hash map.

```python
class Solution:
    def uniqueOccurrences(self, arr: List[int]) -> bool:
        cnt = [0] * 2001
        for x in arr:
            cnt[x + 1000] += 1
        used = [False] * (len(arr) + 1)
        for c in cnt:
            if c:
                if used[c]:
                    return False
                used[c] = True
        return True
```

## Approach 3: Sort, then measure runs
**Idea.** After sorting, equal values are adjacent; the length of each run is that value's count. Collect run lengths in a set and fail on a repeat. Sorting is taught on Day 13 (Python's `sort` from Day 1).

**Why it works.** In sorted order every distinct value occupies one contiguous run, so run lengths are exactly the frequencies [Certain].

**Complexity.** Time O(n log n), space O(n) for the sorted copy [Certain].

```python
class Solution:
    def uniqueOccurrences(self, arr: List[int]) -> bool:
        a = sorted(arr)
        seen = set()
        i = 0
        while i < len(a):
            j = i
            while j < len(a) and a[j] == a[i]:
                j += 1
            if j - i in seen:
                return False
            seen.add(j - i)
            i = j
        return True
```

## Interview choice
Approach 1 [Likely]: two lines, linear, and the reasoning ("a set is smaller than the map exactly when counts collide") is easy to say aloud. Offer Approach 2 if asked to avoid hashing; it relies on the stated value range, so say that assumption explicitly.
