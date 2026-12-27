# Disjoint Set: solutions

[Disjoint Set (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/disjoint-set-union-find/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Label per element with relabelling.

**Complexity.** Time O(n) per union and size, space O(n) [Certain].

```python
class DisjointSet:
    def __init__(self, n: int):
        self.label = list(range(n))

    def union(self, u: int, v: int) -> bool:
        a, b = self.label[u], self.label[v]
        if a == b:
            return False
        self.label = [a if x == b else x for x in self.label]
        return True

    def connected(self, u: int, v: int) -> bool:
        return self.label[u] == self.label[v]

    def size(self, u: int) -> int:
        return self.label.count(self.label[u])
```

## Approach 1: Union by size with path compression
**Idea.** Forest of parent pointers. Taught on Day 25.

**Why it works.** Each tree is one set; union links roots, so sets merge correctly; union by size plus path compression gives the inverse-Ackermann amortised bound (Tarjan) [Certain].

**Complexity.** Time O(α(n)) amortised per operation, space O(n) [Certain].

```python
class DisjointSet:
    def __init__(self, n: int):
        self.parent = list(range(n))
        self.sz = [1] * n

    def _find(self, x: int) -> int:
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[x] != root:
            self.parent[x], x = root, self.parent[x]
        return root

    def union(self, u: int, v: int) -> bool:
        a, b = self._find(u), self._find(v)
        if a == b:
            return False
        if self.sz[a] < self.sz[b]:
            a, b = b, a
        self.parent[b] = a
        self.sz[a] += self.sz[b]
        return True

    def connected(self, u: int, v: int) -> bool:
        return self._find(u) == self._find(v)

    def size(self, u: int) -> int:
        return self.sz[self._find(u)]
```

## Interview choice
Approach 1 [Likely].
