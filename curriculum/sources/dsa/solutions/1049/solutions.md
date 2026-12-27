# 1049. Last Stone Weight II: solutions

[LeetCode 1049](https://leetcode.com/problems/last-stone-weight-ii/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Search over smash orders with memo.

**Complexity.** Time exponential, space exponential [Certain].

```python
from functools import lru_cache

class Solution:
    def lastStoneWeightII(self, stones: List[int]) -> int:
        @lru_cache(maxsize=None)
        def f(state):
            if len(state) <= 1:
                return state[0] if state else 0
            best = None
            for i in range(len(state)):
                for j in range(i + 1, len(state)):
                    rest = list(state[:i] + state[i + 1:j] + state[j + 1:])
                    d = abs(state[i] - state[j])
                    if d:
                        rest.append(d)
                    v = f(tuple(sorted(rest)))
                    if best is None or v < best:
                        best = v
            return best

        return f(tuple(sorted(stones)))
```

## Approach 1: Subset-sum bitset
**Idea.** Reachable sums in one big integer. Knapsack is taught on Day 31.

**Why it works.** Each smash keeps the result as a ± combination of the original weights, and any split into two groups can be realised by smashing across the groups, so the reachable results are exactly |S − 2a| for subset sums a [Certain].

**Complexity.** Time O(n · S / word), space O(S) bits [Certain].

```python
class Solution:
    def lastStoneWeightII(self, stones: List[int]) -> int:
        total = sum(stones)
        reach = 1
        for x in stones:
            reach |= reach << x
        half = total // 2
        for a in range(half, -1, -1):
            if reach >> a & 1:
                return total - 2 * a
        return total
```

## Interview choice
Approach 1 [Likely]; a boolean array DP is equivalent.
