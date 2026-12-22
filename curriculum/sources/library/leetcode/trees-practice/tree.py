"""
tree.py — local practice harness for binary-tree problems.
Put this next to your solution files and `from tree import *`.
Python 3 only.
"""
from collections import deque


class TreeNode:
    """Exactly LeetCode's class, plus a __repr__ so printing is useful."""
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

    def __repr__(self):
        return f"TreeNode({self.val})"


class Node:
    """LeetCode's N-ary node. Note the default: NOT children=[]."""
    def __init__(self, val=None, children=None):
        self.val = val
        self.children = children if children is not None else []

    def __repr__(self):
        return f"Node({self.val})"


# ---------------------------------------------------------------- build

def build(vals):
    """LeetCode's compact level-order list -> tree.

    'Compact' means: children of a null are NOT listed. [1,null,2,3] is a root
    with a right child 2, whose LEFT child is 3.
    """
    if not vals or vals[0] is None:
        return None
    root = TreeNode(vals[0])
    q = deque([root])
    i = 1
    while q and i < len(vals):
        node = q.popleft()
        if i < len(vals):
            v = vals[i]; i += 1
            if v is not None:
                node.left = TreeNode(v); q.append(node.left)
        if i < len(vals):
            v = vals[i]; i += 1
            if v is not None:
                node.right = TreeNode(v); q.append(node.right)
    return root


def dump(root):
    """Tree -> LeetCode compact level-order list. Inverse of build()."""
    if not root:
        return []
    out, q = [], deque([root])
    while q:
        node = q.popleft()
        if node is None:
            out.append(None); continue
        out.append(node.val)
        q.append(node.left); q.append(node.right)
    while out and out[-1] is None:
        out.pop()
    return out


def from_edges(edges, root_val, n=None):
    """Undirected edge list + a chosen root -> rooted binary tree.

    Children are attached in the order they are discovered. Raises if any node
    would need more than two children.
    """
    adj = {}
    for a, b in edges:
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    if root_val not in adj:
        adj[root_val] = []
    nodes = {v: TreeNode(v) for v in adj}
    seen = {root_val}
    q = deque([root_val])
    while q:
        v = q.popleft()
        kids = [w for w in adj[v] if w not in seen]
        if len(kids) > 2:
            raise ValueError(f"node {v} has {len(kids)} children — not a binary tree")
        for slot, w in zip(("left", "right"), kids):
            seen.add(w)
            setattr(nodes[v], slot, nodes[w])
            q.append(w)
    return nodes[root_val]


def bst_insert(root, val):
    """Standard BST insert. Returns the (possibly new) root. Ignores duplicates."""
    if not root:
        return TreeNode(val)
    if val < root.val:
        root.left = bst_insert(root.left, val)
    elif val > root.val:
        root.right = bst_insert(root.right, val)
    return root


def bst_from(vals):
    """Insert in the given order. Order determines shape — sorted input degenerates."""
    root = None
    for v in vals:
        root = bst_insert(root, v)
    return root


def perfect(h):
    """Perfect tree of height h (edges), i.e. 2**(h+1) - 1 nodes, values 0..n-1 in BFS order."""
    if h < 0:
        return None
    n = 2 ** (h + 1) - 1
    return build(list(range(n)))


def chain(n, left=True):
    """Degenerate tree: n nodes, all on one side."""
    if n <= 0:
        return None
    root = TreeNode(0)
    cur = root
    for i in range(1, n):
        nxt = TreeNode(i)
        setattr(cur, "left" if left else "right", nxt)
        cur = nxt
    return root


# ---------------------------------------------------------------- inspect

def show(root):
    """Print the tree sideways. Tilt your head left: the top line is the
    RIGHT-most node, the bottom line is the LEFT-most."""
    if not root:
        print("<empty>"); return

    def go(node, prefix, connector):
        if not node:
            return
        go(node.right, prefix + ("|   " if connector == "\\-- " else "    "), "/-- ")
        print(prefix + connector + str(node.val))
        go(node.left,  prefix + ("|   " if connector == "/-- " else "    "), "\\-- ")

    go(root, "", "")


def stats(root):
    """Everything you'd want to know about a tree's shape, in one call."""
    if not root:
        return {"n": 0, "height_edges": -1, "height_nodes": 0, "leaves": 0,
                "max_width": 0, "nulls": 1, "min_possible_height_edges": -1}
    n = leaves = 0
    stack = [root]
    while stack:
        node = stack.pop()
        n += 1
        if not node.left and not node.right:
            leaves += 1
        if node.left:  stack.append(node.left)
        if node.right: stack.append(node.right)
    h, width, q = -1, 0, deque([root])
    while q:
        width = max(width, len(q))
        h += 1
        for _ in range(len(q)):
            node = q.popleft()
            if node.left:  q.append(node.left)
            if node.right: q.append(node.right)
    lo = 0
    while (2 ** (lo + 1) - 1) < n:
        lo += 1
    return {"n": n, "height_edges": h, "height_nodes": h + 1, "leaves": leaves,
            "max_width": width, "nulls": n + 1, "min_possible_height_edges": lo}


def same(a, b):
    """Structural equality — LC 100."""
    if not a and not b: return True
    if not a or not b:  return False
    return a.val == b.val and same(a.left, b.left) and same(a.right, b.right)
