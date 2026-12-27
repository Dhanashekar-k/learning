# Second Highest Occurring Element: solutions

[Second Highest Occurring Element (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/second-highest-occurring-element?category=basic-hashing&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Count each distinct value with list.count.

**Complexity.** Time O(n · d), space O(d) [Certain].

```python
class Solution:
    def secondMostFrequentElement(self, nums: List[int]) -> int:
        freq = {v: nums.count(v) for v in set(nums)}
        levels = sorted(set(freq.values()), reverse=True)
        if len(levels) < 2:
            return -1
        return min(v for v, f in freq.items() if f == levels[1])
```

## Approach 1: One counting pass
**Idea.** A frequency dict, then the top two distinct frequencies. Counting is taught on Day 3.

**Why it works.** The dict holds every value's exact count; the second highest distinct count and the smallest value holding it follow directly [Certain].

**Complexity.** Time O(n), space O(d) [Certain].

```python
class Solution:
    def secondMostFrequentElement(self, nums: List[int]) -> int:
        freq = {}
        for x in nums:
            freq[x] = freq.get(x, 0) + 1
        f1 = f2 = 0
        for f in freq.values():
            if f > f1:
                f1, f2 = f, f1
            elif f1 > f > f2:
                f2 = f
        if f2 == 0:
            return -1
        return min(v for v, f in freq.items() if f == f2)
```

## Interview choice
Approach 1 [Likely]; state the tie rule you assume.
