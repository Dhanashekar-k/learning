# 2352. Equal Row and Column Pairs: solutions

[LeetCode 2352](https://leetcode.com/problems/equal-row-and-column-pairs/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Compare every row with every column, element by element.

**Complexity.** Time O(n^3), space O(1) [Certain].

```python
class Solution:
    def equalPairs(self, grid: List[List[int]]) -> int:
        n = len(grid)
        count = 0
        for r in range(n):
            for c in range(n):
                if all(grid[r][i] == grid[i][c] for i in range(n)):
                    count += 1
        return count
```

## Approach 1: Count row tuples, look up each column
**Idea.** Count each row as a tuple in a `Counter`; each column tuple then adds the number of rows equal to it. Canonical keys are taught on Day 3.

**Why it works.** Invariant: `rows[t]` is the number of rows whose sequence is exactly `t`. A column `c` forms one equal pair with each such row, so `rows[c]` is its number of pairs, and summing over columns counts every pair exactly once [Certain].

**Complexity.** Time O(n^2) on average (n rows and n columns, each hashed in O(n)), space O(n^2) for the keys [Certain].

```python
from collections import Counter

class Solution:
    def equalPairs(self, grid: List[List[int]]) -> int:
        rows = Counter(tuple(r) for r in grid)
        return sum(rows[col] for col in zip(*grid))
```

## Approach 2: Trie of rows
**Idea.** Insert every row into a trie keyed by values, storing at the end of each path how many rows ended there; then walk each column down the trie. Tries are taught on Day 26.

**Why it works.** A column reaches the end of a stored path exactly when it equals that row element by element, and the stored count gives the number of such rows [Certain].

**Complexity.** Time O(n^2), space O(n^2) [Certain]. It avoids hashing whole sequences and can stop a column as soon as it leaves the trie; in Python the tuple approach is faster in practice [Likely].

```python
class Solution:
    def equalPairs(self, grid: List[List[int]]) -> int:
        n = len(grid)
        root = {}
        for row in grid:
            node = root
            for v in row:
                node = node.setdefault(v, {})
            node["#"] = node.get("#", 0) + 1
        total = 0
        for c in range(n):
            node = root
            for r in range(n):
                node = node.get(grid[r][c])
                if node is None:
                    break
            else:
                total += node.get("#", 0)
        return total
```

## Interview choice
Approach 1 [Likely]: two lines, linear in the grid size, and the counting detail (duplicate rows) is the point to say aloud. Mention Approach 2 only if asked how to avoid hashing long keys.
