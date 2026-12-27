# Sum of Highest and Lowest Frequency: solutions

[Sum of Highest and Lowest Frequency (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/sum-of-highest-and-lowest-frequency?category=basic-hashing&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** list.count per distinct value.

**Complexity.** Time O(n · d), space O(d) [Certain].

```python
class Solution:
    def sumHighestAndLowestFrequency(self, nums: List[int]) -> int:
        counts = [nums.count(v) for v in set(nums)]
        return max(counts) + min(counts)
```

## Approach 1: One counting pass
**Idea.** A frequency dict. Counting is taught on Day 3.

**Why it works.** The dict holds the exact count of every value that appears [Certain].

**Complexity.** Time O(n), space O(d) [Certain].

```python
class Solution:
    def sumHighestAndLowestFrequency(self, nums: List[int]) -> int:
        freq = {}
        for x in nums:
            freq[x] = freq.get(x, 0) + 1
        return max(freq.values()) + min(freq.values())
```

## Interview choice
Approach 1 [Likely].
