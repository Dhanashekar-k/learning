# Insert a given node in BST: solutions

[Insert into a Binary Search Tree (LeetCode 701, Striver A2Z item)](https://leetcode.com/problems/insert-into-a-binary-search-tree/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Any valid BST containing the original values and val is accepted.

## Brute force
**Idea.** Rebuild a balanced BST.

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
def inorder(root):
    out, st, cur = [], [], root
    while cur or st:
        while cur:
            st.append(cur)
            cur = cur.left
        cur = st.pop()
        out.append(cur.val)
        cur = cur.right
    return out


class Solution:
    def insertIntoBST(self, root: Optional[TreeNode], val: int) -> Optional[TreeNode]:
        vals = sorted((inorder(root) if root else []) + [val])

        def build(lo, hi):
            if lo > hi:
                return None
            mid = (lo + hi) // 2
            return TreeNode(vals[mid], build(lo, mid - 1), build(mid + 1, hi))

        return build(0, len(vals) - 1)
```

## Approach 1: Walk to the empty slot
**Idea.** Leaf insertion. BSTs are taught on Day 17.

**Why it works.** Every node on the path is compared correctly with val, and val becomes a leaf on the side the comparisons choose, so the BST order holds everywhere [Certain].

**Complexity.** Time O(h), space O(1) [Certain].

```python
class Solution:
    def insertIntoBST(self, root: Optional[TreeNode], val: int) -> Optional[TreeNode]:
        node = TreeNode(val)
        if root is None:
            return node
        cur = root
        while True:
            if val < cur.val:
                if cur.left is None:
                    cur.left = node
                    break
                cur = cur.left
            else:
                if cur.right is None:
                    cur.right = node
                    break
                cur = cur.right
        return root
```

## Interview choice
Approach 1 [Likely].
