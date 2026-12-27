# 526. Beautiful Arrangement: solutions

[LeetCode 526](https://leetcode.com/problems/beautiful-arrangement/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every permutation, checked.

**Complexity.** Time O(n! · n), space O(n) [Certain].

```python
from itertools import permutations

class Solution:
    def countArrangement(self, n: int) -> int:
        return sum(all(p % i == 0 or i % p == 0 for i, p in enumerate(perm, 1)) for perm in permutations(range(1, n + 1)))
```

## Approach 1: Bitmask DP over used numbers
**Idea.** Count completions by the set of numbers already placed. Bitmask DP is taught on Day 43.

**Why it works.** The next position is fixed by how many numbers are used, and validity of placing x there depends only on x and that position, so ways[mask] is well defined and each permutation is built exactly once in position order [Certain].

**Complexity.** Time O(n · 2^n), space O(2^n) [Certain].

```python
class Solution:
    def countArrangement(self, n: int) -> int:
        ways = [0] * (1 << n)
        ways[0] = 1
        for mask in range(1 << n):
            w = ways[mask]
            if not w:
                continue
            p = bin(mask).count("1") + 1
            for x in range(1, n + 1):
                bit = 1 << (x - 1)
                if not mask & bit and (x % p == 0 or p % x == 0):
                    ways[mask | bit] += w
        return ways[(1 << n) - 1]
```

## Approach 2: Backtracking from the last position
**Idea.** Fill positions from n down to 1 so that the most constrained positions (large indices have few valid numbers) are decided first. Backtracking is taught on Day 19.

**Why it works.** It enumerates exactly the valid permutations; filling large positions first prunes early because few numbers suit them [Certain].

**Complexity.** Time proportional to the number of partial valid assignments (fast for n ≤ 15 in practice [Likely]), space O(n) [Certain].

```python
class Solution:
    def countArrangement(self, n: int) -> int:
        used = [False] * (n + 1)

        def go(p):
            if p == 0:
                return 1
            total = 0
            for x in range(1, n + 1):
                if not used[x] and (x % p == 0 or p % x == 0):
                    used[x] = True
                    total += go(p - 1)
                    used[x] = False
            return total

        return go(n)
```

## Interview choice
Approach 2 is usually enough [Likely]; Approach 1 gives a clear bound.
