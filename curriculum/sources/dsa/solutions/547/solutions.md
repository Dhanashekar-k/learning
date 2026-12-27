# 547. Number of Provinces: solutions

[LeetCode 547](https://leetcode.com/problems/number-of-provinces/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Transitive closure, then count distinct reachability rows.

**Complexity.** Time O(n^3), space O(n^2) [Certain].

```python
class Solution:
    def findCircleNum(self, isConnected: List[List[int]]) -> int:
        n = len(isConnected)
        reach = [[bool(v) for v in row] for row in isConnected]
        for k in range(n):
            for i in range(n):
                if reach[i][k]:
                    for j in range(n):
                        if reach[k][j]:
                            reach[i][j] = True
        return len({tuple(row) for row in reach})
```

## Approach 1: DFS from each unvisited city
**Idea.** Each traversal marks one province. Taught on Day 24.

**Why it works.** A traversal from i visits exactly i's component; starting only from unvisited cities counts each component once [Certain].

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def findCircleNum(self, isConnected: List[List[int]]) -> int:
        n = len(isConnected)
        seen, count = [False] * n, 0
        for i in range(n):
            if seen[i]:
                continue
            count += 1
            seen[i] = True
            stack = [i]
            while stack:
                x = stack.pop()
                for j in range(n):
                    if isConnected[x][j] and not seen[j]:
                        seen[j] = True
                        stack.append(j)
        return count
```

## Approach 2: Union-find
**Idea.** Union every connected pair; count the roots. Union-find is taught on Day 25.

**Why it works.** Unions merge exactly the components; every successful union reduces the count by one [Certain].

**Complexity.** Time O(n^2 · α(n)), space O(n) [Certain].

```python
class Solution:
    def findCircleNum(self, isConnected: List[List[int]]) -> int:
        n = len(isConnected)
        parent = list(range(n))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        count = n
        for i in range(n):
            for j in range(i + 1, n):
                if isConnected[i][j]:
                    a, b = find(i), find(j)
                    if a != b:
                        parent[a] = b
                        count -= 1
        return count
```

## Interview choice
Approach 1 [Likely]; mention union-find as the alternative that also supports adding connections over time.
