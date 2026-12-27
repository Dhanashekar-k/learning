# 2559. Count Vowel Strings in Ranges: solutions

[LeetCode 2559](https://leetcode.com/problems/count-vowel-strings-in-ranges/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Scan each range.

**Complexity.** Time O(n · q), space O(1) [Certain].

```python
class Solution:
    def vowelStrings(self, words: List[str], queries: List[List[int]]) -> List[int]:
        V = set("aeiou")
        return [sum(1 for w in words[l:r + 1] if w[0] in V and w[-1] in V) for l, r in queries]
```

## Approach 1: Prefix counts
**Idea.** Count qualifying words in every prefix. Taught on Day 6.

**Why it works.** The count in words[l..r] is the count in the first r + 1 words minus the count in the first l words [Certain].

**Complexity.** Time O(n + q), space O(n) [Certain].

```python
class Solution:
    def vowelStrings(self, words: List[str], queries: List[List[int]]) -> List[int]:
        V = set("aeiou")
        P = [0]
        for w in words:
            P.append(P[-1] + (w[0] in V and w[-1] in V))
        return [P[r + 1] - P[l] for l, r in queries]
```

## Interview choice
Approach 1 [Likely].
