# 1448. Count Good Nodes in Binary Tree: solutions

[LeetCode 1448](https://leetcode.com/problems/count-good-nodes-in-binary-tree/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Record each node's parent; for every node, walk up and check that nothing above is larger.

**Complexity.** Time O(n·h), space O(n) [Certain].

```python
class Solution:
    def goodNodes(self, root: TreeNode) -> int:
        parent, order, stack = {root: None}, [], [root]
        while stack:
            node = stack.pop()
            order.append(node)
            for child in (node.left, node.right):
                if child:
                    parent[child] = node
                    stack.append(child)
        count = 0
        for node in order:
            up, good = parent[node], True
            while up:
                if up.val > node.val:
                    good = False
                    break
                up = parent[up]
            count += good
        return count
```

## Approach 1: Iterative DFS carrying the path maximum
**Idea.** Push `(node, max above it)`; count nodes at least that large. Taught on Day 16.

**Why it works.** Invariant: each stack entry carries the exact maximum of the node's strict ancestors, because a child's value is `max(parent's carried value, parent.val)` [Certain].

**Complexity.** Time O(n), space O(h) [Certain]. Iterative, so a 10^5-deep path is fine.

```python
class Solution:
    def goodNodes(self, root: TreeNode) -> int:
        count, stack = 0, [(root, float("-inf"))]
        while stack:
            node, high = stack.pop()
            if node.val >= high:
                count += 1
                high = node.val
            if node.left:
                stack.append((node.left, high))
            if node.right:
                stack.append((node.right, high))
        return count
```

## Approach 2: Recursive DFS
**Idea.** The same with recursion: return 1 if good plus the counts of both subtrees.

**Why it works.** Same invariant, carried in the argument [Certain].

**Complexity.** Time O(n), space O(h) stack: a path of 10^5 nodes exceeds Python's default limit of 1000; LeetCode's limit is [Unclear] [Certain].

```python
class Solution:
    def goodNodes(self, root: TreeNode) -> int:
        def dfs(node, high):
            if node is None:
                return 0
            good = node.val >= high
            high = max(high, node.val)
            return good + dfs(node.left, high) + dfs(node.right, high)

        return dfs(root, root.val)
```

## Approach 3: BFS carrying the path maximum
**Idea.** The same state in a queue, level by level. BFS is taught on Day 17.

**Why it works.** Each node is enqueued once with its ancestors' maximum [Certain].

**Complexity.** Time O(n), space O(w) [Certain].

```python
from collections import deque

class Solution:
    def goodNodes(self, root: TreeNode) -> int:
        count, q = 0, deque([(root, root.val)])
        while q:
            node, high = q.popleft()
            if node.val >= high:
                count += 1
            high = max(high, node.val)
            for child in (node.left, node.right):
                if child:
                    q.append((child, high))
        return count
```

## Interview choice
Approach 2 [Likely] for clarity, with a sentence about recursion depth and Approach 1 as the fix.
