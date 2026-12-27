# 1125. Smallest Sufficient Team: solutions

[LeetCode 1125](https://leetcode.com/problems/smallest-sufficient-team/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Any minimum team is accepted; the checker verifies coverage and size.

## Brute force
**Idea.** Teams by increasing size.

**Complexity.** Time exponential in the team size, space O(P) [Certain].

```python
from itertools import combinations

class Solution:
    def smallestSufficientTeam(self, req_skills: List[str], people: List[List[str]]) -> List[int]:
        need = set(req_skills)
        for k in range(1, len(people) + 1):
            for team in combinations(range(len(people)), k):
                if need <= set().union(*(people[i] for i in team)):
                    return list(team)
        return []
```

## Approach 1: DP over skill masks
**Idea.** Smallest team per covered set. Bitmask DP is taught on Day 43.

**Why it works.** Any team's covered set is the OR of its members' masks; for each covered set only the smallest team matters, and increasing-mask order processes each mask after every mask that can reach it [Certain].

**Complexity.** Time O(2^S · P), space O(2^S) [Certain].

```python
class Solution:
    def smallestSufficientTeam(self, req_skills: List[str], people: List[List[str]]) -> List[int]:
        idx = {s: i for i, s in enumerate(req_skills)}
        m = len(req_skills)
        pm = []
        for p in people:
            x = 0
            for s in p:
                x |= 1 << idx[s]
            pm.append(x)
        INF = len(people) + 1
        size = [INF] * (1 << m)
        prev = [0] * (1 << m)
        who = [-1] * (1 << m)
        size[0] = 0
        for mask in range(1 << m):
            sm = size[mask]
            if sm == INF:
                continue
            for i, x in enumerate(pm):
                nm = mask | x
                if sm + 1 < size[nm]:
                    size[nm] = sm + 1
                    prev[nm] = mask
                    who[nm] = i
        team, mask = [], (1 << m) - 1
        while mask:
            team.append(who[mask])
            mask = prev[mask]
        return team
```

## Interview choice
Approach 1 [Likely].
