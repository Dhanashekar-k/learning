# 226. Invert Binary Tree: solutions

[LeetCode 226](https://leetcode.com/problems/invert-binary-tree/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Give every node coordinates (depth, position in the full level), mirror the positions, rebuild.

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def invertTree(self, root: Optional[TreeNode]) -> Optional[TreeNode]:
        coords, stack = {}, [(root, 0, 0)] if root else []
        while stack:
            node, d, i = stack.pop()
            coords[(d, (1 << d) - 1 - i)] = node.val
            if node.left:
                stack.append((node.left, d + 1, 2 * i))
            if node.right:
                stack.append((node.right, d + 1, 2 * i + 1))

        def build(d, i):
            if (d, i) not in coords:
                return None
            return TreeNode(coords[(d, i)], build(d + 1, 2 * i), build(d + 1, 2 * i + 1))

        return build(0, 0)
```

## Approach 1: Recursive swap
**Idea.** Mirror both subtrees and attach them swapped. Taught on Day 16.

**Why it works.** By induction: if both subtrees are mirrored correctly, putting the mirrored right one on the left and vice versa mirrors the whole tree. The tuple assignment evaluates both calls before assigning [Certain].

**Complexity.** Time O(n), space O(h) stack [Certain].

```python
class Solution:
    def invertTree(self, root: Optional[TreeNode]) -> Optional[TreeNode]:
        if root:
            root.left, root.right = self.invertTree(root.right), self.invertTree(root.left)
        return root
```

## Approach 2: Iterative, swap children at every node
**Idea.** Visit nodes with a queue (or stack) and swap each node's children. BFS is taught on Day 17.

**Why it works.** Mirroring is exactly "every node has its children swapped"; the order of visiting does not matter, and each node is visited once [Certain].

**Complexity.** Time O(n), space O(w) [Certain].

```python
from collections import deque

class Solution:
    def invertTree(self, root: Optional[TreeNode]) -> Optional[TreeNode]:
        q = deque([root]) if root else deque()
        while q:
            node = q.popleft()
            node.left, node.right = node.right, node.left
            if node.left:
                q.append(node.left)
            if node.right:
                q.append(node.right)
        return root
```

## Interview choice
Approach 1 [Likely]: one line once you say "swap at every node". Offer Approach 2 if recursion depth is a concern.
