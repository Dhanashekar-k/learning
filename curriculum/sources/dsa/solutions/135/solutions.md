# 135. Candy: solutions

[LeetCode 135](https://leetcode.com/problems/candy/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Relax until stable.

**Complexity.** Time O(n²), space O(n) [Certain].

```python
class Solution:
    def candy(self, ratings: List[int]) -> int:
        n = len(ratings)
        c = [1] * n
        changed = True
        while changed:
            changed = False
            for i in range(n):
                if i > 0 and ratings[i] > ratings[i - 1] and c[i] <= c[i - 1]:
                    c[i] = c[i - 1] + 1
                    changed = True
                if i + 1 < n and ratings[i] > ratings[i + 1] and c[i] <= c[i + 1]:
                    c[i] = c[i + 1] + 1
                    changed = True
        return sum(c)
```

## Approach 1: Two passes
**Idea.** Left constraints, then right constraints. Greedy is taught on Day 32.

**Why it works.** Any valid assignment needs at least left[i] (the increasing run ending at i from the left) and right[i]; the max of the two satisfies both neighbour rules, so it is valid and minimal [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def candy(self, ratings: List[int]) -> int:
        n = len(ratings)
        c = [1] * n
        for i in range(1, n):
            if ratings[i] > ratings[i - 1]:
                c[i] = c[i - 1] + 1
        for i in range(n - 2, -1, -1):
            if ratings[i] > ratings[i + 1] and c[i] <= c[i + 1]:
                c[i] = c[i + 1] + 1
        return sum(c)
```

## Interview choice
Approach 1 [Likely].
