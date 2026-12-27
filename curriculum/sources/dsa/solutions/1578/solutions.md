# 1578. Minimum Time to Make Rope Colorful: solutions

[LeetCode 1578](https://leetcode.com/problems/minimum-time-to-make-rope-colorful/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every set of removals that leaves no equal neighbours; take the cheapest.

**Complexity.** Time O(2^n · n), space O(n) [Certain].

```python
class Solution:
    def minCost(self, colors: str, neededTime: List[int]) -> int:
        n, best = len(colors), float("inf")
        for mask in range(1 << n):
            kept = [colors[i] for i in range(n) if not mask >> i & 1]
            if all(a != b for a, b in zip(kept, kept[1:])):
                best = min(best, sum(neededTime[i] for i in range(n) if mask >> i & 1))
        return best
```

## Approach 1: Each run keeps its most expensive balloon
**Idea.** Sum minus max per maximal run. Greedy is taught on Day 32.

**Why it works.** Balloons of different runs are separated by at least one balloon of another colour in every run between them, and at least one balloon of each run stays, so runs do not interact. Within a run at most one balloon may stay (any two kept would become adjacent), and at least one must stay to be cheapest; keeping the most expensive minimises the removed total [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def minCost(self, colors: str, neededTime: List[int]) -> int:
        total = run_sum = run_max = 0
        for i, c in enumerate(colors):
            if i and c != colors[i - 1]:
                total += run_sum - run_max
                run_sum = run_max = 0
            run_sum += neededTime[i]
            run_max = max(run_max, neededTime[i])
        return total + run_sum - run_max
```

## Approach 2: Pairwise, carrying the larger cost forward
**Idea.** Walk left to right; whenever two adjacent balloons share a colour, pay the smaller cost and keep the larger as the one still "standing".

**Why it works.** Within a run, each comparison removes the cheaper of the current survivor and the new balloon, so at the end of the run every balloon except the most expensive has been paid for [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def minCost(self, colors: str, neededTime: List[int]) -> int:
        total, keep = 0, neededTime[0]
        for i in range(1, len(colors)):
            if colors[i] == colors[i - 1]:
                total += min(keep, neededTime[i])
                keep = max(keep, neededTime[i])
            else:
                keep = neededTime[i]
        return total
```

## Interview choice
Approach 2 [Likely]: one pass, no run bookkeeping.
