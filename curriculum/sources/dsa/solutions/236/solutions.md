# 236. Lowest Common Ancestor of a Binary Tree: solutions

[LeetCode 236](https://leetcode.com/problems/lowest-common-ancestor-of-a-binary-tree/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Among the nodes whose subtree contains both p and q, return the deepest.

**Complexity.** Time O(n^2) worst case, space O(h) [Certain].

```python
class Solution:
    def lowestCommonAncestor(self, root: 'TreeNode', p: 'TreeNode', q: 'TreeNode') -> 'TreeNode':
        def contains(node, target):
            return node is not None and (node is target or contains(node.left, target) or contains(node.right, target))

        best, best_depth = None, -1
        stack = [(root, 0)]
        while stack:
            node, d = stack.pop()
            if node is None:
                continue
            if d > best_depth and contains(node, p) and contains(node, q):
                best, best_depth = node, d
            stack += [(node.left, d + 1), (node.right, d + 1)]
        return best
```

## Approach 1: Post-order DFS that reports what it found
**Idea.** Each call returns p, q, the answer, or None; the first node that receives non-None from both sides is the answer. Taught on Day 16.

**Why it works.** If the LCA is a node v other than p and q, then p and q lie in different subtrees of v, both calls return non-None, and v is returned; no ancestor of v sees non-None from both sides, so v propagates to the top. If p is an ancestor of q, the call at p returns p at once and nothing else is found elsewhere, so p propagates; it is the answer [Certain].

**Complexity.** Time O(n), space O(h) stack [Certain].

```python
class Solution:
    def lowestCommonAncestor(self, root: 'TreeNode', p: 'TreeNode', q: 'TreeNode') -> 'TreeNode':
        if root is None or root is p or root is q:
            return root
        l = self.lowestCommonAncestor(root.left, p, q)
        r = self.lowestCommonAncestor(root.right, p, q)
        if l and r:
            return root
        return l or r
```

## Approach 2: Parent pointers and an ancestor set
**Idea.** Traverse iteratively recording each node's parent until both p and q are seen; collect p's ancestors in a set; walk up from q until a node is in the set.

**Why it works.** The ancestors of q, walked upward, meet p's ancestor set first at the deepest common ancestor [Certain].

**Complexity.** Time O(n), space O(n) [Certain]. No recursion; good for very deep trees.

```python
class Solution:
    def lowestCommonAncestor(self, root: 'TreeNode', p: 'TreeNode', q: 'TreeNode') -> 'TreeNode':
        parent, stack = {root: None}, [root]
        while p not in parent or q not in parent:
            node = stack.pop()
            for child in (node.left, node.right):
                if child:
                    parent[child] = node
                    stack.append(child)
        ancestors = set()
        while p:
            ancestors.add(p)
            p = parent[p]
        while q not in ancestors:
            q = parent[q]
        return q
```

## Approach 3: Compare the two root paths
**Idea.** Find the root-to-p and root-to-q paths with an iterative DFS that keeps one shared path list (append on entering a node, pop on leaving it); the last node the two paths share is the answer.

**Why it works.** Invariant: while a node is being explored, `path` is exactly the chain from the root to it. Both paths start at the root and agree exactly on the common ancestors, so the last shared node is the deepest one [Certain].

**Complexity.** Time O(n), space O(h) [Certain].

```python
class Solution:
    def lowestCommonAncestor(self, root: 'TreeNode', p: 'TreeNode', q: 'TreeNode') -> 'TreeNode':
        def path_to(target):
            path, stack = [], [(root, False)]
            while stack:
                node, leaving = stack.pop()
                if leaving:
                    path.pop()
                    continue
                path.append(node)
                if node is target:
                    return path
                stack.append((node, True))
                for child in (node.right, node.left):
                    if child:
                        stack.append((child, False))
            return []

        a, b = path_to(p), path_to(q)
        i = 0
        while i < min(len(a), len(b)) and a[i] is b[i]:
            i += 1
        return a[i - 1]
```

## Interview choice
Approach 1 [Likely]; be ready to argue the "p is an ancestor of q" case, which is the usual follow-up question. Approach 2 is the answer to "what if nodes had parent pointers" (LeetCode 1650).
