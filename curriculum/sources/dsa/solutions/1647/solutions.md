# 1647. Minimum Deletions to Make Character Frequencies Unique: solutions

[LeetCode 1647](https://leetcode.com/problems/minimum-deletions-to-make-character-frequencies-unique/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every choice of a final frequency 0..count for each letter.

**Complexity.** Time O(∏(count + 1)), space O(26) [Certain].

```python
from collections import Counter
from itertools import product

class Solution:
    def minDeletions(self, s: str) -> int:
        counts = list(Counter(s).values())
        best = len(s)
        for final in product(*(range(c + 1) for c in counts)):
            kept = [f for f in final if f]
            if len(kept) == len(set(kept)):
                best = min(best, len(s) - sum(final))
        return best
```

## Approach 1: Descending counts with an allowed ceiling
**Idea.** Largest frequency first; each later one drops to just below the previous kept frequency. Greedy is taught on Day 32.

**Why it works.** Exchange argument: in any valid result, the k-th largest kept frequency is at most min(c_k, previous − 1) when counts are processed in descending order, so the greedy keeps at least as many characters at every step and deletes the fewest [Certain].

**Complexity.** Time O(n + 26 log 26), space O(26) [Certain].

```python
from collections import Counter

class Solution:
    def minDeletions(self, s: str) -> int:
        deletions, allowed = 0, float("inf")
        for c in sorted(Counter(s).values(), reverse=True):
            keep = min(c, allowed)
            deletions += c - keep
            allowed = max(keep - 1, 0)
        return deletions
```

## Approach 2: Set of used frequencies
**Idea.** For each count, decrement until it is 0 or not yet used; record it. Hashing is taught on Day 3.

**Why it works.** Each count "parks" at the largest free value at or below it (0 means the letter is dropped). Approach 1 is this same process run in descending order: there every value ≤ allowed is still free, so min(c, allowed) is the largest free value ≤ c [Certain]. For parking processes like this, the final set of occupied values does not depend on the arrival order, so any order gives the same kept total [Likely]; the checker confirms the result against the brute force on 400 random inputs [Certain].

**Complexity.** Time O(n + 26 · max count) worst case, space O(26) [Certain].

```python
from collections import Counter

class Solution:
    def minDeletions(self, s: str) -> int:
        used, deletions = set(), 0
        for c in Counter(s).values():
            while c > 0 and c in used:
                c -= 1
                deletions += 1
            used.add(c)
        return deletions
```

## Interview choice
Approach 1 [Likely]; Approach 2 is easier to write under pressure but its cost depends on the counts.
