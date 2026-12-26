# Coverage lesson: iterative traversals, Morris traversal and tree views

*New (Dec 2026). Covers Striver A2Z step 12: traversals, "traversal in constant space", the views (top, bottom, vertical, boundary) and the construction problems. Attempt each "Before you read" box first.*

## 1. Traversals without recursion

> **Before you read.** Recursion keeps a stack for you. Write in-order traversal with an explicit stack, and say what the stack holds.

**In-order invariant:** the stack holds the ancestors whose left subtrees are being visited and that have not been output yet, deepest on top.

```python
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val, self.left, self.right = val, left, right

def inorder(root):
    out, st, cur = [], [], root
    while cur or st:
        while cur:                        # go as far left as possible
            st.append(cur); cur = cur.left
        cur = st.pop()
        out.append(cur.val)
        cur = cur.right
    return out

def preorder(root):
    out, st = [], [root] if root else []
    while st:
        node = st.pop()
        out.append(node.val)
        if node.right: st.append(node.right)   # right first, so left is processed first
        if node.left: st.append(node.left)
    return out

def postorder(root):
    # pre-order with the children swapped is root, right, left; reversed it is left, right, root
    out, st = [], [root] if root else []
    while st:
        node = st.pop()
        out.append(node.val)
        if node.left: st.append(node.left)
        if node.right: st.append(node.right)
    return out[::-1]
```

Striver's "all three in one traversal" pushes (node, state) pairs where the state counts visits: first visit is pre-order, second is in-order, third is post-order. It is a nice exercise in making a recursion's hidden state explicit.

## 2. Morris traversal: O(1) extra space

> **Before you read.** The stack in section 1 exists so that you can get back to a node after finishing its left subtree. Where in the tree could you store that return address temporarily, without extra memory?

In the rightmost node of the left subtree (the in-order predecessor), whose `right` pointer is None. Point it at the current node (a temporary "thread"), go left, and when you arrive back through the thread, remove it.

```python
def morris_inorder(root):
    out, cur = [], root
    while cur:
        if cur.left is None:
            out.append(cur.val)
            cur = cur.right
        else:
            pred = cur.left
            while pred.right and pred.right is not cur:
                pred = pred.right
            if pred.right is None:        # first arrival: thread and go left
                pred.right = cur
                cur = cur.left
            else:                         # back through the thread: left subtree done
                pred.right = None
                out.append(cur.val)
                cur = cur.right
    return out
```

**Costs.** O(n) time: each edge is walked at most a constant number of times (finding predecessors visits each left subtree's right spine twice in total). O(1) extra space. The tree is restored when the traversal finishes, but it is temporarily modified, so it is not safe if another thread reads the tree concurrently. Morris pre-order is the same walk, appending `cur.val` when the thread is created instead of when it is removed.

## 3. Views

Give every node a horizontal distance `x` (root 0, left child x - 1, right child x + 1) and a depth.

- **Vertical order:** group nodes by x, ordered by x; within a column by depth, then (LeetCode 987) by value. Collect (x, depth, value) with a DFS and sort: O(n log n).
- **Top view:** for each x, the node with the smallest depth. Use BFS, so the first node seen in a column is the top one.
- **Bottom view:** for each x, the last node in BFS order (the deepest; on ties, the later one in level order).
- **Left and right views:** the first and last node of each BFS level.
- **Boundary traversal:** the root, then the left boundary top-down without leaves, then all leaves left to right, then the right boundary bottom-up without leaves. Three separate walks, each with its own rule, is cleaner than one clever walk.

```python
from collections import deque

def top_view(root):
    first, q = {}, deque([(root, 0)]) if root else deque()
    while q:
        node, x = q.popleft()
        first.setdefault(x, node.val)     # BFS: the first node seen in a column is the top one
        if node.left: q.append((node.left, x - 1))
        if node.right: q.append((node.right, x + 1))
    return [first[x] for x in sorted(first)]
```

## 4. Which traversals determine a tree

With distinct values, in-order together with pre-order or with post-order determines the tree: pre-order (or post-order) names the root, and in-order splits the rest into left and right subtrees. Pre-order with post-order does not, in general: a root with one child gives the same two sequences whether the child is on the left or the right. That is the answer to Striver's "requirements to construct a unique binary tree".

## Traps

- In iterative in-order, testing only `while st`: the loop must also run while `cur` is not None.
- In Morris traversal, forgetting to remove the thread: the tree is left with a cycle.
- Using DFS for the top view without tracking depth: DFS can reach a deeper node in a column before a shallower one.

## Practice

Today's Striver A2Z bank (the traversals, Morris in-order and pre-order, the views, maximum width, burning tree, construction from post-order and in-order). LeetCode 94, 144 and 145 iteratively, then 94 again with Morris, all from a blank editor.
