# 1310. XOR Queries of a Subarray: solutions

[LeetCode 1310](https://leetcode.com/problems/xor-queries-of-a-subarray/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** XOR each range directly.

**Complexity.** Time O(n · q), space O(q) [Certain].

```python
class Solution:
    def xorQueries(self, arr: List[int], queries: List[List[int]]) -> List[int]:
        out = []
        for l, r in queries:
            x = 0
            for i in range(l, r + 1):
                x ^= arr[i]
            out.append(x)
        return out
```

## Approach 1: Prefix XOR
**Idea.** P[r + 1] ^ P[l]. Prefix sums are taught on Day 6, XOR on Day 36.

**Why it works.** P[r + 1] = P[l] ^ (arr[l] ^ … ^ arr[r]), and XOR-ing P[l] again cancels it [Certain].

**Complexity.** Time O(n + q), space O(n) [Certain].

```python
class Solution:
    def xorQueries(self, arr: List[int], queries: List[List[int]]) -> List[int]:
        P = [0]
        for v in arr:
            P.append(P[-1] ^ v)
        return [P[r + 1] ^ P[l] for l, r in queries]
```

## Interview choice
Approach 1 [Likely].
