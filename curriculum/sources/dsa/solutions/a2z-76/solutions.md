# Kth element of 2 sorted arrays: solutions

[Kth element of 2 sorted arrays (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/kth-element-of-2-sorted-arrays?category=faqs&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Partial merge.

**Complexity.** Time O(k), space O(1) [Certain].

```python
class Solution:
    def kthElement(self, a: List[int], b: List[int], k: int) -> int:
        i = j = 0
        while True:
            if j == len(b) or (i < len(a) and a[i] <= b[j]):
                x = a[i]
                i += 1
            else:
                x = b[j]
                j += 1
            k -= 1
            if k == 0:
                return x
```

## Approach 1: Binary search on the partition
**Idea.** Choose how many of the first k come from a. Taught on Day 11.

**Why it works.** Taking the first i of a and the first k − i of b gives exactly the k smallest when every taken element is ≤ every untaken one, which reduces to the two cross comparisons. If a[i − 1] > b[k − i], too many come from a; if b[k − i − 1] > a[i], too few; so the valid i is found by binary search [Certain].

**Complexity.** Time O(log min(n, m)), space O(1) [Certain].

```python
class Solution:
    def kthElement(self, a: List[int], b: List[int], k: int) -> int:
        if len(a) > len(b):
            a, b = b, a
        n, m = len(a), len(b)
        lo, hi = max(0, k - m), min(k, n)
        NEG, POS = float("-inf"), float("inf")
        while lo <= hi:
            i = (lo + hi) // 2
            j = k - i
            a_left = a[i - 1] if i > 0 else NEG
            a_right = a[i] if i < n else POS
            b_left = b[j - 1] if j > 0 else NEG
            b_right = b[j] if j < m else POS
            if a_left > b_right:
                hi = i - 1
            elif b_left > a_right:
                lo = i + 1
            else:
                return max(a_left, b_left)
        return -1
```

## Interview choice
Approach 1 [Likely]; it is the core of Median of Two Sorted Arrays.
