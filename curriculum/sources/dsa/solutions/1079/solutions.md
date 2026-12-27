# 1079. Letter Tile Possibilities: solutions

[LeetCode 1079](https://leetcode.com/problems/letter-tile-possibilities/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** All arrangements of all non-empty subsets of positions, deduplicated as strings.

**Complexity.** Time O(Σ n!/(n−r)! · n), space likewise [Certain].

```python
from itertools import permutations

class Solution:
    def numTilePossibilities(self, tiles: str) -> int:
        seen = set()
        for r in range(1, len(tiles) + 1):
            for p in permutations(tiles, r):
                seen.add(p)
        return len(seen)
```

## Approach 1: DFS over letter counts
**Idea.** Choose the next letter among those with copies left; count every prefix. Taught on Day 19.

**Why it works.** Each distinct sequence is a unique series of letter choices, and a choice is allowed exactly when a copy remains; adding 1 at each choice counts the sequence that ends there [Certain].

**Complexity.** Time proportional to the answer times 26, space O(n) stack [Certain].

```python
from collections import Counter

class Solution:
    def numTilePossibilities(self, tiles: str) -> int:
        cnt = Counter(tiles)

        def dfs():
            total = 0
            for ch in cnt:
                if cnt[ch]:
                    cnt[ch] -= 1
                    total += 1 + dfs()
                    cnt[ch] += 1
            return total

        return dfs()
```

## Approach 2: Sum multinomials over count choices
**Idea.** Choose how many copies of each letter to use (0 up to its count, not all zero); each choice with total m gives `m! / Π c_i!` distinct sequences.

**Why it works.** Sequences using exactly c_i copies of each letter are the distinct arrangements of that multiset, counted by the multinomial coefficient; summing over all count vectors counts every sequence once [Certain].

**Complexity.** Time O(Π (count_i + 1) · letters), at most 2^7 here, space O(letters) [Certain].

```python
from collections import Counter
from math import factorial, prod
from itertools import product

class Solution:
    def numTilePossibilities(self, tiles: str) -> int:
        counts = list(Counter(tiles).values())
        total = 0
        for pick in product(*(range(c + 1) for c in counts)):
            m = sum(pick)
            if m:
                total += factorial(m) // prod(factorial(c) for c in pick)
        return total
```

## Interview choice
Approach 1 [Likely]; Approach 2 is the combinatorics follow-up and scales to longer inputs.
