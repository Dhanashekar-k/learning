# 205. Isomorphic Strings: solutions

[LeetCode 205](https://leetcode.com/problems/isomorphic-strings/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every pair of positions must agree on equal versus different.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def isIsomorphic(self, s: str, t: str) -> bool:
        n = len(s)
        for i in range(n):
            for j in range(i + 1, n):
                if (s[i] == s[j]) != (t[i] == t[j]):
                    return False
        return True
```

## Approach 1: Two maps
**Idea.** A forward and a backward character map. Hash maps are taught on Day 3.

**Why it works.** The strings are isomorphic exactly when the relation {(s[i], t[i])} is a bijection; the forward map forbids one letter going to two, the backward map forbids two letters going to one [Certain].

**Complexity.** Time O(n), space O(alphabet) [Certain].

```python
class Solution:
    def isIsomorphic(self, s: str, t: str) -> bool:
        fwd, bwd = {}, {}
        for a, b in zip(s, t):
            if fwd.get(a, b) != b or bwd.get(b, a) != a:
                return False
            fwd[a] = b
            bwd[b] = a
        return True
```

## Approach 2: First-occurrence signatures
**Idea.** Replace every character by the index of its first occurrence; isomorphic strings have equal signatures.

**Why it works.** Two positions share a character exactly when they share a first-occurrence index, so equal signatures mean the same equality pattern, which is the pair condition [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def isIsomorphic(self, s: str, t: str) -> bool:
        def sig(x):
            first = {}
            return [first.setdefault(c, i) for i, c in enumerate(x)]
        return sig(s) == sig(t)
```

## Interview choice
Approach 1 [Likely]; state why both directions are needed.
