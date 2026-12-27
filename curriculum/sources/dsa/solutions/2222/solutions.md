# 2222. Number of Ways to Select Buildings: solutions

[LeetCode 2222](https://leetcode.com/problems/number-of-ways-to-select-buildings/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every triple.

**Complexity.** Time O(n^3), space O(1) [Certain].

```python
class Solution:
    def numberOfWays(self, s: str) -> int:
        n = len(s)
        return sum(1 for i in range(n) for j in range(i + 1, n) for k in range(j + 1, n)
                   if s[i] != s[j] != s[k])
```

## Approach 1: Fix the middle, multiply side counts
**Idea.** For each middle, opposite characters on the left times on the right. Prefix counts are taught on Day 6.

**Why it works.** A valid triple is determined by its middle j and an independent choice of one opposite character before j and one after j; the product counts these pairs exactly once [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def numberOfWays(self, s: str) -> int:
        total = [s.count("0"), s.count("1")]
        before = [0, 0]
        ans = 0
        for ch in s:
            c = ord(ch) - 48
            o = 1 - c
            ans += before[o] * (total[o] - before[o])
            before[c] += 1
        return ans
```

## Approach 2: Subsequence-count DP
**Idea.** Track counts of subsequences "0", "1", "01", "10" so far; each new character extends them. Subsequence DP is taught on Day 30.

**Why it works.** A new '0' completes every earlier "01" into "010" and extends every earlier "1" into "10"; symmetrically for '1'. Each subsequence is counted once, at its last character [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def numberOfWays(self, s: str) -> int:
        z = o = zo = oz = ans = 0
        for ch in s:
            if ch == "0":
                ans += zo
                oz += o
                z += 1
            else:
                ans += oz
                zo += z
                o += 1
        return ans
```

## Interview choice
Approach 1 [Likely]; Approach 2 generalises to longer patterns.
