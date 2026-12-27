# 77. Combinations: solutions

[LeetCode 77](https://leetcode.com/problems/combinations/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Combinations may come in any order; the checker sorts them.

## Brute force
**Idea.** Masks with exactly k bits.

**Complexity.** Time O(2^n · n), space O(output) [Certain].

```python
class Solution:
    def combine(self, n: int, k: int) -> List[List[int]]:
        return [[i + 1 for i in range(n) if m >> i & 1] for m in range(1 << n) if bin(m).count("1") == k]
```

## Approach 1: Backtracking in increasing order with pruning
**Idea.** Choose the next number above the last one. Backtracking is taught on Day 19.

**Why it works.** Building each combination in increasing order gives it exactly one construction path; the bound x ≤ n − (k − len(cur)) + 1 skips branches that cannot reach length k [Certain].

**Complexity.** Time O(C(n, k) · k), space O(k) besides the output [Certain].

```python
class Solution:
    def combine(self, n: int, k: int) -> List[List[int]]:
        out, cur = [], []

        def go(start):
            if len(cur) == k:
                out.append(cur[:])
                return
            for x in range(start, n - (k - len(cur)) + 2):
                cur.append(x)
                go(x + 1)
                cur.pop()

        go(1)
        return out
```

## Interview choice
Approach 1 [Likely].
