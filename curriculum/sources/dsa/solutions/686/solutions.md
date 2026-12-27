# 686. Repeated String Match: solutions

[LeetCode 686](https://leetcode.com/problems/repeated-string-match/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Increase k up to the safe bound and test with a naive matcher.

**Complexity.** Time O(k^2 · |a| · |b|) worst case, space O(k·|a|) [Certain].

```python
class Solution:
    def repeatedStringMatch(self, a: str, b: str) -> int:
        def naive_in(text, pat):
            for i in range(len(text) - len(pat) + 1):
                if text[i:i + len(pat)] == pat:
                    return True
            return False

        for k in range(1, len(b) // len(a) + 3):
            if naive_in(a * k, b):
                return k
        return -1
```

## Approach 1: Check q and q + 1 copies
**Idea.** Only two counts can work.

**Why it works.** If b occurs in some repetition, shifting the occurrence by whole copies of a moves its start into the first copy (offset s < |a|). It then ends before position s + |b| < |a| + |b| ≤ (q + 1)|a|, so q + 1 copies suffice; fewer than q copies are too short [Certain]. Python's `in` is fast in practice, not guaranteed linear [Likely].

**Complexity.** Time O(|a| + |b|) typical, space O(|a| + |b|) [Likely].

```python
class Solution:
    def repeatedStringMatch(self, a: str, b: str) -> int:
        q = -(-len(b) // len(a))
        if b in a * q:
            return q
        if b in a * (q + 1):
            return q + 1
        return -1
```

## Approach 2: KMP over the virtual repetition
**Idea.** Run KMP for b over a indexed cyclically, for at most |a| + |b| characters. KMP is taught on Day 37.

**Why it works.** By the argument above, an occurrence (if any) ends within the first |a| + |b| characters of the infinite repetition; KMP finds the first occurrence's end e, and the copies needed are ⌈(e + 1) / |a|⌉ [Certain].

**Complexity.** Time O(|a| + |b|), space O(|b|) [Certain].

```python
class Solution:
    def repeatedStringMatch(self, a: str, b: str) -> int:
        m = len(b)
        pi = [0] * m
        k = 0
        for q in range(1, m):
            while k and b[q] != b[k]:
                k = pi[k - 1]
            if b[q] == b[k]:
                k += 1
            pi[q] = k
        j = 0
        for i in range(len(a) + m):
            c = a[i % len(a)]
            while j and c != b[j]:
                j = pi[j - 1]
            if c == b[j]:
                j += 1
                if j == m:
                    return i // len(a) + 1
        return -1
```

## Interview choice
Approach 1 [Likely], with the "start inside the first copy" bound as its proof.
