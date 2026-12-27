# 1239. Maximum Length of a Concatenated String with Unique Characters: solutions

[LeetCode 1239](https://leetcode.com/problems/maximum-length-of-a-concatenated-string-with-unique-characters/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every subset, concatenated and checked.

**Complexity.** Time O(2^n · 26n), space O(26n) [Certain].

```python
class Solution:
    def maxLength(self, arr: List[str]) -> int:
        best, n = 0, len(arr)
        for mask in range(1 << n):
            s = "".join(arr[i] for i in range(n) if mask >> i & 1)
            if len(set(s)) == len(s):
                best = max(best, len(s))
        return best
```

## Approach 1: Backtracking with letter masks
**Idea.** Each usable string becomes a 26-bit mask; extend the current mask only with disjoint masks. Backtracking is taught on Day 19.

**Why it works.** A concatenation has distinct letters exactly when its strings are individually duplicate-free and pairwise disjoint, which is what the masks test; the search visits every such selection once (in index order) [Certain].

**Complexity.** Time O(2^m) for m usable strings, space O(m) stack [Certain].

```python
class Solution:
    def maxLength(self, arr: List[str]) -> int:
        masks = []
        for w in arr:
            m = 0
            for ch in w:
                m |= 1 << (ord(ch) - 97)
            if m.bit_count() == len(w):
                masks.append(m)
        best = 0

        def go(i, cur):
            nonlocal best
            best = max(best, cur.bit_count())
            for j in range(i, len(masks)):
                if masks[j] & cur == 0:
                    go(j + 1, cur | masks[j])

        go(0, 0)
        return best
```

## Approach 2: Iterative set of reachable masks
**Idea.** Start with `{0}`; for each usable mask, add `m | x` for every reachable x disjoint from m. The answer is the largest bit count.

**Why it works.** After processing i strings, the set holds exactly the letter sets of valid selections among them; duplicates collapse, which can make it smaller than the full tree [Certain].

**Complexity.** Time O(n · R) for R reachable masks (at most 2^n), space O(R) [Certain].

```python
class Solution:
    def maxLength(self, arr: List[str]) -> int:
        reach = {0}
        for w in arr:
            m = 0
            for ch in w:
                m |= 1 << (ord(ch) - 97)
            if m.bit_count() != len(w):
                continue
            reach |= {m | x for x in reach if not m & x}
        return max(x.bit_count() for x in reach)
```

## Interview choice
Approach 1 [Likely]; mention the mask representation early, since it is what makes each step O(1).
