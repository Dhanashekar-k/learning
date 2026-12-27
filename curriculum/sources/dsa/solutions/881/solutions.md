# 881. Boats to Save People: solutions

[LeetCode 881](https://leetcode.com/problems/boats-to-save-people/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Search all pairings recursively (take the first unassigned person alone or with any partner who fits).

**Complexity.** Time exponential, space O(n) [Certain].

```python
class Solution:
    def numRescueBoats(self, people: List[int], limit: int) -> int:
        from functools import lru_cache
        n = len(people)

        @lru_cache(maxsize=None)
        def go(mask):
            if mask == (1 << n) - 1:
                return 0
            i = next(k for k in range(n) if not mask >> k & 1)
            best = 1 + go(mask | 1 << i)
            for j in range(i + 1, n):
                if not mask >> j & 1 and people[i] + people[j] <= limit:
                    best = min(best, 1 + go(mask | 1 << i | 1 << j))
            return best

        return go(0)
```

## Approach 1: Sort, then heaviest with lightest
**Idea.** Two pointers on the sorted weights.

**Why it works.** Exchange argument: the heaviest person j needs a boat. If anyone can share it, the lightest person i can; if an optimal plan pairs j with k and i with someone else, swapping i and k keeps both boats legal. If i cannot share with j, nobody can, so j goes alone [Certain].

**Complexity.** Time O(n log n), space O(n) for the sorted copy [Certain].

```python
class Solution:
    def numRescueBoats(self, people: List[int], limit: int) -> int:
        w = sorted(people)
        i, j, boats = 0, len(w) - 1, 0
        while i <= j:
            if w[i] + w[j] <= limit:
                i += 1
            j -= 1
            boats += 1
        return boats
```

## Interview choice
Approach 1 [Likely]; state the exchange argument in two sentences.
