# 216. Combination Sum III: solutions

[LeetCode 216](https://leetcode.com/problems/combination-sum-iii/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Outputs may be in any order; the checker compares them sorted.

## Brute force
**Idea.** All subsets of 1..9 as bit masks; keep size k and sum n.

**Complexity.** Time O(9·2^9), space O(1) besides the output [Certain].

```python
class Solution:
    def combinationSum3(self, k: int, n: int) -> List[List[int]]:
        out = []
        for mask in range(1 << 9):
            pick = [d + 1 for d in range(9) if mask >> d & 1]
            if len(pick) == k and sum(pick) == n:
                out.append(pick)
        return out
```

## Approach 1: Backtracking with pruning
**Idea.** Choose increasing numbers; stop when the next number is too large or k are chosen. Taught on Day 19.

**Why it works.** Every set has exactly one increasing arrangement, so each answer is produced once; a number larger than the remainder makes every later number too large as well, so the `break` loses nothing [Certain].

**Complexity.** Time O(C(9, k)·k) at most, space O(k) [Certain].

```python
class Solution:
    def combinationSum3(self, k: int, n: int) -> List[List[int]]:
        out, path = [], []

        def go(start, rem):
            if len(path) == k:
                if rem == 0:
                    out.append(path[:])
                return
            for x in range(start, 10):
                if x > rem:
                    break
                path.append(x)
                go(x + 1, rem - x)
                path.pop()

        go(1, n)
        return out
```

## Interview choice
Approach 1 [Likely]. A useful extra prune: stop when even the k − len(path) largest remaining numbers cannot reach the remainder.
