# 269. Alien Dictionary: solutions

[LeetCode 269](https://leetcode.com/problems/alien-dictionary/) (Premium) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Several orders can be valid. The checker accepts any string that uses each letter once and keeps the given words sorted, and requires `""` exactly when the brute force finds no consistent order.

## Brute force
**Idea.** Try every permutation of the letters.

**Complexity.** Time O(k!·total length), space O(k) [Certain].

```python
from itertools import permutations

class Solution:
    def alienOrder(self, words: List[str]) -> str:
        letters = sorted(set("".join(words)))
        for perm in permutations(letters):
            rank = {c: i for i, c in enumerate(perm)}
            keys = [[rank[c] for c in w] for w in words]
            if all(keys[i] <= keys[i + 1] for i in range(len(keys) - 1)):
                return "".join(perm)
        return ""
```

## Approach 1: First-difference edges plus Kahn's algorithm
**Idea.** Each adjacent pair yields one ordering fact; topologically sort the letters. Taught on Day 24.

**Why it works.** A letter order sorts the list exactly when every adjacent pair is in order, which (unless one word is a proper prefix of the previous one) means exactly that the first differing letters are ordered. So valid orders are the topological orders of the edge graph, and Kahn's algorithm finds one or detects a cycle [Certain].

**Complexity.** Time O(C + 26^2) for C total characters, space O(26^2) [Certain].

```python
from collections import deque

class Solution:
    def alienOrder(self, words: List[str]) -> str:
        adj = {c: set() for w in words for c in w}
        indeg = {c: 0 for c in adj}
        for a, b in zip(words, words[1:]):
            for x, y in zip(a, b):
                if x != y:
                    if y not in adj[x]:
                        adj[x].add(y)
                        indeg[y] += 1
                    break
            else:
                if len(a) > len(b):
                    return ""
        q = deque(c for c in indeg if indeg[c] == 0)
        out = []
        while q:
            c = q.popleft()
            out.append(c)
            for d in adj[c]:
                indeg[d] -= 1
                if indeg[d] == 0:
                    q.append(d)
        return "".join(out) if len(out) == len(adj) else ""
```

## Approach 2: First-difference edges plus DFS post-order
**Idea.** The same edges; an iterative three-colour DFS outputs letters in reverse post-order and reports a cycle on a grey neighbour.

**Why it works.** Reverse post-order of a DAG is a topological order; a back edge means a cycle [Certain].

**Complexity.** Time O(C + 26^2), space O(26^2) [Certain].

```python
class Solution:
    def alienOrder(self, words: List[str]) -> str:
        adj = {c: [] for w in words for c in w}
        for a, b in zip(words, words[1:]):
            for x, y in zip(a, b):
                if x != y:
                    adj[x].append(y)
                    break
            else:
                if len(a) > len(b):
                    return ""
        color, out = {c: 0 for c in adj}, []
        for s in adj:
            if color[s]:
                continue
            color[s] = 1
            stack = [(s, iter(adj[s]))]
            while stack:
                v, it = stack[-1]
                nxt = next(it, None)
                if nxt is None:
                    color[v] = 2
                    out.append(v)
                    stack.pop()
                elif color[nxt] == 1:
                    return ""
                elif color[nxt] == 0:
                    color[nxt] = 1
                    stack.append((nxt, iter(adj[nxt])))
        return "".join(reversed(out))
```

## Interview choice
Approach 1 [Likely]; name the prefix trap explicitly before coding.
