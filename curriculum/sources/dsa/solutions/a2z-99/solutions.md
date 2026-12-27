# Two sum in BST: solutions

[Two Sum IV - Input is a BST (LeetCode 653, Striver A2Z item)](https://leetcode.com/problems/two-sum-iv-input-is-a-bst/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every pair of values.

**Complexity.** Time O(n^2), space O(n) [Certain].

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
    def findTarget(self, root: Optional[TreeNode], k: int) -> bool:
        vals = inorder(root)
        return any(vals[i] + vals[j] == k for i in range(len(vals)) for j in range(i + 1, len(vals)))
```

## Approach 1: Hash set during traversal
**Idea.** Look for k − x among values already seen. Hash sets are taught on Day 3.

**Why it works.** Any valid pair is found when its second node is visited, since the first value is already in the set [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def findTarget(self, root: Optional[TreeNode], k: int) -> bool:
        seen, st = set(), [root]
        while st:
            x = st.pop()
            if x is None:
                continue
            if k - x.val in seen:
                return True
            seen.add(x.val)
            st += [x.left, x.right]
        return False
```

## Approach 2: Two BST iterators
**Idea.** Two pointers over inorder without storing it. Taught on Days 4 and 17.

**Why it works.** The iterators produce the sorted values from both ends; the two-pointer argument on sorted data applies, and distinct values guarantee different nodes until they meet [Certain].

**Complexity.** Time O(n), space O(h) [Certain].

```python
class Solution:
    def findTarget(self, root: Optional[TreeNode], k: int) -> bool:
        lo, hi = [], []

        def push_left(n):
            while n:
                lo.append(n)
                n = n.left

        def push_right(n):
            while n:
                hi.append(n)
                n = n.right

        push_left(root)
        push_right(root)
        while lo and hi:
            a, b = lo[-1], hi[-1]
            if a is b or a.val >= b.val:
                return False
            s = a.val + b.val
            if s == k:
                return True
            if s < k:
                lo.pop()
                push_left(a.right)
            else:
                hi.pop()
                push_right(b.left)
        return False
```

## Interview choice
Approach 1 for speed of writing; Approach 2 when asked to use the BST order [Likely].
