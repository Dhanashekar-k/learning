# 2300. Successful Pairs of Spells and Potions: solutions

[LeetCode 2300](https://leetcode.com/problems/successful-pairs-of-spells-and-potions/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Test every pair.

**Complexity.** Time O(n·m), space O(1) beyond the output [Certain].

```python
class Solution:
    def successfulPairs(self, spells: List[int], potions: List[int], success: int) -> List[int]:
        return [sum(1 for p in potions if s * p >= success) for s in spells]
```

## Approach 1: Sort potions, binary-search a threshold per spell
**Idea.** The qualifying potions for spell s are those with strength at least `ceil(success / s)`; count them with `bisect_left` on the sorted potions. Taught on Days 10 and 11.

**Why it works.** `s · p >= success` ⇔ `p >= success / s` ⇔ `p >= ceil(success / s)` for integers. In sorted order those potions form a suffix starting at the lower bound of the threshold [Certain].

**Complexity.** Time O(m log m + n log m), space O(m) for the sorted copy [Certain].

```python
from bisect import bisect_left

class Solution:
    def successfulPairs(self, spells: List[int], potions: List[int], success: int) -> List[int]:
        ps = sorted(potions)
        m = len(ps)
        return [m - bisect_left(ps, (success + s - 1) // s) for s in spells]
```

## Approach 2: Sort both, two pointers
**Idea.** Sort spells (remembering their positions) ascending and potions ascending. As spells get stronger, the weakest qualifying potion can only move left, so one pointer walks the potions from the right once. Two pointers are taught on Day 4.

**Why it works.** Invariant: for the current spell, `j` is the first index whose potion qualifies. A stronger spell's threshold is no higher, so its first qualifying index is at or before `j`; moving `j` left only while the previous potion still qualifies keeps it exact [Certain].

**Complexity.** Time O(n log n + m log m), space O(n + m) [Certain]. Same order as Approach 1; avoids per-spell binary searches.

```python
class Solution:
    def successfulPairs(self, spells: List[int], potions: List[int], success: int) -> List[int]:
        ps = sorted(potions)
        m = len(ps)
        ans = [0] * len(spells)
        j = m
        for i in sorted(range(len(spells)), key=spells.__getitem__):
            s = spells[i]
            while j > 0 and s * ps[j - 1] >= success:
                j -= 1
            ans[i] = m - j
        return ans
```

## Interview choice
Approach 1 [Likely]: three lines once the threshold is written with integer ceiling division. Mention Approach 2 if asked to avoid binary search.
