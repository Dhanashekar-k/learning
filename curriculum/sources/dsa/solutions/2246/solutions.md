# 2246. Longest Path With Different Adjacent Characters: solutions

[LeetCode 2246](https://leetcode.com/problems/longest-path-with-different-adjacent-characters/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** From every node, explore all valid paths with DFS.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def longestPath(self, parent: List[int], s: str) -> int:
        n = len(parent)
        adj = [[] for _ in range(n)]
        for v in range(1, n):
            if s[v] != s[parent[v]]:
                adj[v].append(parent[v])
                adj[parent[v]].append(v)
        best = 1
        for start in range(n):
            stack = [(start, -1, 1)]
            while stack:
                u, prev, d = stack.pop()
                best = max(best, d)
                for v in adj[u]:
                    if v != prev:
                        stack.append((v, u, d + 1))
        return best
```

## Approach 1: Two best child chains, in reverse BFS order
**Idea.** Each node keeps its two longest valid downward chains. Tree DP is taught on Day 44.

**Why it works.** A valid path has a unique highest node v; below v it consists of at most two downward chains through children whose letters differ from v's, and the longest such path through v uses the two longest such chains. Reverse BFS order processes children before parents, so down[] values are final when used [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def longestPath(self, parent: List[int], s: str) -> int:
        n = len(parent)
        children = [[] for _ in range(n)]
        for v in range(1, n):
            children[parent[v]].append(v)
        order = [0]
        for u in order:
            order.extend(children[u])
        down = [1] * n
        best = 1
        for u in reversed(order):
            b1 = b2 = 0
            for c in children[u]:
                if s[c] != s[u]:
                    d = down[c]
                    if d > b1:
                        b1, b2 = d, b1
                    elif d > b2:
                        b2 = d
            down[u] = 1 + b1
            if 1 + b1 + b2 > best:
                best = 1 + b1 + b2
        return best
```

## Interview choice
Approach 1 [Likely]; it is the diameter pattern with an edge filter.
