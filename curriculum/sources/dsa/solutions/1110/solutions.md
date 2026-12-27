# 1110. Delete Nodes And Return Forest: solutions

[LeetCode 1110](https://leetcode.com/problems/delete-nodes-and-return-forest/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

The forest may be returned in any order; the checker compares sorted serialisations.

## Brute force
**Idea.** Delete one value at a time, re-walking the forest.

**Complexity.** Time O(n · d), space O(n) [Certain].

```python
class Solution:
    def delNodes(self, root: Optional[TreeNode], to_delete: List[int]) -> List[TreeNode]:
        forest = [root]
        for v in to_delete:
            new = []
            for r in forest:
                if r.val == v:
                    new += [c for c in (r.left, r.right) if c]
                    continue
                new.append(r)
                stack = [r]
                while stack:
                    x = stack.pop()
                    for side in ("left", "right"):
                        c = getattr(x, side)
                        if c is None:
                            continue
                        if c.val == v:
                            setattr(x, side, None)
                            new += [g for g in (c.left, c.right) if g]
                        else:
                            stack.append(c)
            forest = new
        return forest
```

## Approach 1: One post-order DFS with a parent-deleted flag
**Idea.** Pass down whether the parent is gone; return whether the node survives. Tree DFS is taught on Day 16.

**Why it works.** A surviving node is a forest root exactly when it has no surviving parent: either it is the root or its parent is deleted. Each child's link is replaced by the child's return value, which is None exactly when the child is deleted, so surviving parents never point to deleted nodes [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def delNodes(self, root: Optional[TreeNode], to_delete: List[int]) -> List[TreeNode]:
        dele = set(to_delete)
        roots = []

        def go(node, parent_gone):
            if node is None:
                return None
            gone = node.val in dele
            if not gone and parent_gone:
                roots.append(node)
            node.left = go(node.left, gone)
            node.right = go(node.right, gone)
            return None if gone else node

        go(root, True)
        return roots
```

## Interview choice
Approach 1 [Likely].
