# Number of islands II: solutions

[Number of Islands II (LeetCode 305, Striver A2Z item)](https://leetcode.com/problems/number-of-islands-ii/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Recount after every addition.

**Complexity.** Time O(k · m · n), space O(m · n) [Certain].

```python
class Solution:
    def numIslands2(self, m: int, n: int, positions: List[List[int]]) -> List[int]:
        land = [[0] * n for _ in range(m)]
        out = []
        for r, c in positions:
            land[r][c] = 1
            seen = [[False] * n for _ in range(m)]
            count = 0
            for i in range(m):
                for j in range(n):
                    if land[i][j] and not seen[i][j]:
                        count += 1
                        seen[i][j] = True
                        stack = [(i, j)]
                        while stack:
                            a, b = stack.pop()
                            for x, y in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                                if 0 <= x < m and 0 <= y < n and land[x][y] and not seen[x][y]:
                                    seen[x][y] = True
                                    stack.append((x, y))
            out.append(count)
        return out
```

## Approach 1: Union-find over added cells
**Idea.** Track the count through successful unions. Taught on Day 25.

**Why it works.** Each root is one island; a new cell is a new island until each successful union merges two islands into one, so the count changes by 1 − (successful unions) [Certain].

**Complexity.** Time O(k α(m · n)), space O(k) [Certain].

```python
class Solution:
    def numIslands2(self, m: int, n: int, positions: List[List[int]]) -> List[int]:
        parent, size = {}, {}

        def find(x):
            root = x
            while parent[root] != root:
                root = parent[root]
            while parent[x] != root:
                parent[x], x = root, parent[x]
            return root

        count, out = 0, []
        for r, c in positions:
            k = r * n + c
            if k not in parent:
                parent[k], size[k] = k, 1
                count += 1
                for x, y in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    j = x * n + y
                    if 0 <= x < m and 0 <= y < n and j in parent:
                        a, b = find(k), find(j)
                        if a != b:
                            if size[a] < size[b]:
                                a, b = b, a
                            parent[b] = a
                            size[a] += size[b]
                            count -= 1
            out.append(count)
        return out
```

## Interview choice
Approach 1 [Likely].
