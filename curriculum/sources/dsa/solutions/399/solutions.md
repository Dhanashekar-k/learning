# 399. Evaluate Division: solutions

[LeetCode 399](https://leetcode.com/problems/evaluate-division/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Answers are floats; the checker compares them with a relative tolerance of 1e-9.

## Brute force
**Idea.** DFS per query on the ratio graph.

**Complexity.** Time O(q · (V + E)), space O(V + E) [Certain].

```python
from collections import defaultdict

class Solution:
    def calcEquation(self, equations: List[List[str]], values: List[float], queries: List[List[str]]) -> List[float]:
        g = defaultdict(list)
        for (a, b), v in zip(equations, values):
            g[a].append((b, v))
            g[b].append((a, 1 / v))
        out = []
        for c, d in queries:
            if c not in g or d not in g:
                out.append(-1.0)
                continue
            stack, seen, ans = [(c, 1.0)], {c}, -1.0
            while stack:
                x, acc = stack.pop()
                if x == d:
                    ans = acc
                    break
                for y, v in g[x]:
                    if y not in seen:
                        seen.add(y)
                        stack.append((y, acc * v))
            out.append(ans)
        return out
```

## Approach 1: Weighted union-find
**Idea.** Keep each variable's ratio to its root. Union-find is taught on Day 25.

**Why it works.** Invariant: w[x] = x / parent(x), and after find, w[x] = x / root(x). For an equation a / b = v with roots ra, rb, attaching ra under rb with w[ra] = v · w[b] / w[a] makes a / rb = w[a] · w[ra] = v · w[b] = v · b / rb, which matches a / b = v. Then c / d = (c / r) / (d / r) [Certain].

**Complexity.** Time O((E + q) · α(V)), space O(V) [Certain].

```python
class Solution:
    def calcEquation(self, equations: List[List[str]], values: List[float], queries: List[List[str]]) -> List[float]:
        parent, w = {}, {}

        def find(x):
            if parent[x] != x:
                root = find(parent[x])
                w[x] *= w[parent[x]]
                parent[x] = root
            return parent[x]

        for (a, b), v in zip(equations, values):
            for x in (a, b):
                if x not in parent:
                    parent[x], w[x] = x, 1.0
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[ra] = rb
                w[ra] = v * w[b] / w[a]
        out = []
        for c, d in queries:
            if c not in parent or d not in parent or find(c) != find(d):
                out.append(-1.0)
            else:
                out.append(w[c] / w[d])
        return out
```

## Interview choice
Approach 1 if asked for efficiency; the DFS is fully acceptable at these sizes and easier to explain [Likely].
