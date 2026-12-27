# 518. Coin Change II: solutions

[LeetCode 518](https://leetcode.com/problems/coin-change-ii/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Choose a count for each coin type in turn.

**Complexity.** Time exponential in the number of coin types, space O(k) [Certain].

```python
class Solution:
    def change(self, amount: int, coins: List[int]) -> int:
        def go(i, left):
            if left == 0:
                return 1
            if i == len(coins):
                return 0
            return sum(go(i + 1, left - cnt * coins[i]) for cnt in range(left // coins[i] + 1))
        return go(0, amount)
```

## Approach 1: One row, coins outside, amounts upward
**Idea.** Add one coin type at a time to the counts. Taught on Day 31.

**Why it works.** Invariant: after coin types c_1..c_k, ways[a] counts multisets of those types summing to a. Adding type c_k: a multiset either uses no c_k (already counted) or uses at least one, and removing one c_k leaves a multiset of c_1..c_k for a − c_k, which the upward loop has already updated [Certain].

**Complexity.** Time O(k · amount), space O(amount) [Certain].

```python
class Solution:
    def change(self, amount: int, coins: List[int]) -> int:
        ways = [1] + [0] * amount
        for c in coins:
            for a in range(c, amount + 1):
                ways[a] += ways[a - c]
        return ways[amount]
```

## Approach 2: Memoised recursion on (coin index, amount)
**Idea.** Either use coin i once more (stay at i) or move past it.

**Why it works.** Every multiset is built with coin types in index order, so each is counted once; the state (i, left) determines the count [Certain].

**Complexity.** Time O(k · amount), space O(k · amount) [Certain]; recursion depth can reach amount + k, so the limit is raised.

```python
import sys
from functools import cache

class Solution:
    def change(self, amount: int, coins: List[int]) -> int:
        sys.setrecursionlimit(20000)

        @cache
        def go(i, left):
            if left == 0:
                return 1
            if i == len(coins) or left < 0:
                return 0
            return go(i, left - coins[i]) + go(i + 1, left)

        return go(0, amount)
```

## Interview choice
Approach 1 [Likely]; contrast it with 377 Combination Sum IV, where swapping the loops counts orderings.
