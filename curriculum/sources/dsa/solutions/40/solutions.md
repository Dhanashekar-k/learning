# 40. Combination Sum II: solutions

[LeetCode 40](https://leetcode.com/problems/combination-sum-ii/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Outputs may be in any order; the checker compares them as collections of multisets.

## Brute force
**Idea.** All subsets of positions, filtered by sum, deduplicated.

**Complexity.** Time O(n·2^n), space O(n·2^n) [Certain].

```python
class Solution:
    def combinationSum2(self, candidates: List[int], target: int) -> List[List[int]]:
        n, seen = len(candidates), set()
        for mask in range(1 << n):
            pick = [candidates[i] for i in range(n) if mask >> i & 1]
            if sum(pick) == target:
                seen.add(tuple(sorted(pick)))
        return [list(t) for t in seen]
```

## Approach 1: Sorted backtracking with duplicate skipping and pruning
**Idea.** Sort, skip equal siblings, stop at candidates that exceed the remainder. Taught on Day 19.

**Why it works.** Same argument as Subsets II for distinctness; sorting makes the `break` safe because later candidates are at least as large [Certain].

**Complexity.** Time proportional to the pruned tree (at most O(n·2^n)), space O(n) besides the output [Certain].

```python
class Solution:
    def combinationSum2(self, candidates: List[int], target: int) -> List[List[int]]:
        c = sorted(candidates)
        out, path = [], []

        def go(start, rem):
            if rem == 0:
                out.append(path[:])
                return
            for i in range(start, len(c)):
                if i > start and c[i] == c[i - 1]:
                    continue
                if c[i] > rem:
                    break
                path.append(c[i])
                go(i + 1, rem - c[i])
                path.pop()

        go(0, target)
        return out
```

## Approach 2: Choose a count per distinct value
**Idea.** Group equal values; for each distinct value choose how many copies (0 up to its count, while the sum allows), recursing over distinct values.

**Why it works.** A multiset is exactly a count per distinct value; enumerating counts produces each once [Certain].

**Complexity.** Time proportional to the search tree over distinct values (at most 50 here), space O(d) besides the output [Certain].

```python
from collections import Counter

class Solution:
    def combinationSum2(self, candidates: List[int], target: int) -> List[List[int]]:
        items = sorted(Counter(candidates).items())
        out, path = [], []

        def go(j, rem):
            if rem == 0:
                out.append(path[:])
                return
            if j == len(items) or items[j][0] > rem:
                return
            v, cnt = items[j]
            go(j + 1, rem)
            taken = 0
            while taken < cnt and rem >= v:
                path.append(v)
                rem -= v
                taken += 1
                go(j + 1, rem)
            del path[len(path) - taken:]

        go(0, target)
        return out
```

## Interview choice
Approach 1 [Likely]. Contrast it with Combination Sum I: `i + 1` instead of `i`, plus the sibling skip.
