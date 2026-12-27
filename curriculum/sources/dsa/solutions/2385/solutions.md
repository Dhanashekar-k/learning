# 2385. Amount of Time for Binary Tree to Be Infected: solutions

[LeetCode 2385](https://leetcode.com/problems/amount-of-time-for-binary-tree-to-be-infected/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Distance from every node to start through their lowest common ancestor.

**Complexity.** Time O(n·h), space O(n) [Certain].

```python
class Solution:
    def amountOfTime(self, root: Optional[TreeNode], start: int) -> int:
        parent, depth, nodes, stack = {root: None}, {root: 0}, [], [root]
        s = None
        while stack:
            x = stack.pop()
            nodes.append(x)
            if x.val == start:
                s = x
            for c in (x.left, x.right):
                if c:
                    parent[c], depth[c] = x, depth[x] + 1
                    stack.append(c)

        def dist(a, b):
            d = 0
            while depth[a] > depth[b]:
                a, d = parent[a], d + 1
            while depth[b] > depth[a]:
                b, d = parent[b], d + 1
            while a is not b:
                a, b, d = parent[a], parent[b], d + 2
            return d

        return max(dist(x, s) for x in nodes)
```

## Approach 1: Parent links plus BFS
**Idea.** Treat the tree as an undirected graph and BFS from the start node. Taught on Days 17 and 23.

**Why it works.** The infection time of a node is its graph distance from start, which BFS computes level by level; the answer is the last level index [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
from collections import deque

class Solution:
    def amountOfTime(self, root: Optional[TreeNode], start: int) -> int:
        parent, stack, s = {root: None}, [root], None
        while stack:
            x = stack.pop()
            if x.val == start:
                s = x
            for c in (x.left, x.right):
                if c:
                    parent[c] = x
                    stack.append(c)
        seen, q, minutes = {s}, deque([s]), -1
        while q:
            minutes += 1
            for _ in range(len(q)):
                x = q.popleft()
                for y in (x.left, x.right, parent[x]):
                    if y and y not in seen:
                        seen.add(y)
                        q.append(y)
        return minutes
```

## Approach 2: One post-order pass
**Idea.** For each node, return its height, or (if start lies in its subtree) the negative distance from it down to start. At an ancestor of start, combine the distance to start on one side with the height of the other side.

**Why it works.** The farthest node from start is either below start (start's own height) or reached by going up to some ancestor a and then down the other branch: distance `dist(a, start) + 1 + height(other child)` [Certain].

**Complexity.** Time O(n), space O(n) for the explicit stack [Certain].

```python
class Solution:
    def amountOfTime(self, root: Optional[TreeNode], start: int) -> int:
        best = 0
        info = {None: (0, False)}            # node -> (value, found); value = height, or distance to start if found
        stack = [(root, False)]
        while stack:
            x, done = stack.pop()
            if x is None:
                continue
            if not done:
                stack += [(x, True), (x.right, False), (x.left, False)]
                continue
            (lv, lf), (rv, rf) = info[x.left], info[x.right]
            if x.val == start:
                best = max(best, max(lv, rv))      # spread downwards from start
                info[x] = (0, True)
            elif lf or rf:
                d, other = (lv, rv) if lf else (rv, lv)
                best = max(best, d + 1 + other)
                info[x] = (d + 1, True)
            else:
                info[x] = (1 + max(lv, rv), False)
        return best
```

## Interview choice
Approach 1 [Likely]; it is robust and easy to explain. Approach 2 is the one-pass answer for a follow-up.
