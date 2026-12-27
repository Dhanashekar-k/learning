# Count subsets with sum K: solutions

[Perfect Sum Problem (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/perfect-sum-problem5633/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** All subsets.

**Complexity.** Time O(2^n · n), space O(n) [Certain].

```python
class Solution:
    def perfectSum(self, arr: List[int], target: int) -> int:
        n = len(arr)
        return sum(1 for m in range(1 << n) if sum(arr[i] for i in range(n) if m >> i & 1) == target) % (10 ** 9 + 7)
```

## Approach 1: Counting knapsack row
**Idea.** ways per sum, updated downward. Taught on Day 31.

**Why it works.** Each subset of the prefix plus x either excludes x (already counted in ways[s]) or includes it (counted in the old ways[s − x]); the downward order keeps the old values; for x = 0 both options give the same sum, which doubles the count [Certain].

**Complexity.** Time O(n · target), space O(target) [Certain].

```python
class Solution:
    def perfectSum(self, arr: List[int], target: int) -> int:
        MOD = 10 ** 9 + 7
        ways = [1] + [0] * target
        for x in arr:
            for s in range(target, x - 1, -1):
                ways[s] = (ways[s] + ways[s - x]) % MOD
        return ways[target]
```

## Interview choice
Approach 1 [Likely].
