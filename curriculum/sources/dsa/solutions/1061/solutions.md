# 1061. Lexicographically Smallest Equivalent String: solutions

[LeetCode 1061](https://leetcode.com/problems/lexicographically-smallest-equivalent-string/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Minimum-label propagation over the letter pairs until stable.

**Complexity.** Time O(26 · len(s1)), space O(26) [Certain].

```python
class Solution:
    def smallestEquivalentString(self, s1: str, s2: str, baseStr: str) -> str:
        label = {c: c for c in "abcdefghijklmnopqrstuvwxyz"}
        changed = True
        while changed:
            changed = False
            for a, b in zip(s1, s2):
                m = min(label[a], label[b])
                if label[a] != m or label[b] != m:
                    label[a] = label[b] = m
                    changed = True
        return "".join(label[c] for c in baseStr)
```

## Approach 1: Union-find with the smallest letter as root
**Idea.** Merge so that every root is the smallest letter of its class. Union-find is taught on Day 25.

**Why it works.** Invariant: each set's root is its minimum. Merging two sets under the smaller of their two roots preserves it, and the minimum of the union is the smaller minimum [Certain].

**Complexity.** Time O((len(s1) + len(baseStr)) · α(26)), space O(26) [Certain].

```python
class Solution:
    def smallestEquivalentString(self, s1: str, s2: str, baseStr: str) -> str:
        parent = list(range(26))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for a, b in zip(s1, s2):
            ra, rb = find(ord(a) - 97), find(ord(b) - 97)
            if ra != rb:
                parent[max(ra, rb)] = min(ra, rb)
        return "".join(chr(find(ord(c) - 97) + 97) for c in baseStr)
```

## Approach 2: Components of a 26-node graph
**Idea.** Build the letter graph, find each component by DFS, and map every letter to its component's smallest letter. DFS is taught on Day 24.

**Why it works.** Equivalence classes are the connected components of the graph whose edges are the given pairs [Certain].

**Complexity.** Time O(len(s1) + len(baseStr)), space O(26 + len(s1)) [Certain].

```python
class Solution:
    def smallestEquivalentString(self, s1: str, s2: str, baseStr: str) -> str:
        adj = {c: set() for c in "abcdefghijklmnopqrstuvwxyz"}
        for a, b in zip(s1, s2):
            adj[a].add(b)
            adj[b].add(a)
        rep = {}
        for c in "abcdefghijklmnopqrstuvwxyz":
            if c in rep:
                continue
            comp, stack = [c], [c]
            rep[c] = c
            while stack:
                x = stack.pop()
                for y in adj[x]:
                    if y not in rep:
                        rep[y] = c
                        comp.append(y)
                        stack.append(y)
            low = min(comp)
            for y in comp:
                rep[y] = low
        return "".join(rep[c] for c in baseStr)
```

## Interview choice
Approach 1 [Likely]; the smallest-root rule is the one idea to state.
