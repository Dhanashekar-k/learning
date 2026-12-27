# 1372. Longest ZigZag Path in a Binary Tree: solutions

[LeetCode 1372](https://leetcode.com/problems/longest-zigzag-path-in-a-binary-tree/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** From every node, walk both zigzags until they stop.

**Complexity.** Time O(n · h), space O(n) for the node list [Certain].

```python
class Solution:
    def longestZigZag(self, root: Optional[TreeNode]) -> int:
        nodes, stack = [], [root]
        while stack:
            x = stack.pop()
            if x:
                nodes.append(x)
                stack += [x.left, x.right]
        best = 0
        for start in nodes:
            for go_left in (True, False):
                node, steps, left = start, 0, go_left
                while True:
                    node = node.left if left else node.right
                    if node is None:
                        break
                    steps += 1
                    left = not left
                best = max(best, steps)
        return best
```

## Approach 1: Top-down lengths with an explicit stack
**Idea.** Carry the zigzag lengths ending at each node by a left move and by a right move. Tree traversal is taught on Day 16.

**Why it works.** A zigzag ending at a left child by a left move continues the parent's zigzag that ended by a right move (or starts fresh at the parent, length 1 when r = 0); a zigzag ending by a right move at a left child is impossible, so it is 0. Symmetrically for right children. Every downward zigzag ends at some node and is counted there [Certain].

**Complexity.** Time O(n), space O(n) for the stack [Certain].

```python
class Solution:
    def longestZigZag(self, root: Optional[TreeNode]) -> int:
        best = 0
        stack = [(root, 0, 0)]
        while stack:
            node, l, r = stack.pop()
            if l > best:
                best = l
            if r > best:
                best = r
            if node.left:
                stack.append((node.left, r + 1, 0))
            if node.right:
                stack.append((node.right, 0, l + 1))
        return best
```

## Approach 2: Bottom-up recursion returning two lengths
**Idea.** Each call returns the longest zigzag starting at the node going left first and going right first. DP on trees is practised on Day 33.

**Why it works.** Starting at a node and moving left, the path continues as the left child's "right first" zigzag, so it is 1 + that value (−1 for a missing child gives 0) [Certain]. Depth reaches n on a path-shaped tree, so the limit is raised; plain Python recursion handles 10^5 frames on CPython 3.14 [Likely].

**Complexity.** Time O(n), space O(h) recursion [Certain].

```python
import sys

class Solution:
    def longestZigZag(self, root: Optional[TreeNode]) -> int:
        sys.setrecursionlimit(200000)
        best = 0

        def go(node):
            nonlocal best
            if node is None:
                return -1, -1
            left_first = 1 + go(node.left)[1]
            right_first = 1 + go(node.right)[0]
            best = max(best, left_first, right_first)
            return left_first, right_first

        go(root)
        return best
```

## Interview choice
Approach 1 [Likely]; no recursion-depth risk and the state is easy to explain.
