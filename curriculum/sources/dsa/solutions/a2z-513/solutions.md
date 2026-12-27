# Most stones removed with same row or column: solutions

[Most Stones Removed with Same Row or Column (LeetCode 947, Striver A2Z item)](https://leetcode.com/problems/most-stones-removed-with-same-row-or-column/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Memoised search over subsets.

**Complexity.** Time O(2^n · n²), space O(2^n) [Certain].

```python
from functools import lru_cache

class Solution:
    def removeStones(self, stones: List[List[int]]) -> int:
        n = len(stones)

        @lru_cache(maxsize=None)
        def best(mask):
            res = 0
            for i in range(n):
                if mask >> i & 1:
                    for j in range(n):
                        if j != i and mask >> j & 1 and (stones[i][0] == stones[j][0] or stones[i][1] == stones[j][1]):
                            res = max(res, 1 + best(mask & ~(1 << i)))
                            break
            return res

        return best((1 << n) - 1)
```

## Approach 1: Components by graph search
**Idea.** Stones are vertices, sharing a line is an edge. Grid and graph search are taught on Days 22-24.

**Why it works.** A component of s stones can lose s − 1 of them by removing leaves of a spanning tree first (each still has its tree neighbour), and its last stone can never go; components do not interact [Certain].

**Complexity.** Time O(n²), space O(n) [Certain].

```python
class Solution:
    def removeStones(self, stones: List[List[int]]) -> int:
        n = len(stones)
        seen = [False] * n
        comps = 0
        for s in range(n):
            if seen[s]:
                continue
            comps += 1
            seen[s] = True
            stack = [s]
            while stack:
                i = stack.pop()
                for j in range(n):
                    if not seen[j] and (stones[i][0] == stones[j][0] or stones[i][1] == stones[j][1]):
                        seen[j] = True
                        stack.append(j)
        return n - comps
```

## Approach 2: Union-find on rows and columns
**Idea.** Each stone joins its row to its column. Taught on Day 25.

**Why it works.** Two stones are in the same component exactly when their rows and columns are linked through stones, which is what uniting row and column keys records [Certain].

**Complexity.** Time O(n α(n)), space O(n) [Certain].

```python
class Solution:
    def removeStones(self, stones: List[List[int]]) -> int:
        parent = {}

        def find(x):
            parent.setdefault(x, x)
            root = x
            while parent[root] != root:
                root = parent[root]
            while parent[x] != root:
                parent[x], x = root, parent[x]
            return root

        for r, c in stones:
            a, b = find(r), find(~c)
            if a != b:
                parent[a] = b
        return len(stones) - len({find(r) for r, _ in stones})
```

## Interview choice
Approach 2 [Likely]; explain the n − components argument first.
