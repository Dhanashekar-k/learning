# Trees — Foundations

**Stage 1 of 3.** Stage 2 is `05-trees.md` (every algorithm, the invariants, the counterexamples).
Stage 3 is the tricky problems. This file is the ground floor: what a tree *is*, how to make one in
Python, how to look at it, and the vocabulary traps that cause off-by-one errors in the room.

Every code block and every number below was executed before it was written down.

**Budget check.** This is ~45 minutes of material, not a day. Your syllabus puts trees *and* graphs
on Sunday and calls grid BFS "the single highest-value skill in the plan." Finish this, do Stage 2,
then get to graphs.

---

# 0. Python 2 or 3

**Python 3.** This has not been a question since **1 January 2020**, when Python 2 reached
end-of-life. LeetCode dropped Python 2. Amazon's LiveCode gives you Python 3. Writing `print x` or
`xrange` in the room is a signal all by itself.

The Python 3 features you will actually lean on today, all of which are absent or different in 2:

| Feature | Why it matters here |
|---|---|
| `nonlocal` | the accumulator shape (LC 543, 124) — Python 2 has no such keyword |
| true division `/` | `(lo + hi) / 2` is a **float** in 3; use `//` for indices |
| `int` is unbounded | no overflow in the LC 662 index trick — see Stage 3 |
| f-strings | `print(f"{node.val}")` while debugging |
| `math.inf` / `float('inf')` | the LC 98 bounds sentinels |
| `functools.lru_cache` | memoized tree DP |

**The version detail that actually bites you.** CPython **3.11** changed how recursion uses the C
stack, and it changes what `sys.setrecursionlimit` is safe to do. Measured on both:

| Python | `setrecursionlimit(30000)`, 30k-deep pure-Python recursion |
|---|---|
| 3.10.12 | **SIGSEGV** — process killed, no traceback, no exception to catch |
| 3.11.15 | survives; still fine at **2,000,000** frames on an 8 MB stack |

Since 3.11, a Python-to-Python call no longer consumes a C stack frame, so the limit is a real limit
rather than a guess about stack space. **Do not assume the judge is on 3.11.** LC 124 allows 30,000
nodes; a degenerate tree at that size segfaults on 3.10 even with the limit raised. Section 9 of
`05-trees.md` has the full treatment and the `threading.stack_size` workaround.

---

# 1. What a tree actually is

## The definition

A **tree** is a connected, acyclic, undirected graph. Two consequences fall straight out and you
should be able to state both:

- **n nodes ⇒ exactly n − 1 edges.** Fewer and it's disconnected; more and it has a cycle.
- **Between any two nodes there is exactly one path.** Not "at least one" (that's connected) and not
  "at most one" (that's acyclic) — exactly one, because it's both.

A **rooted** tree is a tree plus a choice of root. That choice is what creates the words *parent*
and *child*: orient every edge away from the root, and now every node except the root has exactly
one parent. Nothing about the underlying graph changed — **rooting is a decision, not a property.**
The same six nodes rooted at 1 versus rooted at 4:

```
rooted at 1                    rooted at 4
    /-- 3                      4
    |   \-- 6                      |   /-- 5
1                                  \-- 2
    |   /-- 5                          \-- 1
    \-- 2                                  \-- 3
        \-- 4                                  \-- 6
```

A **binary tree** additionally caps children at two **and distinguishes them**: `left` and `right`
are different slots. That distinction is load-bearing — `[1,2]` and `[1,null,2]` are different trees
even though they are the same *graph*. It is why serialize needs null sentinels and why LC 101
(symmetric) is a real question.

## The one property that makes trees easier than graphs

> **From the root, every node is reachable by exactly one downward path.
> Therefore a tree DFS needs no `visited` set.**

This is the entire reason tree recursion is three lines and graph traversal is not. Measured, on the
same six nodes in both representations:

```python
def dfs_tree(node):                       # no visited set anywhere
    if not node: return []
    return [node.val] + dfs_tree(node.left) + dfs_tree(node.right)
```

| representation | no `visited` set | with `visited` set |
|---|---|---|
| rooted tree, `.left` / `.right` | `[1,2,4,5,3,6]` | (unnecessary) |
| **undirected adjacency list, same shape** | **`RecursionError`** — bounces 1→2→1→2… | `[1,2,4,5,3,6]` |

Child pointers only go *down*; there is no edge back to a parent, so you cannot revisit. An
adjacency list stores edges undirected, so `adj[2]` contains 1 and you walk straight back up.

**The practical rule:** the moment a "tree" problem hands you an **edge list**, a **parent array**, or
`n` and a list of pairs, it is a graph problem — build the adjacency, pick a root, carry a `parent`
or a `visited` set. That's topic 11, and the visited discipline your syllabus already flags as the
#1 graph bug.

---

# 2. The node object

This is what LeetCode puts above every binary-tree problem. **It is given to you — do not retype it,
and do not "improve" it.** Read it and use it.

```python
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right
```

Three things worth noticing:

- **`None` is the empty tree.** There is no separate sentinel, no `NIL` object. `if not node:` is
  the base case for everything, and it works because `None` is falsy.
- **The defaults let you build inline.** `TreeNode(1, TreeNode(2), TreeNode(3))` is a legal
  three-node tree in one expression.
- **`left=None, right=None` is safe as a default; a list would not be.** For the N-ary version:

```python
class Node:                                     # LC 429, 589, 590
    def __init__(self, val=None, children=None):
        self.val = val
        self.children = children if children is not None else []   # NOT children=[]
```

Measured, with the wrong version (`children=[]`):

```
a, b = BadNode(1), BadNode(2)
a.children.append(BadNode(3))
a.children -> [<BadNode>]      b.children -> [<BadNode>]      same object: True
```

The default list is evaluated **once**, at function-definition time, and shared by every instance
ever created. `01-python.md` has this under mutable defaults; this is the tree-shaped instance of it,
and it is the one place you *will* be writing the class yourself.

## Node identity — `is` versus `==`

`TreeNode` defines no `__eq__`, so `==` falls back to identity. Measured:

```
x, y = TreeNode(5), TreeNode(5)
x == y   -> False          x is y   -> False          x.val == y.val -> True
```

**Why it matters:** LC 236 (LCA) returns a **node**, and the judge compares by identity. Returning
`TreeNode(p.val)` instead of `p` fails even though it prints the same. Write `is` when you mean
identity — `if node is p` — because it says what you mean and it keeps working if someone later
defines `__eq__`.

**Add a `__repr__` in your local file only.** It makes every debug print readable and costs nothing:

```python
def __repr__(self):
    return f"TreeNode({self.val})"
```

---

# 3. Building a tree — four ways

You cannot practice for a day without being able to make trees quickly. All four of these are in the
harness in section 11.

## (a) By hand — for a 3-to-5-node counterexample on a whiteboard

```python
root = TreeNode(3)
root.right = TreeNode(4)
root.right.left = TreeNode(2)          # the minimal LC 98 killer
```

Or inline: `TreeNode(3, None, TreeNode(4, TreeNode(2)))`. Use this when the tree *is* the point —
when you're building the counterexample that kills someone's approach.

## (b) From LeetCode's level-order array — the one you'll use constantly

```python
from collections import deque

def build(vals):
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
```

**The subtlety that trips everyone: the format is *compact*.** Children of a `null` are **not**
listed. The array is not a heap-style dense array where index `i`'s children live at `2i+1`, `2i+2` —
that would need `2^h` slots for a chain. Only *real* nodes get their two slots. Compare:

| array | what it means |
|---|---|
| `[1,null,2,3]` | root 1, **no left child**, right child 2; and **3 is 2's left child** |
| `[1,2,null,3]` | root 1, left child 2, **no right child**; and 3 is 2's left child |

```
[1,null,2,3]              [1,2,null,3]
    /-- 2                 1
    |   \-- 3                 \-- 2
1                                 \-- 3
```

If you read `[1,null,2,3]` as "3 hangs off the null" you will build the wrong tree and then debug a
correct algorithm for twenty minutes.

The inverse, `dump()`, gives you back the array so you can compare against LeetCode's expected
output. Round-trip verified on `[1,2,3,4,5,null,6]`, `[1,null,2,3]`, `[]`, `[1]`,
`[5,4,6,null,null,3,7]`, `[3,9,20,null,null,15,7]`, `[1,2,3,null,null,4,5]`.

## (c) From an edge list — because that's how graph-shaped tree problems arrive

```python
def from_edges(edges, root_val):
    adj = {}
    for a, b in edges:
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    nodes = {v: TreeNode(v) for v in adj}
    seen, q = {root_val}, deque([root_val])
    while q:
        v = q.popleft()
        kids = [w for w in adj[v] if w not in seen]
        if len(kids) > 2:
            raise ValueError(f"node {v} has {len(kids)} children — not a binary tree")
        for slot, w in zip(("left", "right"), kids):
            seen.add(w); setattr(nodes[v], slot, nodes[w]); q.append(w)
    return nodes[root_val]
```

The `seen` set is doing the parent-exclusion job described in section 1 — this function is a graph
BFS, because its input is a graph. Note it *rejects* a node with three children rather than silently
dropping one.

## (d) By BST insertion — and the demo that motivates everything about balance

```python
def bst_insert(root, val):
    if not root:
        return TreeNode(val)
    if val < root.val:
        root.left = bst_insert(root.left, val)
    elif val > root.val:
        root.right = bst_insert(root.right, val)
    return root                                  # duplicates ignored
```

**The reassignment pattern `root.left = bst_insert(root.left, val)` is the whole trick.** The
recursive call returns the new subtree root, and the parent re-attaches it. That's how a function
that "returns a tree" mutates a tree without special-casing the empty case. Same pattern in LC 450
(delete) and LC 669 (trim).

Measured — **the same seven keys, four insertion orders:**

| insertion order | height (edges) | minimum possible |
|---|---|---|
| `[1,2,3,4,5,6,7]` sorted | **6** | 2 |
| `[7,6,5,4,3,2,1]` reverse | **6** | 2 |
| `[4,2,6,1,3,5,7]` | 2 | 2 |
| `[5,3,8,1,4,7,9]` | 2 | 2 |

```
sorted input builds a linked list:      searching for 7:
1                                         balanced   -> 3 comparisons
    \-- 2                                 degenerate -> 7 comparisons
        \-- 3
            \-- 4                        both have the same in-order: [1..7]
                \-- 5
```

**Shape is not in the data. It is in the insertion order.** This is why "BST search is O(log n)" is
an overclaim, why a plain BST is not a balanced BST, and why every degenerate-tree hidden test on
LeetCode exists. Say **O(h)** and then say what h is.

---

# 4. Seeing the tree

You will debug faster with a printer than without one. Sideways is the only layout that's easy to
write correctly:

```python
def show(root):
    if not root:
        print("<empty>"); return
    def go(node, prefix, connector):
        if not node: return
        go(node.right, prefix + ("|   " if connector == "\\-- " else "    "), "/-- ")
        print(prefix + connector + str(node.val))
        go(node.left,  prefix + ("|   " if connector == "/-- " else "    "), "\\-- ")
    go(root, "", "")
```

**Tilt your head left.** Top of the output = rightmost node; bottom = leftmost. The function is
itself an in-order traversal with the children swapped — right, node, left — which is the same
reverse-in-order you'll use for LC 1038 in Stage 3.

```
show(build([5,3,8,1,4,7,9]))          show(build([1,2,3,null,null,4,5]))

        /-- 9                                 /-- 5
    /-- 8                                 /-- 3
    |   \-- 7                             |   \-- 4
5                                     1
    |   /-- 4                             \-- 2
    \-- 3
        \-- 1
```

Pair it with `dump()` (tree → LeetCode array) so you can paste your tree straight into a LeetCode
test box, and `stats()` for the shape numbers.

---

# 5. Vocabulary, and the depth/height trap

## The words

| Term | Meaning |
|---|---|
| **root** | the node with no parent; there is exactly one |
| **leaf** | a node with **no children** — both `left` and `right` are `None` |
| **internal** | a node with at least one child |
| **parent / child** | adjacent nodes, oriented by the root choice |
| **sibling** | two nodes with the same parent |
| **ancestor / descendant** | on the path to the root / in the subtree below |
| **subtree of x** | x together with *all* its descendants — this is what "every key in the left subtree" quantifies over |
| **degree** | number of children (0, 1, or 2 for binary) |
| **level** | all nodes at the same distance from the root |
| **depth of x** | distance from the **root** down to x |
| **height of x** | distance from x down to its **deepest leaf** |
| **height of the tree** | height of the root |

**Depth counts down from the root, height counts up from the leaves.** The root's depth is minimal;
a leaf's height is minimal. They are equal only for the root of a tree measured the same way — which
brings us to the trap.

## The trap: nodes or edges?

There is no universal convention, and **LeetCode uses different ones in different problems.**
Measured, all three on the same trees:

| tree | LC 104 "depth" (nodes) | textbook height (edges) | LC 543 diameter (edges) |
|---|---|---|---|
| `[]` | 0 | −1 | 0 |
| `[1]` | **1** | **0** | **0** |
| `[1,2]` | 2 | 1 | 1 |
| `[1,2,3]` | 2 | 1 | **2** |
| `[1,2,3,4,5]` | 3 | 2 | 3 |

A single node has **depth 1, height 0, and diameter 0**. Three different correct answers for the
same tree, and if you mix conventions inside one function you get an off-by-one that passes small
tests.

**The base case *is* the convention.** That's the whole rule:

```python
def depth_nodes(n):                      # LC 104: 0 for empty, 1 for a leaf
    return 0 if not n else 1 + max(depth_nodes(n.left), depth_nodes(n.right))

def height_edges(n):                     # textbook: -1 for empty, 0 for a leaf
    return -1 if not n else 1 + max(height_edges(n.left), height_edges(n.right))
```

Identical bodies. Only the base case differs, and it decides everything.

**The one that confuses people most — LC 543.** The helper returns a **node count**, but the value
you accumulate is an **edge count**:

```python
l, r = height(node.left), height(node.right)   # node counts
best = max(best, l + r)                        # EDGE count of the bent path
return 1 + max(l, r)                           # node count, back to the parent
```

That is correct, and it is worth being able to say why: a subtree of node-depth `l` hangs off `node`
by `l` edges. So `l + r` edges is exactly the path down-left, through `node`, and down-right. Two
units in one function, deliberately.

**In the room:** say out loud *"I'm counting nodes"* or *"I'm counting edges"* before you write the
base case, and check it against the problem's own example. LC 104's example says depth 3 for a
5-node tree; LC 543's says diameter 3 for a 5-node tree. Same tree, and the numbers agreeing there
is a coincidence — `[1,2,3]` separates them (depth 2, diameter 2... and `[1,2]` gives depth 2,
diameter 1).

---

# 6. Shapes, and why shape is the whole complexity story

Five words, commonly confused, all precise. Verified by executable predicates:

| Shape | Definition |
|---|---|
| **full** (strict/proper) | every node has **0 or 2** children — never exactly one |
| **complete** | every level filled except possibly the last, which fills **left to right** |
| **perfect** | full **and** all leaves at the same depth ⇒ n = 2^(h+1) − 1 |
| **balanced** (AVL sense) | for **every** node, \|height(left) − height(right)\| ≤ 1 ⇒ h = O(log n) |
| **degenerate** | every node has ≤ 1 child — a linked list wearing a tree costume |

Measured, and note that full and complete are **independent**:

| tree | perfect | full | complete | balanced | note |
|---|---|---|---|---|---|
| `[1,2,3,4,5,6,7]` | ✓ | ✓ | ✓ | ✓ | perfect |
| `[1,2,3,4,5]` | ✗ | ✓ | ✓ | ✓ | full **and** complete, not perfect |
| `[1,2,3,4]` | ✗ | **✗** | ✓ | ✓ | **complete, not full** (node 2 has one child) |
| `[1,2,3,null,null,4,5]` | ✗ | ✓ | **✗** | ✓ | **full, not complete** (gap before 3's children) |
| `[1,2]` | ✗ | ✗ | ✓ | ✓ | degenerate *and* complete — 2 nodes is a small world |
| `[]` | ✓ | ✓ | ✓ | ✓ | vacuously everything |

**Why you care, in one line each:**

- **Complete** ⇒ the array-index trick works (`i` → `2i+1`, `2i+2`), which is how heaps are stored
  (topic 12) and the reason LC 662 encodes positions as indices.
- **Perfect** ⇒ the arithmetic is exact: n = 2^(h+1) − 1, leaves = 2^h, bottom level = (n+1)/2 nodes.
  Verified for h = 0..4.
- **Balanced** ⇒ h = Θ(log n), so DFS space is O(log n) and BST search is O(log n). **Nobody
  guarantees this unless the problem says so.**
- **Degenerate** ⇒ h = n. This is the case that turns every "O(log n)" claim into O(n), blows the
  recursion limit, and lives in the hidden tests. It is also just *sorted input* — the most natural
  data in the world.

**The whole complexity story is h.** Time is O(n) for any full traversal, always. Space is O(h) for
DFS. And h ranges from ⌊log₂ n⌋ to n − 1 depending on a shape you usually do not control.

---

# 7. Counting facts — derive them, don't memorize

All verified by brute force on six different trees:

| Fact | Why |
|---|---|
| **edges = n − 1** | every node except the root is the target of exactly one edge |
| **null links = n + 1** | there are `2n` child slots; `n − 1` are occupied by real edges; `2n − (n−1) = n+1` are empty |
| perfect, height h (edges): **n = 2^(h+1) − 1** | geometric sum 1 + 2 + 4 + … + 2^h |
| perfect: **leaves = 2^h = (n+1)/2** | half the tree, plus one, is the bottom level |
| **min height for n nodes = ⌊log₂ n⌋** (edges) | you cannot fit n nodes in fewer levels |
| **full tree: leaves = internal + 1** | verified: `[1,2,3,4,5]` → 3 leaves, 2 internal; `[1,2,3,4]` (not full) → 2 and 2 |

**The `n + 1` one is not trivia.** It is exactly why the null-sentinel serialization in
`05-trees.md` emits `n + 1` `#` tokens, and why the encoded string length is `2n + 1` tokens. If an
interviewer asks "how big is your serialization", that's the answer, derived.

---

# 8. Recursion on a tree, traced

You know recursion mechanics. What's worth seeing once is that **preorder, inorder and postorder are
the same traversal read at three different moments** — not three traversals.

Instrumented `maxDepth` on `[1,2,3,4,5]`:

```
  |- enter 1                        <-- PREORDER position
    |- enter 2                      <-- PREORDER
      |- enter 4                    <-- PREORDER
        |- None -> 0
      |  4: left done (0)           <-- INORDER position
        |- None -> 0
      '- exit  4 -> 1               <-- POSTORDER position
    |  2: left done (1)             <-- INORDER
      |- enter 5                    <-- PREORDER
        |- None -> 0
      |  5: left done (0)           <-- INORDER
        |- None -> 0
      '- exit  5 -> 1               <-- POSTORDER
    '- exit  2 -> 2                 <-- POSTORDER
  |  1: left done (2)               <-- INORDER
    |- enter 3                      <-- PREORDER
      |- None -> 0
    |  3: left done (0)             <-- INORDER
      |- None -> 0
    '- exit  3 -> 1                 <-- POSTORDER
  '- exit  1 -> 3                   <-- POSTORDER
```

Read only one kind of line and you get one order — measured:

| read only… | sequence |
|---|---|
| `enter` lines | `1 2 4 5 3` — **preorder** |
| `left done` lines | `4 2 5 1 3` — **inorder** |
| `exit` lines | `4 5 2 3 1` — **postorder** |

**What each position knows** — this is the mapping to reason from, and Stage 2 builds everything on it:

- At **enter**, you know everything on the path from the root and **nothing** about your subtree.
  ⇒ information flows **down**. Top-down problems.
- At **exit**, you know both children's complete answers and **nothing** about what's above you.
  ⇒ information flows **up**. Bottom-up problems.
- At **left done** on a BST, every smaller key has already been emitted. ⇒ sorted order.

Peak stack depth in that trace: **4**, equal to the tree's node-depth. That's the O(h) space claim,
observed rather than asserted. Every `None` return is a real call — the two per leaf are why the
node count in the trace is larger than the tree.

---

# 9. The warm-up set

Every one of these is the same three-line frame from Stage 2: base case, recurse both sides, combine.
Write all six from a blank editor before moving on; they should take under a minute each.

```python
def count(n):   return 0 if not n else 1 + count(n.left) + count(n.right)
def total(n):   return 0 if not n else n.val + total(n.left) + total(n.right)
def biggest(n): return float('-inf') if not n else max(n.val, biggest(n.left), biggest(n.right))
def depth(n):   return 0 if not n else 1 + max(depth(n.left), depth(n.right))

def leaves(n):
    if not n: return 0
    if not n.left and not n.right: return 1
    return leaves(n.left) + leaves(n.right)

def mirror(a, b):                                   # LC 101, called as mirror(root.left, root.right)
    if not a and not b: return True
    if not a or not b:  return False
    return a.val == b.val and mirror(a.left, b.right) and mirror(a.right, b.left)
```

Measured:

| tree | count | leaves | sum | max | depth | symmetric |
|---|---|---|---|---|---|---|
| `[1,2,3,4,5]` | 5 | 3 | 15 | 5 | 3 | False |
| `[1,2,2,3,4,4,3]` | 7 | 4 | 19 | 4 | 3 | **True** |
| `[1,2,2,null,3,null,3]` | 5 | 2 | 11 | 3 | 3 | **False** |
| `[]` | 0 | 0 | 0 | `-inf` | 0 | True |
| `[-5,-3,-8]` | 3 | 2 | −16 | −3 | 2 | False |

**Three things in that table are the actual lesson:**

1. **`leaves` cannot use the same shape as the others.** "Leaf" is a property of a node's *children*,
   so it needs its own base case *above* the `None` case. Writing
   `return 1 if not n else ...` counts null links (n + 1 of them), not leaves.
2. **`biggest([])` returns `-inf` and that is correct.** It is the identity for `max` — the value
   that makes the combine step a no-op. If you can't name the identity you haven't decided what
   combine is. (Returning `0` there is wrong on `[-5,-3,-8]`: it gives 0, not −3.)
3. **`mirror` takes two nodes, not one.** Symmetry is a property of a *pair*, so the contract is over
   a pair and the base case has three branches. `[1,2,2,null,3,null,3]` is the tree that separates
   "same values" from "mirrored structure" — both children have one child, but on the same side.

---

# 10. BST basics

A **BST** adds one rule to a binary tree: for every node, **every** key in the left subtree is
smaller and **every** key in the right subtree is larger. The quantifier is over the whole subtree,
not the children — that single word is what Stage 2's naive-check counterexample is about.

```python
def search(root, x):                    # iterative; O(h), no stack needed
    while root:
        if x == root.val: return root
        root = root.left if x < root.val else root.right
    return None

def bst_min(root):                      # leftmost node
    while root and root.left: root = root.left
    return root

def bst_max(root):                      # rightmost node
    while root and root.right: root = root.right
    return root
```

**The three facts, in order of how often they pay:**

1. **In-order traversal of a BST is sorted.** Verified: `bst_from([4,2,6,1,3,5,7])` and
   `bst_from([1,2,3,4,5,6,7])` both give in-order `[1,2,3,4,5,6,7]` despite completely different
   shapes. This one fact solves LC 98, 230, 501, 530, 538, 1038.
2. **Search is O(h)** — each comparison discards a whole subtree. Measured on the same 7 keys:
   3 comparisons balanced, **7** degenerate.
3. **Reverse in-order (right, node, left) is descending.** That's LC 1038 and LC 538, and it's the
   same code as `show()` above.

Insert and search are `bst_insert` and `search`. **Delete is the one you can skip** — it's LC 450,
it's rarely asked at L4, and the three-case surgery (leaf / one child / two children, replace with
in-order successor) is not worth the time today. Know that the successor case exists and move on.

---

# 11. Your harness

`tree.py` is on your Mac at **`~/Desktop/leetcode/tree.py`**. Put your practice files next to it and:

```python
from tree import *

t = build([3,9,20,None,None,15,7])
show(t)
print(stats(t))
print(dump(t))                    # -> [3, 9, 20, None, None, 15, 7]
```

| function | does |
|---|---|
| `build(vals)` | LeetCode compact array → tree |
| `dump(root)` | tree → LeetCode compact array (paste back into LeetCode) |
| `show(root)` | sideways ASCII print |
| `stats(root)` | `n`, `height_edges`, `height_nodes`, `leaves`, `max_width`, `nulls`, `min_possible_height_edges` |
| `from_edges(edges, root)` | edge list → rooted binary tree |
| `bst_insert` / `bst_from(vals)` | build a BST by insertion order |
| `perfect(h)` / `chain(n)` | the two extreme shapes, for stress tests |
| `same(a, b)` | structural equality (LC 100) |

**How to use it while practising:** write your solution against `TreeNode`, then

```python
for arr in ([1,2,3,4,5], [], [1], [1,None,2,None,3], [5,4,6,None,None,3,7]):
    t = build(arr)
    print(arr, "->", yourSolution(t))
```

The five arrays above are a decent default battery: normal, empty, single, right-degenerate, and the
BST trap. Add `chain(2000)` when you want to see the recursion limit fire.

---

# Self-check before Stage 2

Answer these without scrolling up. If you miss more than one, reread that section rather than moving on.

1. A tree has 12 nodes. How many edges? How many `None` pointers?
2. What does `[1,null,2,3]` look like? Draw it.
3. A single-node tree: what is its depth, its height, and its diameter? Why are they different?
4. Give a tree that is **complete but not full**, and one that is **full but not complete**.
5. Why does a tree DFS not need a `visited` set, and what changes the instant the input is an edge list?
6. You insert `[1,2,3,4,5,6,7]` into an empty BST in that order. What is the height? What is the
   in-order traversal?
7. In `def biggest(n): return ??? if not n else max(...)` — what goes in `???` and why not `0`?
8. `sys.setrecursionlimit(50000)` then recurse 40,000 deep. What happens on Python 3.10? On 3.11?
9. Which of preorder / inorder / postorder tells you about the **path from the root**, and which
   tells you about your **subtree**?
10. Why does LC 236 fail if you return `TreeNode(p.val)` instead of `p`?

---

**Next:** Stage 2 is `05-trees.md` — the frame, the three recursion shapes, all the traversals
(recursive and iterative), BFS levels, BST validation, construction, serialization, recursion depth,
and the complexity answers to give in the room. Then Stage 3, the tricky problems.
