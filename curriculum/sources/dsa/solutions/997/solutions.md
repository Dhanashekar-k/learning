# 997. Find the Town Judge: solutions

[LeetCode 997](https://leetcode.com/problems/find-the-town-judge/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Check every candidate against all pairs.

**Complexity.** Time O(n² · t), space O(1) [Certain].

```python
class Solution:
    def findJudge(self, n: int, trust: List[List[int]]) -> int:
        for c in range(1, n + 1):
            if all(a != c for a, _ in trust) and all(any(a == p and b == c for a, b in trust) for p in range(1, n + 1) if p != c):
                return c
        return -1
```

## Approach 1: In-degree minus out-degree
**Idea.** One score per person. Degrees on adjacency data are taught on Day 24.

**Why it works.** Pairs are distinct, so a score of n − 1 needs all n − 1 others trusting p and p trusting nobody, which is the definition of the judge [Certain].

**Complexity.** Time O(n + t), space O(n) [Certain].

```python
class Solution:
    def findJudge(self, n: int, trust: List[List[int]]) -> int:
        score = [0] * (n + 1)
        for a, b in trust:
            score[a] -= 1
            score[b] += 1
        for p in range(1, n + 1):
            if score[p] == n - 1:
                return p
        return -1
```

## Interview choice
Approach 1 [Likely].
