# 93. Restore IP Addresses: solutions

[LeetCode 93](https://leetcode.com/problems/restore-ip-addresses/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Outputs may be in any order; the checker compares them sorted.

## Brute force
**Idea.** Try all triples of dot positions; validate the four parts.

**Complexity.** Time O(n^3), space O(1) besides the output [Certain].

```python
class Solution:
    def restoreIpAddresses(self, s: str) -> List[str]:
        def ok(p):
            return p != "" and (p == "0" or p[0] != "0") and int(p) <= 255

        n, out = len(s), []
        for a in range(1, n):
            for b in range(a + 1, n):
                for c in range(b + 1, n):
                    parts = [s[:a], s[a:b], s[b:c], s[c:]]
                    if all(len(p) <= 3 and ok(p) for p in parts):
                        out.append(".".join(parts))
        return out
```

## Approach 1: Backtracking over parts with length pruning
**Idea.** Place parts of length 1 to 3, skipping invalid parts and splits whose remainder cannot fit. Taught on Day 20.

**Why it works.** Every valid address is a sequence of four valid parts covering the string; the search enumerates such sequences, and the pruning only removes branches that cannot cover the remainder with the parts left [Certain].

**Complexity.** Time O(3^4) = O(1), space O(1) besides the output [Certain].

```python
class Solution:
    def restoreIpAddresses(self, s: str) -> List[str]:
        out, parts, n = [], [], len(s)

        def go(i):
            left = 4 - len(parts)
            if left == 0:
                if i == n:
                    out.append(".".join(parts))
                return
            if not left <= n - i <= 3 * left:
                return
            for length in range(1, 4):
                p = s[i:i + length]
                if len(p) < length or (length > 1 and p[0] == "0") or int(p) > 255:
                    break
                parts.append(p)
                go(i + length)
                parts.pop()

        go(0)
        return out
```

## Approach 2: Four nested lengths
**Idea.** Loop over part lengths a, b, c in 1..3 and set d = n − a − b − c; keep the split if d is 1..3 and all parts are valid.

**Why it works.** Every address is determined by its four part lengths; the loops try all 27 choices of the first three [Certain].

**Complexity.** Time O(1), space O(1) besides the output [Certain].

```python
class Solution:
    def restoreIpAddresses(self, s: str) -> List[str]:
        def ok(p):
            return (p == "0" or p[0] != "0") and int(p) <= 255

        n, out = len(s), []
        for a in range(1, 4):
            for b in range(1, 4):
                for c in range(1, 4):
                    d = n - a - b - c
                    if 1 <= d <= 3:
                        parts = [s[:a], s[a:a + b], s[a + b:a + b + c], s[a + b + c:]]
                        if all(ok(p) for p in parts):
                            out.append(".".join(parts))
        return out
```

## Interview choice
Approach 1 [Likely] to show backtracking with pruning; Approach 2 is a good sanity check that the search is constant-size.
