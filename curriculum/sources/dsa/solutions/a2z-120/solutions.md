# Minimum time taken to burn the BT from a given Node: solutions

[Minimum time taken to burn the BT from a given Node (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/minimum-time-taken-to-burn-the-bt-from-a-given-node?category=faqs--medium&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Distances through the lowest common ancestor.

**Complexity.** Time O(n · h), space O(n) [Certain].

```python
class Solution:
    def timeToBurnTree(self, root: Optional[TreeNode], start: int) -> int:
        parent, depth, st, s = {root: None}, {root: 0}, [root], None
        while st:
            x = st.pop()
            if x.val == start:
                s = x
            for c in (x.left, x.right):
                if c:
                    parent[c], depth[c] = x, depth[x] + 1
                    st.append(c)
        anc = {}
        cur = s
        while cur:
            anc[cur] = depth[s] - depth[cur]
            cur = parent[cur]
        best = 0
        for v in depth:
            cur, up = v, 0
            while cur not in anc:
                cur, up = parent[cur], up + 1
            best = max(best, up + anc[cur])
        return best
```

## Approach 1: Parent map plus BFS
**Idea.** Make the tree undirected and run BFS. BFS is taught on Day 17.

**Why it works.** Fire spreads along every tree edge in one second, so the burn time of a node is its graph distance from start, which BFS computes; the answer is the largest distance [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
from collections import deque

class Solution:
    def timeToBurnTree(self, root: Optional[TreeNode], start: int) -> int:
        parent, st, s = {root: None}, [root], None
        while st:
            x = st.pop()
            if x.val == start:
                s = x
            for c in (x.left, x.right):
                if c:
                    parent[c] = x
                    st.append(c)
        seen, q, t = {s}, deque([s]), -1
        while q:
            t += 1
            for _ in range(len(q)):
                x = q.popleft()
                for y in (x.left, x.right, parent[x]):
                    if y and y not in seen:
                        seen.add(y)
                        q.append(y)
        return t
```

## Interview choice
Approach 1 [Likely].
