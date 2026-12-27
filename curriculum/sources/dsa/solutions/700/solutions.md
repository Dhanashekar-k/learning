# 700. Search in a Binary Search Tree: solutions

[LeetCode 700](https://leetcode.com/problems/search-in-a-binary-search-tree/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

The checker serialises the returned subtree ([] for None).

## Brute force
**Idea.** Full traversal.

**Complexity.** Time O(n), space O(h) [Certain].

```python
class Solution:
    def searchBST(self, root: Optional[TreeNode], val: int) -> Optional[TreeNode]:
        st = [root]
        while st:
            x = st.pop()
            if x is None:
                continue
            if x.val == val:
                return x
            st += [x.left, x.right]
        return None
```

## Approach 1: Follow the search path
**Idea.** Go left or right by comparison. BSTs are taught on Day 17.

**Why it works.** In a BST every value in the left subtree is smaller and every value in the right subtree is larger, so val can only be on the path the comparisons choose [Certain].

**Complexity.** Time O(h), space O(1) [Certain].

```python
class Solution:
    def searchBST(self, root: Optional[TreeNode], val: int) -> Optional[TreeNode]:
        cur = root
        while cur and cur.val != val:
            cur = cur.left if val < cur.val else cur.right
        return cur
```

## Interview choice
Approach 1 [Likely].
