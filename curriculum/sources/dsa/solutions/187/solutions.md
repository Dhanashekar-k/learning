# 187. Repeated DNA Sequences: solutions

[LeetCode 187](https://leetcode.com/problems/repeated-dna-sequences/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Sequences may be returned in any order; the checker sorts them.

## Brute force
**Idea.** Compare every window with every later window.

**Complexity.** Time O(n^2 · 10), space O(output) [Certain].

```python
class Solution:
    def findRepeatedDnaSequences(self, s: str) -> List[str]:
        out = []
        for i in range(len(s) - 9):
            w = s[i:i + 10]
            if w not in out and any(s[j:j + 10] == w for j in range(i + 1, len(s) - 9)):
                out.append(w)
        return out
```

## Approach 1: Set of seen windows
**Idea.** Slice each window and track seen and reported windows. Hashing is taught on Day 3.

**Why it works.** A window is reported exactly at its second occurrence, so each repeated sequence appears once [Certain].

**Complexity.** Time O(10 n), space O(10 n) [Certain].

```python
class Solution:
    def findRepeatedDnaSequences(self, s: str) -> List[str]:
        seen, out = set(), set()
        for i in range(len(s) - 9):
            w = s[i:i + 10]
            if w in seen:
                out.add(w)
            else:
                seen.add(w)
        return list(out)
```

## Approach 2: 2-bit rolling code
**Idea.** Encode A, C, G, T as 0..3; a window is a 20-bit integer updated in O(1). Bit tricks are taught on Day 36, rolling encodings on Day 37.

**Why it works.** Four letters need exactly 2 bits each, so the 20-bit code identifies a window uniquely (no collisions); shifting in the new letter and masking drops the oldest [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def findRepeatedDnaSequences(self, s: str) -> List[str]:
        if len(s) < 11:
            return []
        val = {"A": 0, "C": 1, "G": 2, "T": 3}
        mask = (1 << 20) - 1
        code = 0
        seen, done, out = set(), set(), []
        for i, c in enumerate(s):
            code = ((code << 2) | val[c]) & mask
            if i >= 9:
                if code in seen:
                    if code not in done:
                        done.add(code)
                        out.append(s[i - 9:i + 1])
                else:
                    seen.add(code)
        return out
```

## Interview choice
Approach 1 [Likely]; Approach 2 if asked to cut memory or avoid string hashing.
