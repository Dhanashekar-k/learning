# 1436. Destination City: solutions

[LeetCode 1436](https://leetcode.com/problems/destination-city/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Check each destination against every source.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def destCity(self, paths: List[List[str]]) -> str:
        for _, b in paths:
            if all(a != b for a, _ in paths):
                return b
        return ""
```

## Approach 1: Set of sources
**Idea.** A destination city is never a source. Hash sets are taught on Day 3.

**Why it works.** In a line of cities every city but the last has an outgoing path, so the last is the only `to` value absent from the sources [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def destCity(self, paths: List[List[str]]) -> str:
        sources = {a for a, _ in paths}
        for _, b in paths:
            if b not in sources:
                return b
        return ""
```

## Interview choice
Approach 1 [Likely].
