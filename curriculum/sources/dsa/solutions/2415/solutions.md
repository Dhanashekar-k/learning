# 2415. Reverse Odd Levels of Binary Tree: solutions

[LeetCode 2415](https://leetcode.com/problems/reverse-odd-levels-of-binary-tree/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** For each node at an odd level, walk from the root to its mirror position and swap values once per pair.

**Complexity.** Time O(n log n), space O(log n) [Certain].

```python
class Solution:
    def reverseOddLevels(self, root: Optional[TreeNode]) -> Optional[TreeNode]:
        def node_at(depth, pos):
            x = root
            for b in range(depth - 1, -1, -1):
                x = x.right if pos >> b & 1 else x.left
            return x

        levels, x = 0, root
        while x:
            levels += 1
            x = x.left
        for depth in range(1, levels, 2):
            width = 1 << depth
            for pos in range(width // 2):
                a, b = node_at(depth, pos), node_at(depth, width - 1 - pos)
                a.val, b.val = b.val, a.val
        return root
```

## Approach 1: BFS, reverse values at odd levels
**Idea.** Process level lists; at odd depths, write the values back in reverse order. Taught on Day 17.

**Why it works.** In a perfect tree each level list holds the nodes left to right, so reversing the values on that list is exactly the required reversal; links are untouched [Certain].

**Complexity.** Time O(n), space O(n) for the widest level [Certain].

```python
class Solution:
    def reverseOddLevels(self, root: Optional[TreeNode]) -> Optional[TreeNode]:
        level, depth = [root], 0
        while level and level[0]:
            if depth % 2:
                vals = [x.val for x in level][::-1]
                for x, v in zip(level, vals):
                    x.val = v
            level = [c for x in level for c in (x.left, x.right) if c]
            depth += 1
        return root
```

## Approach 2: DFS on mirror pairs
**Idea.** Recurse on pairs of mirror nodes: `(a.left, b.right)` and `(a.right, b.left)`; swap their values when their depth is odd.

**Why it works.** Starting from `(root.left, root.right)`, the pairs visited are exactly the mirror pairs at every depth; each pair is visited once, so each odd-level swap happens once [Certain].

**Complexity.** Time O(n), space O(log n) stack [Certain].

```python
class Solution:
    def reverseOddLevels(self, root: Optional[TreeNode]) -> Optional[TreeNode]:
        def go(a, b, depth):
            if a is None:
                return
            if depth % 2:
                a.val, b.val = b.val, a.val
            go(a.left, b.right, depth + 1)
            go(a.right, b.left, depth + 1)

        go(root.left, root.right, 1)
        return root
```

## Interview choice
Approach 1 [Likely]; Approach 2 is a neat O(log n)-space alternative worth mentioning.
