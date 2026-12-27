# 1649. Create Sorted Array through Instructions: solutions

[LeetCode 1649](https://leetcode.com/problems/create-sorted-array-through-instructions/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Scan earlier values.

**Complexity.** Time O(n²), space O(n) [Certain].

```python
class Solution:
    def createSortedArray(self, instructions: List[int]) -> int:
        cost = 0
        for k, x in enumerate(instructions):
            prev = instructions[:k]
            cost += min(sum(1 for v in prev if v < x), sum(1 for v in prev if v > x))
        return cost % (10 ** 9 + 7)
```

## Approach 1: Fenwick tree over values
**Idea.** Frequency prefix sums. Taught on Day 41.

**Why it works.** prefix(x − 1) counts earlier values below x and k − prefix(x) counts those above, by the definition of the frequency table [Certain].

**Complexity.** Time O(n log V), space O(V) [Certain].

```python
class Solution:
    def createSortedArray(self, instructions: List[int]) -> int:
        M = max(instructions)
        tree = [0] * (M + 1)
        cost = 0
        for k, x in enumerate(instructions):
            i, less = x - 1, 0
            while i > 0:
                less += tree[i]
                i -= i & -i
            i, upto = x, 0
            while i > 0:
                upto += tree[i]
                i -= i & -i
            cost += min(less, k - upto)
            i = x
            while i <= M:
                tree[i] += 1
                i += i & -i
        return cost % (10 ** 9 + 7)
```

## Interview choice
Approach 1 [Likely].
