# 990. Satisfiability of Equality Equations: solutions

[LeetCode 990](https://leetcode.com/problems/satisfiability-of-equality-equations/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every assignment of values 0..k − 1 to the k variables.

**Complexity.** Time O(k^k · E), space O(k) [Certain].

```python
from itertools import product

class Solution:
    def equationsPossible(self, equations: List[str]) -> bool:
        names = sorted({e[0] for e in equations} | {e[3] for e in equations})
        idx = {c: i for i, c in enumerate(names)}
        k = len(names)
        for vals in product(range(k), repeat=k):
            if all((vals[idx[e[0]]] == vals[idx[e[3]]]) == (e[1] == "=") for e in equations):
                return True
        return False
```

## Approach 1: Union-find, equalities then inequalities
**Idea.** Merge all "==" pairs, then check every "!=" pair. Taught on Day 25.

**Why it works.** Equality is transitive, so the sets after all unions are exactly the groups forced equal. If no "!=" falls inside a set, giving each set a distinct integer satisfies everything; if one does, its two sides are forced equal and unequal at once [Certain].

**Complexity.** Time O(E · α(26)), space O(26) [Certain].

```python
class Solution:
    def equationsPossible(self, equations: List[str]) -> bool:
        parent = list(range(26))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for e in equations:
            if e[1] == "=":
                parent[find(ord(e[0]) - 97)] = find(ord(e[3]) - 97)
        for e in equations:
            if e[1] == "!" and find(ord(e[0]) - 97) == find(ord(e[3]) - 97):
                return False
        return True
```

## Approach 2: Colour components with DFS, then check
**Idea.** Build an undirected graph of "==" edges, label each component by DFS, then check "!=" pairs. DFS is taught on Day 24.

**Why it works.** Components of the equality graph are the forced-equal groups, as in Approach 1 [Certain].

**Complexity.** Time O(E + 26), space O(E + 26) [Certain].

```python
class Solution:
    def equationsPossible(self, equations: List[str]) -> bool:
        adj = [[] for _ in range(26)]
        for e in equations:
            if e[1] == "=":
                a, b = ord(e[0]) - 97, ord(e[3]) - 97
                adj[a].append(b)
                adj[b].append(a)
        comp = [-1] * 26
        for s in range(26):
            if comp[s] >= 0:
                continue
            comp[s] = s
            stack = [s]
            while stack:
                x = stack.pop()
                for y in adj[x]:
                    if comp[y] < 0:
                        comp[y] = s
                        stack.append(y)
        return all(comp[ord(e[0]) - 97] != comp[ord(e[3]) - 97] for e in equations if e[1] == "!")
```

## Interview choice
Approach 1 [Likely]; the two-pass order is the whole trick.
