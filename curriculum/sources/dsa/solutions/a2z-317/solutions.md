# Count partitions with given difference: solutions

[Partitions with Given Difference (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/partitions-with-given-difference/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Check every subset.

**Complexity.** Time O(2^n · n), space O(n) [Certain].

```python
class Solution:
    def countPartitions(self, arr: List[int], d: int) -> int:
        n, total = len(arr), sum(arr)
        cnt = 0
        for m in range(1 << n):
            s1 = sum(arr[i] for i in range(n) if m >> i & 1)
            if s1 - (total - s1) == d:
                cnt += 1
        return cnt % (10 ** 9 + 7)
```

## Approach 1: Reduce to counting subsets with a fixed sum
**Idea.** Target (total + d)/2, counting knapsack row. Taught on Day 31.

**Why it works.** The condition is equivalent to sum(S1) = (total + d)/2, and each S1 is counted once by the subset-count DP [Certain].

**Complexity.** Time O(n · total), space O(total) [Certain].

```python
class Solution:
    def countPartitions(self, arr: List[int], d: int) -> int:
        MOD = 10 ** 9 + 7
        total = sum(arr)
        if d > total or (total + d) % 2:
            return 0
        t = (total + d) // 2
        ways = [1] + [0] * t
        for x in arr:
            for s in range(t, x - 1, -1):
                ways[s] = (ways[s] + ways[s - x]) % MOD
        return ways[t]
```

## Interview choice
Approach 1 [Likely].
