# Minimum number of bracket reversals to make an expression balanced: solutions

[Minimum number of bracket reversals to make an expression balanced (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/minimum-number-of-bracket-reversals-to-make-an-expression-balanced?category=faqs-medium&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Smallest set of flips that balances, by trying sizes in order.

**Complexity.** Time O(2^n · n), space O(n) [Certain].

```python
from itertools import combinations

class Solution:
    def countMinReversals(self, s: str) -> int:
        n = len(s)
        if n % 2:
            return -1

        def balanced(t):
            bal = 0
            for c in t:
                bal += 1 if c == "{" else -1
                if bal < 0:
                    return False
            return bal == 0

        for k in range(n + 1):
            for pos in combinations(range(n), k):
                t = list(s)
                for p in pos:
                    t[p] = "{" if t[p] == "}" else "}"
                if balanced(t):
                    return k
        return -1
```

## Approach 1: Cancel pairs, then count the leftovers
**Idea.** An open counter cancels matched pairs; the rest costs two ceilings.

**Why it works.** After cancellation the unmatched brackets are c closers followed by o openers (any '{' before a '}' would have matched). Flipping half of the closers (rounded up) and half of the openers (rounded up) balances it; when both counts are odd, the last '}{' pair costs 2, which the two ceilings account for [Certain]. That no smaller number of flips works is the standard result for this problem [Likely]; the checker confirms it against exhaustive search on strings up to length 10.

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def countMinReversals(self, s: str) -> int:
        if len(s) % 2:
            return -1
        open_ = close = 0
        for c in s:
            if c == "{":
                open_ += 1
            elif open_:
                open_ -= 1
            else:
                close += 1
        return (close + 1) // 2 + (open_ + 1) // 2
```

## Interview choice
Approach 1 [Likely].
