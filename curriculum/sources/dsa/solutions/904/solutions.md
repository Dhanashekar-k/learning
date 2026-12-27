# 904. Fruit Into Baskets: solutions

[LeetCode 904](https://leetcode.com/problems/fruit-into-baskets/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Extend from every start.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def totalFruit(self, fruits: List[int]) -> int:
        best = 0
        for i in range(len(fruits)):
            types = set()
            for j in range(i, len(fruits)):
                types.add(fruits[j])
                if len(types) > 2:
                    break
                best = max(best, j - i + 1)
        return best
```

## Approach 1: Sliding window with type counts
**Idea.** Grow on the right, shrink on the left. Sliding windows are taught on Day 5.

**Why it works.** For each right end r, the window is the longest one ending at r with at most two types: shrinking stops at the first l that restores the condition, and any longer window ending at r would contain three types [Certain].

**Complexity.** Time O(n), space O(1) (at most three keys) [Certain].

```python
class Solution:
    def totalFruit(self, fruits: List[int]) -> int:
        count = {}
        l = best = 0
        for r, f in enumerate(fruits):
            count[f] = count.get(f, 0) + 1
            while len(count) > 2:
                g = fruits[l]
                count[g] -= 1
                if count[g] == 0:
                    del count[g]
                l += 1
            best = max(best, r - l + 1)
        return best
```

## Interview choice
Approach 1 [Likely]; it is 'longest substring with at most K distinct' with K = 2.
