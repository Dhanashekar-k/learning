# Inorder successor and predecessor in BST: solutions

[Inorder successor and predecessor in BST (Striver A2Z item; LeetCode 285 is the successor half)](https://leetcode.com/problems/inorder-successor-in-bst/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Sorted inorder list, then scan.

**Complexity.** Time O(n), space O(n) [Certain].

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
    def succPredBST(self, root: Optional[TreeNode], key: int) -> List[int]:
        vals = inorder(root)
        pred = max((v for v in vals if v < key), default=-1)
        succ = min((v for v in vals if v > key), default=-1)
        return [pred, succ]
```

## Approach 1: Two candidate walks
**Idea.** Walk down once for each side. BSTs are taught on Day 17.

**Why it works.** The successor is the smallest value above key; on the search walk every node above key is a candidate and going left only finds smaller candidates, so the last one taken is the answer. The predecessor is the mirror argument [Certain].

**Complexity.** Time O(h), space O(1) [Certain].

```python
class Solution:
    def succPredBST(self, root: Optional[TreeNode], key: int) -> List[int]:
        succ, cur = -1, root
        while cur:
            if cur.val > key:
                succ = cur.val
                cur = cur.left
            else:
                cur = cur.right
        pred, cur = -1, root
        while cur:
            if cur.val < key:
                pred = cur.val
                cur = cur.right
            else:
                cur = cur.left
        return [pred, succ]
```

## Interview choice
Approach 1 [Likely].
