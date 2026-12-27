# Largest BST in Binary Tree: solutions

[Largest BST in Binary Tree (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/largest-bst-in-binary-tree?category=faqs&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Check each subtree with an inorder walk.

**Complexity.** Time O(n^2), space O(h) [Certain].

```python
class Solution:
    def largestBST(self, root: Optional[TreeNode]) -> int:
        def walk(n):
            out, st, cur = [], [], n
            while cur or st:
                while cur:
                    st.append(cur)
                    cur = cur.left
                cur = st.pop()
                out.append(cur.val)
                cur = cur.right
            return out

        best, st = 0, [root]
        while st:
            x = st.pop()
            if x is None:
                continue
            vals = walk(x)
            if all(a < b for a, b in zip(vals, vals[1:])):
                best = max(best, len(vals))
            st += [x.left, x.right]
        return best
```

## Approach 1: Post-order with (is_bst, size, min, max)
**Idea.** Combine children's summaries. Tree DFS is taught on Day 16.

**Why it works.** A subtree is a BST exactly when both child subtrees are BSTs and every left value < node < every right value, which the children's max and min decide; sizes add. Each node is processed once [Certain].

**Complexity.** Time O(n), space O(n) for the summaries and stack [Certain].

```python
class Solution:
    def largestBST(self, root: Optional[TreeNode]) -> int:
        INF = float("inf")
        info = {None: (True, 0, INF, -INF)}
        best = 0
        st = [(root, False)]
        while st:
            n, done = st.pop()
            if n is None:
                continue
            if not done:
                st += [(n, True), (n.left, False), (n.right, False)]
                continue
            lb, ls, llo, lhi = info[n.left]
            rb, rs, rlo, rhi = info[n.right]
            if lb and rb and lhi < n.val < rlo:
                size = ls + rs + 1
                info[n] = (True, size, min(llo, n.val), max(rhi, n.val))
                best = max(best, size)
            else:
                info[n] = (False, 0, -INF, INF)
        return best
```

## Interview choice
Approach 1 [Likely].
