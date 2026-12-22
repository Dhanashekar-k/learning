# Block 4 — Binary Search Trees

**75 min. Half your exit test lives here.** Every code block and every number below was executed
before it was written down.

**File:** `~/Desktop/leetcode/block4.py` (7 stubs).
**Backlog:** block0 (6) · block1 (8) · block2 (4) · block3 (6) · block4 (7) = **31 outstanding.**

---

## The definition, and the one word that generates the whole block

> For every node, **every** key in its left subtree is smaller, and **every** key in its right
> subtree is larger.

Read that quantifier again. It ranges over the **entire subtree**, not over the two children. That
one word is the difference between the right answer and the wrong answer on LC 98, and it is why a
BST gives you a **global** ordering rather than a local one.

Three facts follow. Derive them; don't recall them.

1. **In-order traversal is sorted.**
2. **Search is O(h)** — each comparison discards an entire subtree.
3. **Each node inherits an open interval** of legal values from the path above it.

Fact 1 is a *whole-tree* statement. Fact 3 is what you need when you must **verify** the property
rather than exploit it. Almost every BST problem is one of the two.

---

# Part 1 — Fact 1: in-order is sorted

## Derivation

In-order emits `left, node, right`. By the definition, everything in `left` is smaller than `node`
and everything in `right` is larger. If (inductive hypothesis) each child's in-order output is
sorted, then concatenating `sorted-smaller ++ [node] ++ sorted-larger` is sorted. Base case: the
empty tree emits nothing, trivially sorted. ∎

Verified:

```
[5,3,8,1,4,7,9]           in-order -> [1,3,4,5,7,8,9]     sorted
[5,4,6,null,null,3,7]     in-order -> [4,5,3,6,7]         NOT sorted
[3,null,4,2]              in-order -> [3,2,4]             NOT sorted
```

**The converse also holds**, and that's what makes it a *test*: a binary tree is a BST **iff** its
in-order traversal is strictly increasing. So "check BST" and "check sorted" are the same problem.

## What this one fact unlocks

| LC | Problem | What you do to the in-order stream |
|---|---|---|
| 98 | Validate BST | check it's strictly increasing |
| 230 | Kth Smallest | take the k-th, then **stop** |
| 530 / 783 | Minimum absolute difference | min gap between **adjacent** elements |
| 501 | Mode | count runs of equal values |
| 1038 / 538 | Greater Sum Tree | run it **backwards** and accumulate |
| 897 | Increasing order BST | rebuild as a right chain |

**When a problem says "BST" and any of {k-th, smallest, largest, sorted, gap, median, range}, write
in-order and stop thinking.** You are not looking for a clever tree algorithm; you are looking at a
sorted array that happens to be stored as a tree.

## Two ways to consume the stream, and the space difference

**Materialize it** — simple, and O(n) space:

```python
vals = []
def go(n):
    if not n: return
    go(n.left); vals.append(n.val); go(n.right)
```

**Stream it with a `prev` pointer** — O(h) space, and it's the version that permits early exit:

```python
prev, stack, cur = None, [], root
while cur or stack:
    while cur: stack.append(cur); cur = cur.left
    cur = stack.pop()
    ...                          # compare against prev, then:
    prev = cur.val
    cur = cur.right
```

That loop is Block 2's iterative in-order with two extra lines. **Own it** — it is the body of LC 98,
230, 530 and 501, and the only thing that changes is what happens at the `...`.

## LC 230 — Kth Smallest, and why early exit is real

```python
def kth_smallest(root, k):
    stack, cur = [], root
    while cur or stack:
        while cur:
            stack.append(cur); cur = cur.left
        cur = stack.pop()
        k -= 1
        if k == 0: return cur.val          # STOP — do not finish the traversal
        cur = cur.right
```

**O(h + k) time, O(h) space.** Measured on a balanced 1,023-node BST:

| k | nodes popped | % of tree |
|---|---|---|
| 1 | 1 | 0% |
| 10 | 10 | 1% |
| 100 | 100 | 10% |
| 512 | 512 | 50% |

**The follow-up they will ask:** *"What if the BST is modified often and you need the k-th
frequently?"* Answer: augment each node with `size(subtree)`. Then selecting the k-th is a single
O(h) descent — compare `k` against `size(left)+1` and go left, return, or go right with `k` reduced
— and each insert/delete updates O(h) counts on the way down. Say "order-statistic tree." That's
the answer they want; you don't have to code it.

## LC 530 — the counterexample that separates two wrong ideas

*Minimum absolute difference between any two nodes.*

**The insight:** in a sorted sequence, the closest pair is **adjacent**. Two non-adjacent elements
have something between them, and that something is closer to both. So you only ever compare
consecutive in-order values — n−1 comparisons instead of C(n,2).

```python
def min_diff(root):
    prev, best, stack, cur = None, float('inf'), [], root
    while cur or stack:
        while cur: stack.append(cur); cur = cur.left
        cur = stack.pop()
        if prev is not None:
            best = min(best, cur.val - prev)      # no abs() needed — the stream is sorted
        prev = cur.val
        cur = cur.right
    return best
```

**The bug: comparing only parent-to-child pairs.** It feels like it should work — surely the closest
values are near each other in the tree? No. Measured on `[10,5,15,null,9]`:

```
      10          in-order:  5, 9, 10, 15
     /  \         adjacent gaps: 4, 1, 5           -> minimum 1   (the pair 9,10)
    5    15
     \             parent-child pairs: (10,5)=5, (10,15)=5, (5,9)=4  -> minimum 4
      9
```

**Returns 4; the answer is 1.** The pair 9 and 10 are adjacent in the ordering and three edges apart
in the tree. Tree adjacency and value adjacency are different relations, and the problem is about the
second one.

## LC 501 — and a definition change you must notice

```python
def find_mode(root):
    best, best_count, cur_val, cur_count = [], 0, None, 0
    stack, cur = [], root
    while cur or stack:
        while cur: stack.append(cur); cur = cur.left
        cur = stack.pop()
        if cur.val == cur_val: cur_count += 1
        else: cur_val, cur_count = cur.val, 1
        if cur_count > best_count:  best, best_count = [cur_val], cur_count
        elif cur_count == best_count: best.append(cur_val)
        cur = cur.right
    return best
```

Equal values are **contiguous** in the sorted stream, so a run counter is all you need — no hash map,
O(1) extra space beyond the output, which is exactly the stated follow-up.

**The gotcha:** LC 501 defines a BST with **`<=` and `>=`** — duplicates are legal there. LC 98
defines it with strict inequalities — duplicates are invalid. **Read the problem's own definition
every time.** Two problems, same data structure name, incompatible rules.

---

# Part 2 — Fact 2: search is O(h)

Each comparison eliminates an entire subtree, so you descend one level per comparison and never
backtrack. No stack, no recursion.

```python
def search_bst(root, val):
    while root and root.val != val:
        root = root.left if val < root.val else root.right
    return root
```

**O(h) time, O(1) space.** Measured — the *same* 1,023 keys, two insertion orders:

| insertion order | n | height | worst search | average search |
|---|---|---|---|---|
| bisection | 1,023 | **10** | **10** | 9.0 |
| sorted | 1,023 | **1,023** | **1,023** | 512.0 |

`log₂(1024) = 10`. The balanced tree hits it exactly. The sorted-insert tree is a linked list.
**Identical keys. Identical in-order output. 100× the work.**

**So say "O(h)" and then say what h is.** "O(log n)" for a plain BST is an overclaim, and this is a
problem where interviewers check. The honest sentence: *"O(h) — that's O(log n) if the tree is
balanced, O(n) worst case, and nothing here guarantees balance."*

## LC 701 — insert, and the reassignment pattern

```python
def insert_into_bst(root, val):
    if not root:
        return TreeNode(val)                              # create HERE
    if val < root.val:
        root.left = insert_into_bst(root.left, val)       # re-attach
    elif val > root.val:
        root.right = insert_into_bst(root.right, val)
    return root                                           # unchanged, but return it anyway
```

**`root.left = insert(root.left, val)` is the pattern to internalise.** The recursive call returns
the new subtree root and the parent re-attaches it. This is how a function that "returns a tree"
mutates a tree with no special case for "the tree was empty" and no parent pointers.

Same pattern in LC 450 (delete), LC 669 (trim), LC 108 (build from sorted array). If you find
yourself writing `if root.left is None: root.left = TreeNode(val)`, you're doing it the hard way —
you've written the base case one level too high, and now you need a separate case for an empty tree.

## LC 235 — LCA of a **BST**, and why it isn't LC 236

*The LCA of p and q is the first node you meet whose value lies **between** them.*

**Why:** descending from the root, if both p and q are smaller than the current node, both live in
its left subtree, so the current node cannot be their lowest common ancestor — go left. Mirror for
larger. The moment they **split** (or one equals the current node), you're standing on the deepest
node that has both below it. That is the LCA.

```python
def lca_bst(root, p, q):
    while root:
        if   p < root.val and q < root.val: root = root.left
        elif p > root.val and q > root.val: root = root.right
        else: return root                   # they split here, or one of them IS here
    return None
```

**O(h) time, O(1) space.** No recursion, no return-a-node contract, no post-order.

**The general LC 236 algorithm also works here — and using it is a real ding.** Measured, same
balanced 1,023-node BST:

| query | LC 235 nodes touched | LC 236 nodes touched |
|---|---|---|
| p=0, q=1 | **9** | 2,041 |
| p=0, q=1022 | **1** | 2,043 |
| p=300, q=700 | **1** | 2,043 |

Same answers. The general algorithm ignores the ordering and walks the whole tree: **O(n) where O(h)
was sitting right there.** If the word "BST" is in the title and you write the general version, you
have told the interviewer you didn't notice.

---

# Part 3 — Fact 3: the bounds argument, and LC 98

## First, run Block 1's contract test — because it fails, and the failure tells you the shape

`X` = "is my subtree a BST?" My children hand me `True, True`. **Am I a BST?**

**No.** I know both subtrees are internally valid, but I don't know whether *my* value is bigger than
everything on the left and smaller than everything on the right. A bare `True` doesn't carry that.

Block 1 said a failed contract test means the return type is too small, with two ways out. **Both
work here, and there's a third that isn't bottom-up at all.**

## Way A — widen the return

Hand back what the parent actually needs: validity **plus the subtree's min and max**.

```python
def is_valid_bst(root):
    def go(node):                                    # -> (is_bst, subtree_min, subtree_max)
        if not node:
            return (True, float('inf'), float('-inf'))    # the identity
        lb, lmin, lmax = go(node.left)
        rb, rmin, rmax = go(node.right)
        ok = lb and rb and lmax < node.val < rmin
        return (ok, min(lmin, node.val), max(rmax, node.val))
    return go(root)[0]
```

**Look at the identity for the empty tree: `(True, +inf, -inf)`.** Deliberately inverted, so that
`lmax = -inf < node.val` and `rmin = +inf > node.val` are both automatically satisfied. Block 1's
identity rule — the value that makes the combine step a no-op. Getting this backwards is the only
hard part of Way A.

## Way B — flip it around and push the constraint down

Instead of asking children to report their extremes upward, **tell each child the interval it is
allowed to live in**. Going left, the ceiling tightens to the parent's value; going right, the floor
does.

```python
def is_valid_bst(root):
    def ok(node, lo, hi):
        if not node: return True
        if not (lo < node.val < hi): return False
        return ok(node.left, lo, node.val) and ok(node.right, node.val, hi)
    return ok(root, float('-inf'), float('inf'))
```

**This is Block 1's shape 2, top-down** — and it *has* to be, because `(lo, hi)` is precisely the
information a subtree cannot compute for itself. The interval is a property of the **path from the
root**, which is the definition of top-down.

**Invariant:** `ok(node, lo, hi)` is `True` iff the subtree at `node` is a BST **and** all its keys
lie in `(lo, hi)`. The recursion preserves it because `lo`/`hi` are exactly the transport mechanism
for the definition's "every key in the subtree" quantifier. Induction on height. ∎

**O(n) time, O(h) space.** This is the answer to write first.

## Way C — in-order with a `prev`

```python
def is_valid_bst(root):
    prev, stack, cur = None, [], root
    while cur or stack:
        while cur: stack.append(cur); cur = cur.left
        cur = stack.pop()
        if prev is not None and cur.val <= prev: return False
        prev = cur.val
        cur = cur.right
    return True
```

Uses Fact 1's converse directly. **Verified: all three agree on 6,000 random trees, 0 mismatches.**

**Which to give:** lead with Way B (bounds), then say *"the other way is that in-order must be
strictly increasing, so I can stream it with a prev pointer."* Having both, and knowing they're the
same theorem read in two directions, is what a strong answer looks like here.

---

# Part 4 — The naive local check, and the tree that kills it

```python
def is_valid_bst_WRONG(node):
    if not node: return True
    if node.left  and node.left.val  >= node.val: return False
    if node.right and node.right.val <= node.val: return False
    return is_valid_bst_WRONG(node.left) and is_valid_bst_WRONG(node.right)
```

It enforces the property against **direct children only** — strictly weaker than the definition's
"every key in the subtree." A violation can be arbitrarily deep.

**Measured, and note row 2:**

| tree | correct | local check | |
|---|---|---|---|
| `[2,1,3]` | `True` | `True` | — |
| `[5,1,4,null,null,3,6]` | `False` | `False` | **LC 98's own sample — it does NOT catch the bug** |
| **`[3,null,4,2]`** | `False` | **`True`** | **the minimal killer — 3 nodes** |
| `[5,4,6,null,null,3,7]` | `False` | **`True`** | the canonical killer |
| `[10,5,15,null,null,6,20]` | `False` | **`True`** | 6 sits in 10's right subtree |

```
   3            at 4:  2 < 4      ok             5            at 6:  3 < 6 < 7   ok
    \           at 3:  4 > 3      ok            / \           at 5:  4 < 5 < 6   ok
     4                                         4   6
    /           but 2 is in 3's RIGHT              / \        but 3 is in 5's RIGHT
   2            subtree, and 2 < 3.               3   7       subtree, and 3 < 5.
```

**Say `[3,null,4,2]`** — three nodes is faster to draw on a whiteboard and makes the identical point.
Then the sentence: *"a local check enforces the property against children; the definition quantifies
over the whole subtree, and a violation can be arbitrarily deep."*

**How common is this failure?** Over 6,000 random small trees, the local check gave the wrong answer
on **76** of them — about 1.3%. It is not an exotic case you'd never hit; it's a coin-flip away in
any real test set. And LC 98's provided example doesn't catch it, so hand-testing ships it.

## Two more bounds bugs

| bug | counterexample | result |
|---|---|---|
| `lo = -2**31, hi = 2**31 - 1` as sentinels | `[-2147483648]` | **`False`**, should be `True` |
| same | `[2147483647]` | **`False`**, should be `True` |
| `prev = -2**31` in the in-order version | `[-2147483648]` | **`False`**, should be `True` |
| `lo <= node.val <= hi` (non-strict) | `[1,1]` | **`True`**, should be `False` |

LC 98's constraint is `-2^31 <= Node.val <= 2^31 - 1` — **the int32 sentinels are attainable values**,
and that is not an accident. Use `float('-inf')` / `float('inf')`, or `None` and test for it. In the
in-order version, `prev is None` is the habit worth keeping.

---

# Part 5 — Traps

| LC | Bug | Counterexample | Result |
|---|---|---|---|
| 98 | local check against children only | `[3,null,4,2]` | `True`, want `False` |
| 98 | same | `[5,4,6,null,null,3,7]` | `True`, want `False` |
| 98 | testing with LeetCode's own example | `[5,1,4,null,null,3,6]` | bug survives |
| 98 | `±2**31` as bounds | `[-2147483648]` | `False`, want `True` |
| 98 | `<=` instead of `<` | `[1,1]` | `True`, want `False` |
| 230 | traverse all n, then index | large n, small k | correct but O(n) |
| 530 | compare parent–child pairs | `[10,5,15,null,9]` | 4, want 1 |
| 530 | `abs()` on a sorted stream | — | harmless, but says you didn't notice it's sorted |
| 501 | assume duplicates are illegal | `[1,null,2,2]` | this problem's BST **allows** them |
| 235 | use the general LC 236 algorithm | balanced n=1023 | 2,041 nodes touched vs 9 |
| 700/701 | recursion where a loop works | — | O(h) space for nothing |
| any | "search is O(log n)" | sorted-insert BST | it's O(h); h = n here |

---

# Part 6 — Recognition

Run this the moment you see "BST":

1. **Does the problem want order — k-th, smallest, gap, range, sorted, median?**
   → in-order. Stream it with `prev`. Early-exit if you can.
2. **Does it want "greater than" / "larger" / a suffix sum?**
   → **reverse** in-order (right, node, left) = descending. LC 1038, 538.
3. **Does it want to find, insert, or locate one value or one pair?**
   → the O(h) descent, iterative. LC 700, 701, 235, 270.
4. **Does it want to *verify* the BST property?**
   → bounds, top-down. LC 98, 700's validation variants.
5. **Does it want to rebuild or rebalance?**
   → sorted array ↔ tree. LC 108, 109, 897, 1382.

**Anti-signal:** if your solution never uses the ordering — if it would work identically on a shuffled
binary tree — you have almost certainly missed the point. That's the LC 235-vs-236 mistake, and it's
the most common way to lose points on a BST problem while still returning the right answer.

---

# Part 7 — Your problems · 50 min

```
cd ~/Desktop/leetcode && python3 block4.py
```

| # | LC | Function | The thing it teaches |
|---|---|---|---|
| 1 | 98 | `is_valid_bst` | **write it both ways** — bounds, then in-order |
| 2 | 230 | `kth_smallest` | early exit, O(h + k) |
| 3 | 700 | `search_bst` | the O(h) descent, iterative |
| 4 | 701 | `insert_into_bst` | the reassignment pattern |
| 5 | 235 | `lca_bst` | use the ordering, not the general algorithm |
| 6 | 530 | `min_diff` | closest pair is adjacent **in-order** |
| 7 | 501 | `find_mode` | run counting; duplicates are legal *here* |

Verified the checker catches both headline bugs:

| bug | caught by |
|---|---|
| `is_valid_bst` checks children only | `[5,4,6,null,null,3,7]` → `True`, want `False` |
| `min_diff` compares parent–child | `[10,5,15,null,9]` → 4, want 1 |

**Exit criterion — this is half the exit test, so do it properly:**

1. LC 98 cold, **both ways**.
2. `[3,null,4,2]` drawn from memory, with the quantifier sentence.
3. The reason LC 98 must be top-down, stated as a contract-test failure.

---

**Next: Block 5 — construction and serialization.** LC 105's shared cursor, why left must be built
before right, and why bare preorder is ambiguous.
