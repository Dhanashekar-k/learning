# 1604. Alert Using Same Key-Card Three or More Times in a One Hour Period: solutions

[LeetCode 1604](https://leetcode.com/problems/alert-using-same-key-card-three-or-more-times-in-a-one-hour-period/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every triple of uses per person.

**Complexity.** Time O(Σ m^3), space O(n) [Certain].

```python
from itertools import combinations

class Solution:
    def alertNames(self, keyName: List[str], keyTime: List[str]) -> List[str]:
        uses = {}
        for name, t in zip(keyName, keyTime):
            uses.setdefault(name, []).append(int(t[:2]) * 60 + int(t[3:]))
        return sorted(name for name, ts in uses.items()
                      if any(max(c) - min(c) <= 60 for c in combinations(ts, 3)))
```

## Approach 1: Sort each person's times, check consecutive triples
**Idea.** After sorting, the tightest triples are consecutive. Grouping is taught on Day 3, sorting on Day 13.

**Why it works.** If uses a ≤ b ≤ c (not necessarily consecutive) satisfy c − a ≤ 60, then a's position i and the uses at i + 1 and i + 2 lie between a and c in sorted order, so t[i + 2] − t[i] ≤ c − a ≤ 60. The converse is immediate [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def alertNames(self, keyName: List[str], keyTime: List[str]) -> List[str]:
        uses = {}
        for name, t in zip(keyName, keyTime):
            uses.setdefault(name, []).append(int(t[:2]) * 60 + int(t[3:]))
        out = []
        for name, ts in uses.items():
            ts.sort()
            if any(ts[i + 2] - ts[i] <= 60 for i in range(len(ts) - 2)):
                out.append(name)
        return sorted(out)
```

## Interview choice
Approach 1 [Likely].
