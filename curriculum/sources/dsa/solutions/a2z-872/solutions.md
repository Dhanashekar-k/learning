# Rat in a Maze: solutions

[Rat in a Maze Problem (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/rat-in-a-maze-problem/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Breadth-first growth of all partial simple paths, each with its own visited set, then a sort.

**Complexity.** Time O(P · n²) plus sorting, space O(P · n²) for P partial paths [Certain].

```python
class Solution:
    def findPath(self, mat: List[List[int]]) -> List[str]:
        n = len(mat)
        if not mat[0][0] or not mat[n - 1][n - 1]:
            return []
        step = {"D": (1, 0), "L": (0, -1), "R": (0, 1), "U": (-1, 0)}
        level = [(0, 0, "", frozenset([(0, 0)]))]
        done = []
        while level:
            nxt = []
            for r, c, path, seen in level:
                if (r, c) == (n - 1, n - 1):
                    done.append(path)
                    continue
                for ch, (dr, dc) in step.items():
                    a, b = r + dr, c + dc
                    if 0 <= a < n and 0 <= b < n and mat[a][b] and (a, b) not in seen:
                        nxt.append((a, b, path + ch, seen | {(a, b)}))
            level = nxt
        return sorted(done)
```

## Approach 1: Backtracking on the grid
**Idea.** DFS with a visited mark, trying moves in lexicographic order. Taught on Days 19-20.

**Why it works.** Every simple path is one branch of the DFS, the visited mark forbids revisits, and trying D, L, R, U in that order emits paths in lexicographic order (a prefix-ordered DFS) [Certain].

**Complexity.** Time O(simple paths · n²), space O(n²) [Certain].

```python
class Solution:
    def findPath(self, mat: List[List[int]]) -> List[str]:
        n = len(mat)
        if not mat[0][0] or not mat[n - 1][n - 1]:
            return []
        seen = [[False] * n for _ in range(n)]
        out, path = [], []
        moves = (("D", 1, 0), ("L", 0, -1), ("R", 0, 1), ("U", -1, 0))

        def go(r, c):
            if (r, c) == (n - 1, n - 1):
                out.append("".join(path))
                return
            seen[r][c] = True
            for ch, dr, dc in moves:
                a, b = r + dr, c + dc
                if 0 <= a < n and 0 <= b < n and mat[a][b] and not seen[a][b]:
                    path.append(ch)
                    go(a, b)
                    path.pop()
            seen[r][c] = False

        go(0, 0)
        return out
```

## Interview choice
Approach 1 [Likely].
