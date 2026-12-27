# 39. Combination Sum: solutions

[LeetCode 39](https://leetcode.com/problems/combination-sum/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Outputs may be in any order; the checker compares them as collections of multisets.

## Brute force
**Idea.** For every sum from 1 to target, collect the sorted tuples that reach it.

**Complexity.** Time and space exponential (proportional to all combinations for every sum up to target, each sorted once) [Certain].

```python
class Solution:
    def combinationSum(self, candidates: List[int], target: int) -> List[List[int]]:
        ways = [set() for _ in range(target + 1)]
        ways[0].add(())
        for s in range(1, target + 1):
            for c in candidates:
                if c <= s:
                    for combo in ways[s - c]:
                        ways[s].add(tuple(sorted(combo + (c,))))
        return [list(t) for t in ways[target]]
```

## Approach 1: Backtracking with a start index and pruning
**Idea.** Choose candidates in non-decreasing index order; reuse by recursing on the same index; stop when candidates exceed the remainder. Taught on Day 19.

**Why it works.** Every multiset has exactly one non-decreasing arrangement, and the start index allows only that one. Sorting makes the `break` safe: once `c[i] > rem`, every later candidate is larger [Certain].

**Complexity.** Time proportional to the pruned search tree (exponential in target / min(candidates) in the worst case), space O(target / min(candidates)) for the path [Certain].

```python
class Solution:
    def combinationSum(self, candidates: List[int], target: int) -> List[List[int]]:
        c = sorted(candidates)
        out, path = [], []

        def go(start, rem):
            if rem == 0:
                out.append(path[:])
                return
            for i in range(start, len(c)):
                if c[i] > rem:
                    break
                path.append(c[i])
                go(i, rem - c[i])
                path.pop()

        go(0, target)
        return out
```

## Approach 2: Unbounded-knapsack style table of combinations
**Idea.** Process candidates one at a time in the outer loop; for each sum s from the candidate up to target, extend every combination for `s − c` with c. DP is taught from Day 29.

**Why it works.** With candidates in the outer loop, each combination is built with its candidates in processing order, so it is produced once (the same reason the coin-change "number of ways" loop counts combinations, not orderings) [Certain].

**Complexity.** Time and space proportional to the total size of all stored combinations for sums up to target [Certain]. It stores answers for every smaller sum, so it uses more memory than Approach 1.

```python
class Solution:
    def combinationSum(self, candidates: List[int], target: int) -> List[List[int]]:
        dp = [[] for _ in range(target + 1)]
        dp[0] = [[]]
        for c in candidates:
            for s in range(c, target + 1):
                dp[s] += [combo + [c] for combo in dp[s - c]]
        return dp[target]
```

## Interview choice
Approach 1 [Likely]; say why the start index removes duplicates and why sorting allows the early break.
