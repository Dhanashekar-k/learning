# 124. Binary Tree Maximum Path Sum: solutions

[LeetCode 124](https://leetcode.com/problems/binary-tree-maximum-path-sum/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Treat the tree as an undirected graph; from every node, walk to every other node accumulating the path sum.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def maxPathSum(self, root: Optional[TreeNode]) -> int:
        adj, stack = {}, [root]
        while stack:
            x = stack.pop()
            adj.setdefault(x, [])
            for child in (x.left, x.right):
                if child:
                    adj[x].append(child)
                    adj.setdefault(child, []).append(x)
                    stack.append(child)
        best = float("-inf")
        for start in adj:
            stack = [(start, None, start.val)]
            while stack:
                node, parent, s = stack.pop()
                best = max(best, s)
                for nxt in adj[node]:
                    if nxt is not parent:
                        stack.append((nxt, node, s + nxt.val))
        return best
```

## Approach 1: Post-order gains, recursive
**Idea.** Return the best one-sided downward gain; record the best two-sided path at each node. Taught on Day 16.

**Why it works.** Every path has a unique highest node v; the best path with highest node v takes v plus, on each side, either nothing or the best downward path from that child, which is `max(0, gain(child))`. `gain(node)` is correct by induction, and the answer is the maximum over all v [Certain].

**Complexity.** Time O(n), space O(h) stack [Certain].

```python
class Solution:
    def maxPathSum(self, root: Optional[TreeNode]) -> int:
        best = float("-inf")

        def gain(node):
            nonlocal best
            if node is None:
                return 0
            l = max(0, gain(node.left))
            r = max(0, gain(node.right))
            best = max(best, node.val + l + r)
            return node.val + max(l, r)

        gain(root)
        return best
```

## Approach 2: Post-order gains, iterative
**Idea.** The same computation with an explicit post-order stack and a dictionary of gains.

**Why it works.** Children are processed before parents, so both gains are known when a node is handled [Certain].

**Complexity.** Time O(n), space O(n); no recursion limit on 3·10^4-deep paths [Certain].

```python
class Solution:
    def maxPathSum(self, root: Optional[TreeNode]) -> int:
        gain, best = {None: 0}, float("-inf")
        stack = [(root, False)]
        while stack:
            node, done = stack.pop()
            if node is None:
                continue
            if done:
                l, r = max(0, gain[node.left]), max(0, gain[node.right])
                best = max(best, node.val + l + r)
                gain[node] = node.val + max(l, r)
            else:
                stack += [(node, True), (node.right, False), (node.left, False)]
        return best
```

## Interview choice
Approach 1 [Likely]; explain the one-sided return versus two-sided record before coding, and the minus-infinity start.
