# Floor and Ceil in a BST: solutions

[Floor and Ceil in a BST (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/floor-and-ceil-in-a-bst?category=theory-and-basics&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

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
    def floorCeilOfBST(self, root: Optional[TreeNode], key: int) -> List[int]:
        vals = inorder(root)
        fl = max((v for v in vals if v <= key), default=-1)
        ce = min((v for v in vals if v >= key), default=-1)
        return [fl, ce]
```

## Approach 1: One walk with two candidates
**Idea.** Track the best floor and ceil on the search path. BSTs are taught on Day 17.

**Why it works.** The floor and ceil both lie on the search path for key: any value off the path is separated from key by a path node that is closer on the same side [Certain].

**Complexity.** Time O(h), space O(1) [Certain].

```python
class Solution:
    def floorCeilOfBST(self, root: Optional[TreeNode], key: int) -> List[int]:
        fl = ce = -1
        cur = root
        while cur:
            if cur.val == key:
                return [key, key]
            if cur.val < key:
                fl = cur.val
                cur = cur.right
            else:
                ce = cur.val
                cur = cur.left
        return [fl, ce]
```

## Interview choice
Approach 1 [Likely].
