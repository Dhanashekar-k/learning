# 1044. Longest Duplicate Substring: solutions

[LeetCode 1044](https://leetcode.com/problems/longest-duplicate-substring/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Any longest duplicate is accepted; the checker verifies the length and that it occurs twice.

## Brute force
**Idea.** Sets of substrings by length, longest first.

**Complexity.** Time O(n³), space O(n²) [Certain].

```python
class Solution:
    def longestDupSubstring(self, s: str) -> str:
        n = len(s)
        for L in range(n - 1, 0, -1):
            seen = set()
            for i in range(n - L + 1):
                t = s[i:i + L]
                if t in seen:
                    return t
                seen.add(t)
        return ""
```

## Approach 1: Binary search on length with rolling hashes
**Idea.** Monotone feasibility plus O(n) checks. Rolling hash is taught on Day 37, binary search on Day 11.

**Why it works.** Feasibility is monotone in L, so binary search finds the largest feasible L; each check hashes all length-L windows in O(n) and verifies equal hashes by direct comparison [Certain].

**Complexity.** Time O(n log n) expected, space O(n) [Certain].

```python
class Solution:
    def longestDupSubstring(self, s: str) -> str:
        n = len(s)
        MOD, B = (1 << 61) - 1, 131
        h = [0] * (n + 1)
        pw = [1] * (n + 1)
        for i, ch in enumerate(s):
            h[i + 1] = (h[i] * B + ord(ch)) % MOD
            pw[i + 1] = pw[i] * B % MOD

        def find(L):
            seen = {}
            pL = pw[L]
            for i in range(n - L + 1):
                v = (h[i + L] - h[i] * pL) % MOD
                for j in seen.get(v, ()):
                    if s[j:j + L] == s[i:i + L]:
                        return i
                seen.setdefault(v, []).append(i)
            return -1

        lo, hi, best = 1, n - 1, ""
        while lo <= hi:
            mid = (lo + hi) // 2
            i = find(mid)
            if i >= 0:
                best = s[i:i + mid]
                lo = mid + 1
            else:
                hi = mid - 1
        return best
```

## Interview choice
Approach 1 [Likely]; mention suffix arrays as the deterministic alternative.
