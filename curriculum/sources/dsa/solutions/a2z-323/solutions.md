# Subset sum equals to target: solutions

[Subset Sum Problem (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/subset-sum-problem-1611555638/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** All subsets.

**Complexity.** Time O(2^n · n), space O(n) [Certain].

```python
class Solution:
    def isSubsetSum(self, arr: List[int], target: int) -> bool:
        n = len(arr)
        return any(sum(arr[i] for i in range(n) if m >> i & 1) == target for m in range(1 << n))
```

## Approach 1: Boolean knapsack row
**Idea.** Reachable sums, updated downward. Taught on Day 31.

**Why it works.** ok[s − x] before the update means s − x was reachable without x, so adding x reaches s; every subset is built this way [Certain].

**Complexity.** Time O(n · target), space O(target) [Certain].

```python
class Solution:
    def isSubsetSum(self, arr: List[int], target: int) -> bool:
        ok = [True] + [False] * target
        for x in arr:
            for s in range(target, x - 1, -1):
                if ok[s - x]:
                    ok[s] = True
        return ok[target]
```

## Approach 2: Bitset of reachable sums
**Idea.** One big integer, shifted per element. Same idea as the row DP.

**Why it works.** Bit s is set exactly when s is reachable; shifting by x and OR-ing adds x to every reachable sum [Certain].

**Complexity.** Time O(n · target / word), space O(target) bits [Certain].

```python
class Solution:
    def isSubsetSum(self, arr: List[int], target: int) -> bool:
        mask = (1 << (target + 1)) - 1
        reach = 1
        for x in arr:
            reach = (reach | reach << x) & mask
        return bool(reach >> target & 1)
```

## Interview choice
Approach 1 to explain, Approach 2 for speed [Likely].
