# 1376. Time Needed to Inform All Employees: solutions

[LeetCode 1376](https://leetcode.com/problems/time-needed-to-inform-all-employees/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** From each employee, walk up to the head summing managers' informTime.

**Complexity.** Time O(n · h), space O(1) [Certain].

```python
class Solution:
    def numOfMinutes(self, n: int, headID: int, manager: List[int], informTime: List[int]) -> int:
        best = 0
        for e in range(n):
            t, m = 0, manager[e]
            while m != -1:
                t += informTime[m]
                m = manager[m]
            best = max(best, t)
        return best
```

## Approach 1: BFS from the head
**Idea.** Push times down the tree. BFS is taught on Day 17.

**Why it works.** An employee hears the news exactly when their manager has heard it and spent informTime[manager] minutes; BFS processes managers before their subordinates [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
from collections import deque

class Solution:
    def numOfMinutes(self, n: int, headID: int, manager: List[int], informTime: List[int]) -> int:
        children = [[] for _ in range(n)]
        for e, m in enumerate(manager):
            if m != -1:
                children[m].append(e)
        time = [0] * n
        q = deque([headID])
        best = 0
        while q:
            m = q.popleft()
            for e in children[m]:
                time[e] = time[m] + informTime[m]
                if time[e] > best:
                    best = time[e]
                q.append(e)
        return best
```

## Approach 2: Walk up with memoisation
**Idea.** For each employee, walk up until reaching an employee whose time is known, then fill in the times on the way back down. Memoisation is taught on Day 29.

**Why it works.** time[e] = time[manager[e]] + informTime[manager[e]]; each employee's time is computed once and reused, so total work is O(n) [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def numOfMinutes(self, n: int, headID: int, manager: List[int], informTime: List[int]) -> int:
        time = [-1] * n
        time[headID] = 0
        for e in range(n):
            path = []
            while time[e] < 0:
                path.append(e)
                e = manager[e]
            t = time[e]
            for x in reversed(path):
                t += informTime[manager[x]]
                time[x] = t
        return max(time)
```

## Interview choice
Approach 1 [Likely]; say "heaviest root-to-leaf path" to show you see the structure.
