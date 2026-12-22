# Trees — Part 2: the complete problem map

**What to pay attention to, and what to skip.** Every solution below was executed before it was
written down.

---

## First: Part 2 as originally scoped is already delivered

The Tier A / Tier B split from your first message got distributed across the blocks rather than
landing in one file. Nothing was dropped:

| original Tier A | where it landed |
|---|---|
| 104 Max Depth · 226 Invert | Block 1 |
| 102 Level Order · 199 Right Side View (both ways) | Block 3 |
| 110 Balanced (incl. the measured complexity) | Block 1 |
| 98 Validate BST · 230 Kth Smallest | Block 4 |
| 105 Build from Preorder+Inorder | Block 5 |

| original Tier B | where it landed |
|---|---|
| 543 → 124 as one diff · 236 · 662 · 1038 | Block 7 |
| **plus** 437 and 337 (two more notes you had) | Block 7 |
| note audit — 25 code blocks executed, 1,500 random trees each | Block 7, Part 0 |

**What you don't have is this file**: the full map, plus the problems no block covered.

---

# The map

**A caveat on "frequency".** I don't have a live source for Amazon's current question mix, so the
tiering below is by *structural importance* — how many other problems each one unlocks — plus general
reputation. Treat the tiers as "what to make automatic first", not as a leaked question list.

## Tier 1 — must be automatic, no thinking

These eleven carry the shapes. If you can write all of them cold you can derive most of the rest.

| LC | Problem | Shape / idiom | Block |
|---|---|---|---|
| 104 | Maximum Depth | bottom-up, the frame | 1 |
| 226 | Invert Tree | bottom-up, combine = swap | 1 |
| 102 | Level Order | BFS + `range(len(q))` | 3 |
| 199 | Right Side View | BFS **and** DFS, O(w) vs O(h) | 3 |
| 98 | Validate BST | top-down bounds + in-order | 4 |
| 230 | Kth Smallest | in-order + early exit | 4 |
| 105 | Build from Pre+In | shared cursor, left first | 5 |
| **543** | Diameter | **the accumulator** | 1, 7 |
| **124** | Max Path Sum | 543 + clamp + values | 7 |
| **236** | LCA | return the node | 6, 7 |
| **437** | Path Sum III | prefix sums on a path | 6, 7 |

## Tier 2 — derive in the room, comfortably

| LC | Problem | Shape / idiom | Block |
|---|---|---|---|
| 110 | Balanced | poison return; **O(n log n) naive, not O(n²)** | 1 |
| 111 | Minimum Depth | leaf base case; `min` picks the phantom 0 | 1 |
| 112 / 113 | Path Sum I / II | top-down; backtracking + copy at the leaf | 1, 6 |
| 235 | LCA of a BST | use the ordering — 9 nodes vs 2,041 | 4 |
| 297 / 449 | Serialize / Deserialize | null sentinels; drop them for a BST | 5 |
| 337 | House Robber III | tuple contract | 6, 7 |
| 662 | Maximum Width | index encoding | 6, 7 |
| 863 | All Nodes Distance K | parent map → graph BFS | 6 |
| 1038 / 538 | Greater Sum Tree | reverse in-order | 4, 7 |
| 1448 | Count Good Nodes | top-down running max | 8 drill |
| **114** | Flatten to Linked List | **not covered — below** | — |
| **116 / 117** | Populating Next Right Pointers | **not covered — below** | — |

## Tier 3 — recognise, then derive

| LC | Problem | Shape / idiom | Block |
|---|---|---|---|
| 100 / 101 | Same Tree / Symmetric | pair contract | 1 |
| 103 / 107 / 515 / 637 | Zigzag / Bottom-up / Max / Avg per level | one BFS template | 3 |
| 94 / 144 / 145 | Iterative traversals | explicit stack | 2 |
| 173 | BST Iterator | amortised O(1) | 2 |
| 106 / 108 | Build from In+Post / Sorted array | mirror; middle = root | 5 |
| 530 / 501 | Min Abs Diff / Mode | in-order adjacency; run counting | 4 |
| 700 / 701 | Search / Insert into BST | O(h) descent; reassignment | 4 |
| 257 | Binary Tree Paths | backtracking | 6 |
| 572 / 652 | Subtree of Another / Duplicate Subtrees | serialize as key | 6 |
| 687 | Longest Univalue Path | 543's third sibling | 7 |
| 1026 / 1372 / 2265 | Anc Diff / ZigZag / Subtree Avg | drill set | 8 |
| **366 · 222 · 1123 · 958 · 545 · 617** | | **not covered — below** | — |
| **938 · 669 · 285 · 653** | BST utilities | **not covered — below** | — |

## Cut — do not spend time here

**95 / 96** (Unique BSTs — Catalan DP) · **968** (Binary Tree Cameras — greedy tree DP, hard) ·
**Morris traversal** beyond knowing it exists · **binary lifting / Euler tour** beyond naming them as
the many-queries answer · **AVL / red-black rotations** · **segment trees**.

---

# The gaps — nine problems no block covered

## LC 114 — Flatten Binary Tree to Linked List

Rewire the tree into a right-only chain in **preorder**. The O(1)-space version is a Morris-flavoured
threading and is short enough to prefer:

```python
def flatten(root):
    cur = root
    while cur:
        if cur.left:
            pred = cur.left
            while pred.right:            # rightmost node of the left subtree
                pred = pred.right
            pred.right = cur.right       # graft the old right subtree onto it
            cur.right = cur.left         # left subtree becomes the new right
            cur.left = None
        cur = cur.right
    return root
```

**Why it's preorder:** `cur`, then everything in the left subtree, then the old right subtree — which
is exactly `node, left, right`. **O(n) time** (each edge is walked O(1) times amortised),
**O(1) space**. Verified on `[1,2,5,3,4,null,6]` → `[1,null,2,null,3,null,4,null,5,null,6]`.

The recursive version is easier to write but O(h) space; give the O(1) one if you have it.

## LC 116 / 117 — Populating Next Right Pointers

**One solution covers both.** 116 promises a perfect tree; 117 doesn't — and the code below never
assumes perfection, so write it once.

```python
def connect(root):
    cur = root                                  # head of the level being READ
    while cur:
        dummy = Node(0); tail = dummy           # builds the NEXT level's chain
        while cur:
            if cur.left:  tail.next = cur.left;  tail = tail.next
            if cur.right: tail.next = cur.right; tail = tail.next
            cur = cur.next                      # walk this level via the pointers we already built
        cur = dummy.next                        # drop to the level we just linked
    return root
```

**The trick: the `next` pointers you built on level *d* are how you traverse level *d* to build level
*d+1*.** No queue, so **O(1) space** — which is the entire point and the stated follow-up. The dummy
head removes every "is this the first node on the level" branch, exactly as in linked lists (topic
13). Verified on both a perfect tree and `[1,2,3,4,5,null,7]`.

## LC 366 — Find Leaves of Binary Tree

Repeatedly strip the leaves. The insight kills the whole problem:

> **A node's output index is exactly its height.** Leaves have height 0, so they come off first.

```python
def findLeaves(root):
    out = []
    def height(node):
        if not node: return -1
        d = 1 + max(height(node.left), height(node.right))
        if d == len(out): out.append([])
        out[d].append(node.val)
        return d
    height(root)
    return out
```

**O(n) time, O(h) space, one pass** — no actual pruning. `[1,2,3,4,5]` → `[[4,5,3],[2],[1]]`. The
naive "loop: collect leaves, delete them, repeat" is O(n·h). Amazon-tagged; the one-pass version is
the answer they're looking for.

## LC 222 — Count Complete Tree Nodes

*"Count the nodes. Do it in less than O(n)."* The constraint is the problem.

```python
def countNodes(root):
    if not root: return 0
    def left_depth(n):
        d = 0
        while n: d += 1; n = n.left
        return d
    def right_depth(n):
        d = 0
        while n: d += 1; n = n.right
        return d
    l, r = left_depth(root), right_depth(root)
    if l == r:                              # perfect subtree — closed form, no recursion
        return (1 << l) - 1
    return 1 + countNodes(root.left) + countNodes(root.right)
```

**Why it's O(log² n):** in a *complete* tree at least one of the two subtrees is always perfect, so
one branch terminates immediately via the closed form. The recursion therefore follows a single root-
to-leaf path — O(log n) deep — and each level does two O(log n) depth probes.

**Measured** (worst shape probed at each size):

| n | log₂n | log²n | node visits | visits / log²n |
|---|---|---|---|---|
| 1,534 | 10.6 | 112 | 228 | **2.03** |
| 6,142 | 12.6 | 158 | 322 | **2.03** |
| 24,574 | 14.6 | 213 | 432 | **2.03** |
| 98,302 | 16.6 | 275 | 558 | **2.03** |
| 393,214 | 18.6 | 345 | 700 | **2.03** |

Flat ratio ⇒ Θ(log² n). At n ≈ 393k it touches **700 nodes — 0.18% of the tree.**

**A note on how I got this wrong first.** My first test shape had both subtrees perfect, so it
terminated after one level and looked O(log n). Picking the *worst* shape, not a convenient one, is
the difference between confirming a bound and fooling yourself.

## LC 1123 — LCA of Deepest Leaves

Tuple contract: return **(the answer for my subtree, my depth)**.

```python
def lcaDeepestLeaves(root):
    def go(node):                         # -> (lca of this subtree's deepest leaves, depth)
        if not node: return (None, 0)
        l, ld = go(node.left)
        r, rd = go(node.right)
        if ld == rd: return (node, ld + 1)          # tie -> I am the LCA
        return (l, ld + 1) if ld > rd else (r, rd + 1)
    return go(root)[0]
```

**The tie is the whole algorithm:** equal depths on both sides means the deepest leaves are split
across them, so this node is their LCA. Unequal means the answer is entirely on the deeper side and
passes straight up. **O(n) time, O(h) space.** (LC 865 is the identical problem.)

## LC 958 — Check Completeness of a Binary Tree

BFS pushing `None` children, with a one-way flag:

```python
def isCompleteTree(root):
    if not root: return True
    q, seen_gap = deque([root]), False
    while q:
        node = q.popleft()
        if node is None:
            seen_gap = True
        else:
            if seen_gap: return False     # a real node AFTER a gap => not complete
            q.append(node.left); q.append(node.right)
    return True
```

The definition is *"every level full except the last, which fills left to right"* — which in level
order means **all the nulls are at the end**. One flag captures it. Note this is the one place you
*do* push `None` into the queue, which is the opposite of the LC 662 rule; the difference is that
here the nulls are the signal.

## LC 545 — Boundary of Binary Tree

Fiddly rather than deep, and Amazon-tagged. Three pieces, in order: **root, left boundary (top-down,
excluding leaves), all leaves (left to right), right boundary (bottom-up, excluding leaves)**.

```python
def boundaryOfBinaryTree(root):
    if not root: return []
    def is_leaf(n): return not n.left and not n.right
    out = [root.val]
    if is_leaf(root): return out
    def left_bound(n):
        while n:
            if not is_leaf(n): out.append(n.val)
            n = n.left if n.left else n.right          # prefer left, fall back to right
    def leaves(n):
        if not n: return
        if is_leaf(n): out.append(n.val); return
        leaves(n.left); leaves(n.right)
    def right_bound(n):
        stack = []
        while n:
            if not is_leaf(n): stack.append(n.val)
            n = n.right if n.right else n.left
        out.extend(reversed(stack))
    left_bound(root.left); leaves(root.left); leaves(root.right); right_bound(root.right)
    return out
```

**Three traps, all of which the `is_leaf` guards handle:** a leaf must appear exactly once (not twice
as boundary *and* leaf); the right boundary is collected top-down and reversed; and a root that is
itself a leaf returns just `[root.val]`. Verified on `[1,null,2,3,4]` → `[1,3,4,2]` and the 10-node
LeetCode example.

## LC 617 — Merge Two Binary Trees

The pair contract at its simplest, and worth 30 seconds because the base case is the whole thing:

```python
def mergeTrees(a, b):
    if not a: return b                     # one missing => the other IS the answer
    if not b: return a
    a.val += b.val
    a.left  = mergeTrees(a.left,  b.left)
    a.right = mergeTrees(a.right, b.right)
    return a
```

## The BST utilities — four one-liners worth having

```python
def rangeSumBST(root, lo, hi):             # LC 938 — PRUNE using the ordering
    if not root: return 0
    if root.val < lo: return rangeSumBST(root.right, lo, hi)   # whole left subtree is too small
    if root.val > hi: return rangeSumBST(root.left,  lo, hi)
    return root.val + rangeSumBST(root.left, lo, hi) + rangeSumBST(root.right, lo, hi)

def trimBST(root, lo, hi):                 # LC 669 — reassignment pattern again
    if not root: return None
    if root.val < lo: return trimBST(root.right, lo, hi)
    if root.val > hi: return trimBST(root.left,  lo, hi)
    root.left  = trimBST(root.left,  lo, hi)
    root.right = trimBST(root.right, lo, hi)
    return root

def inorderSuccessor(root, p_val):         # LC 285 — no parent pointers needed
    succ = None
    while root:
        if p_val < root.val: succ = root; root = root.left    # candidate, then look for closer
        else: root = root.right
    return succ

def findTarget(root, k):                   # LC 653 — Two Sum on the in-order stream
    seen, stack, cur = set(), [], root
    while cur or stack:
        while cur: stack.append(cur); cur = cur.left
        cur = stack.pop()
        if k - cur.val in seen: return True
        seen.add(cur.val); cur = cur.right
    return False
```

**938 and 669 are the same move**: when `root.val < lo`, the entire left subtree is also `< lo`, so
you discard it without looking. That's the ordering doing work — the anti-signal from Block 4 in
reverse. **653 is LC 1 (Two Sum) run on the in-order stream** — the same cross-topic move as 437
being LC 560.

---

# What to actually pay attention to

If you only fix a few things before Wednesday, in this order:

1. **543 → 124 as one conversion.** It's the exit test, and the accumulator shape is what 687, 1372,
   337 and 124 all are.
2. **102 and 98 cold.** Between them they're the BFS template and the top-down bounds argument, and
   they're the two most likely tree questions in an L4 loop.
3. **236's three cases.** They split / both on one side / one is an ancestor of the other.
4. **437's decrement**, because it's the one that shows you understand the difference between an
   array prefix sum and a path prefix sum.
5. **The space answers.** DFS is O(h) — say the worst case is O(n). BFS is O(w) — never say O(h).

And the meta-skill, which transfers to Monday's graphs: **name the shape before you name the code.**
Down, up, base — then the contract test.

---

**Status:** all nine blocks taught, plus this map. `exit_test.py` still reads 0/4, so item 10 stays
at *TAUGHT — EXIT TEST OUTSTANDING*.
