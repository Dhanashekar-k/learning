# 2196. Create Binary Tree From Descriptions: solutions

[LeetCode 2196](https://leetcode.com/problems/create-binary-tree-from-descriptions/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Build nodes; find the root by scanning for a parent that is never a child.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def createBinaryTree(self, descriptions: List[List[int]]) -> Optional[TreeNode]:
        nodes = {}
        for p, c, left in descriptions:
            pn = nodes.setdefault(p, TreeNode(p))
            cn = nodes.setdefault(c, TreeNode(c))
            if left:
                pn.left = cn
            else:
                pn.right = cn
        for p, _, _ in descriptions:
            if all(c != p for _, c, _ in descriptions):
                return nodes[p]
        return None
```

## Approach 1: Node map plus a set of children
**Idea.** The root is the parent value that never appears as a child. Hash maps are taught on Day 3.

**Why it works.** In a tree every node except the root has exactly one parent, so every value except the root's appears as a child; the root appears as a parent (n ≥ 1 links) [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def createBinaryTree(self, descriptions: List[List[int]]) -> Optional[TreeNode]:
        nodes, children = {}, set()
        for p, c, left in descriptions:
            pn = nodes.get(p)
            if pn is None:
                pn = nodes[p] = TreeNode(p)
            cn = nodes.get(c)
            if cn is None:
                cn = nodes[c] = TreeNode(c)
            if left:
                pn.left = cn
            else:
                pn.right = cn
            children.add(c)
        for p, _, _ in descriptions:
            if p not in children:
                return nodes[p]
        return None
```

## Interview choice
Approach 1 [Likely].
