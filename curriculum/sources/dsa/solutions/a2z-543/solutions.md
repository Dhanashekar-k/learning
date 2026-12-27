# Lemonade Change: solutions

[Lemonade Change (LeetCode 860, Striver A2Z item)](https://leetcode.com/problems/lemonade-change/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Search over change options with memo.

**Complexity.** Time polynomial in n via memo, space the same [Certain].

```python
from functools import lru_cache

class Solution:
    def lemonadeChange(self, bills: List[int]) -> bool:
        @lru_cache(maxsize=None)
        def ok(i, fives, tens):
            if i == len(bills):
                return True
            b = bills[i]
            if b == 5:
                return ok(i + 1, fives + 1, tens)
            if b == 10:
                return fives > 0 and ok(i + 1, fives - 1, tens + 1)
            return (tens > 0 and fives > 0 and ok(i + 1, fives - 1, tens - 1)) or (fives >= 3 and ok(i + 1, fives - 3, tens))
        return ok(0, 0, 0)
```

## Approach 1: Greedy with two counters
**Idea.** Prefer giving a 10. Greedy is taught on Day 32.

**Why it works.** Any successful sequence that gives 5 + 5 + 5 for a 20 while holding a 10 can swap to 10 + 5 and keep at least as many 5s, which can do everything a 10 can [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def lemonadeChange(self, bills: List[int]) -> bool:
        fives = tens = 0
        for b in bills:
            if b == 5:
                fives += 1
            elif b == 10:
                if not fives:
                    return False
                fives -= 1
                tens += 1
            elif tens and fives:
                tens -= 1
                fives -= 1
            elif fives >= 3:
                fives -= 3
            else:
                return False
        return True
```

## Interview choice
Approach 1 [Likely].
