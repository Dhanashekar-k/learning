# 1014. Best Sightseeing Pair: solutions

[LeetCode 1014](https://leetcode.com/problems/best-sightseeing-pair/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every pair i < j.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def maxScoreSightseeingPair(self, values: List[int]) -> int:
        n = len(values)
        return max(values[i] + values[j] + i - j for i in range(n) for j in range(i + 1, n))
```

## Approach 1: Running maximum of values[i] + i
**Idea.** Separate the score into an i term and a j term. Running maxima are practised on Day 30.

**Why it works.** For a fixed j, the score is (values[j] − j) plus values[i] + i, maximised by the best earlier i, which the running maximum holds [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def maxScoreSightseeingPair(self, values: List[int]) -> int:
        best_i, ans = values[0], 0
        for j in range(1, len(values)):
            v = values[j]
            if best_i + v - j > ans:
                ans = best_i + v - j
            if v + j > best_i:
                best_i = v + j
        return ans
```

## Interview choice
Approach 1 [Likely].
