# Block 5 — Construction and serialization

**60 min.** Every code block and every number below was executed before it was written down.

**File:** `~/Desktop/leetcode/block5.py` (5 stubs).
**Backlog:** block0 (6) · block1 (8) · block2 (4) · block3 (6) · block4 (7) · block5 (5) = **36.**

---

## The one question underneath every problem in this block

A tree is two things: **values** and **shape**. A traversal flattens it into a sequence, which
necessarily loses something. So:

> **What information is enough to pin the shape back down?**

Everything here — LC 105, 106, 108, 297, 449, 889 — is one answer to that. So rather than assert it,
I enumerated **every labelled binary tree on 1–5 nodes** (all shapes × all value permutations —
5,411 trees) and checked which signatures are injective:

| signature | determines the tree? | first collision |
|---|---|---|
| preorder alone | **no** | `[1,2]` and `[1,null,2]` both give `1,2` |
| inorder alone | **no** | `[2,null,1]` and `[1,2]` both give `2,1` |
| postorder alone | **no** | `[1,2]` and `[1,null,2]` both give `2,1` |
| **preorder + inorder** | **YES** | — **LC 105** |
| **inorder + postorder** | **YES** | — **LC 106** |
| preorder + postorder | **no** | `[1,2]` and `[1,null,2]` give `(1,2)` and `(2,1)` — **LC 889** |
| **preorder + null sentinels** | **YES** | — **LC 297** |
| inorder + null sentinels | **no** | `[2,null,1]` and `[1,2]` both give `#,2,#,1,#` |
| **postorder + null sentinels** | **YES** | — |
| **level-order + sentinels** | **YES** | — LeetCode's own display format |

Three things in that table are worth stopping on.

**Why any single traversal fails.** All three collide on the same pair: a root with only a left child
versus a root with only a right child. One traversal tells you the *set* and an ordering, but a
one-child node has nothing to disambiguate which side the child is on.

**Why preorder + postorder fails but preorder + inorder works.** Preorder gives you the root first;
postorder gives it last. Neither tells you *how the rest splits*. Inorder does — the root's position
in the inorder sequence is exactly the boundary between the two subtrees. **Inorder is the one that
carries the split.** That's the whole reason it appears in both LC 105 and LC 106.

**Why sentinels rescue preorder but not inorder.** In an in-order walk the sentinel pattern is
*always* `# v # v # … v #` — strictly alternating, n values and n+1 nulls, regardless of shape. It
carries **zero bits of information**. In preorder the nulls appear in shape-dependent positions, so
they carry the shape. Verified: `[2,null,1]` and `[1,2]` both serialize in-order to `#,2,#,1,#`.

---

# Part 1 — LC 105, preorder + inorder

## The two facts, and there are only two

1. **Preorder gives you the root.** `preorder[0]` is the root of the whole tree; more generally the
   next unconsumed preorder element is the root of the next subtree to build.
2. **Inorder gives you the split.** Find that root's index `m` in the inorder array; everything left
   of `m` is the left subtree, everything right is the right subtree. What you actually needed from
   this is their **sizes**.

```
preorder = [3, 9, 20, 15, 7]          3 is the root
inorder  = [9, 3, 15, 20, 7]          3 sits at index 1
                ^
           [9] | [15, 20, 7]          left subtree has 1 node, right has 3
```

Now recurse. The left subtree's preorder is the next 1 element, the right subtree's is the 3 after
that — **and you never have to compute those offsets**, because a single shared cursor walking
preorder left-to-right hands them out in exactly the right order.

## The template

```python
def build_tree(preorder, inorder):
    pos = {v: i for i, v in enumerate(inorder)}     # value -> index, built ONCE
    i = 0                                           # cursor into preorder
    def go(lo, hi):                                 # build the subtree spanning inorder[lo..hi]
        nonlocal i
        if lo > hi: return None
        node = TreeNode(preorder[i]); i += 1
        m = pos[node.val]
        node.left  = go(lo, m - 1)                  # LEFT FIRST — mandatory
        node.right = go(m + 1, hi)
        return node
    return go(0, len(inorder) - 1)
```

**Invariant.** `go(lo, hi)` builds the subtree occupying `inorder[lo..hi]`, and on entry the cursor
`i` points at that subtree's root in `preorder`. On exit, `i` has advanced past **exactly** the nodes
of that subtree.

**O(n) time, O(n) space** for the map, plus O(h) recursion.

## Why left must be built before right

Preorder is `root, [ENTIRE left subtree], [ENTIRE right subtree]`. The right subtree's root sits in
`preorder` **after all of the left subtree's nodes**. The cursor is a single shared counter, so
building right first consumes those positions out of order and every subsequent read is off by the
left subtree's size.

Measured, with the two lines swapped:

| tree | left-first | right-first |
|---|---|---|
| `[3,9,20,null,null,15,7]` | correct | **`IndexError`** |
| `[1,2,3]` | correct | **`IndexError`** |
| `[1,2,3,4,5,null,6]` | correct | **`IndexError`** |
| `[1,2]` (left chain) | correct | correct — no right subtree to get wrong |
| `[1,null,2]` (right chain) | correct | correct |

It crashes rather than silently mis-building, which is luck. **The general lesson: whenever a
recursion shares one mutable cursor, the order of the recursive calls is part of the algorithm, not a
style choice.** Part 4's deserializer is the same hazard.

## Why the value→index map

Without it you call `inorder.index(root_val)` — an O(n) scan inside an O(n) recursion. Measured on a
left-skewed chain (worst case for the scan):

| n | value→index map | `list.index` scan | scan growth |
|---|---|---|---|
| 2,000 | 1.18 ms | 12.55 ms | — |
| 4,000 | 2.35 ms | 46.63 ms | **3.7×** |
| 8,000 | 4.77 ms | 183.50 ms | **3.9×** |
| 16,000 | 14.35 ms | 678.31 ms | **3.7×** |

~2× per doubling versus ~3.8×: **linear versus quadratic**, measured.

## The precondition you must say out loud

**LC 105 guarantees distinct values, and the whole approach depends on it** — `pos` is only
well-defined if each value appears once. Measured:

| tree | preorder | inorder |
|---|---|---|
| `[1,1]` (left child) | `[1,1]` | `[1,1]` |
| `[1,null,1]` (right child) | `[1,1]` | `[1,1]` |

**Identical inputs, different trees.** With duplicates the problem has no unique answer. Saying
*"this relies on the values being distinct, which the constraints guarantee"* is a cheap, real point.

---

# Part 2 — LC 106, and LC 889

## LC 106 is 105 mirrored in every respect

Postorder is `[left subtree], [right subtree], root`. So the root is at the **end**, and the subtree
that sits immediately before it is the **right** one.

```python
def build_tree_106(inorder, postorder):
    pos = {v: i for i, v in enumerate(inorder)}
    i = len(postorder) - 1                        # cursor starts at the END
    def go(lo, hi):
        nonlocal i
        if lo > hi: return None
        node = TreeNode(postorder[i]); i -= 1     # and moves BACKWARDS
        m = pos[node.val]
        node.right = go(m + 1, hi)                # RIGHT FIRST
        node.left  = go(lo, m - 1)
        return node
    return go(0, len(inorder) - 1)
```

Three changes, all forced by the same argument: cursor starts at the end, decrements, and **right is
built first** — because walking postorder backwards you meet the right subtree before the left.

Getting 105 right and then writing 106 by "changing preorder to postorder" gives you a subtly broken
function. Derive the direction; don't pattern-match.

## LC 889 — and the answer to give

Preorder + postorder does **not** determine the tree (verified above). LC 889 says *"return any of
them"* precisely because of that. **Say the ambiguity out loud** — the collision is any node with
exactly one child, since you can't tell which side it's on. It's a one-sentence observation that
shows you understand why 105 and 106 use inorder and this one can't.

## LC 108 — sorted array → balanced BST

No traversals needed. The array **is** the in-order sequence, so pick the middle as the root and the
halves as the subtrees.

```python
def sorted_to_bst(nums):
    def go(lo, hi):
        if lo > hi: return None
        m = (lo + hi) // 2
        node = TreeNode(nums[m])
        node.left  = go(lo, m - 1)
        node.right = go(m + 1, hi)
        return node
    return go(0, len(nums) - 1)
```

**Why it's balanced:** each call splits the remaining range as evenly as possible, so the depth
recurrence is `T(n) = T(n/2) + 1` and the height is ⌊log₂ n⌋ — the minimum possible. Verified: for
n = 15 the height comes out 3, which equals `min_possible_height_edges`.

**`(lo+hi)//2` and `(lo+hi+1)//2` are both correct** and produce different trees; LC 108 accepts any
balanced answer. Measured on `[-10,-3,0,5,9]`: `[0,-10,5,null,-3,null,9]` versus `[0,-3,9,-10,null,5]`
— both height 2. Say "either midpoint works, the problem accepts any balanced tree."

**The failure the checker catches:** returning a tree with the correct in-order but no balancing (a
right chain). In-order is right, answer is wrong — and `block5.py` reports *"height 4, minimum
possible is 2 — not balanced"* rather than a value mismatch.

---

# Part 3 — LC 297, serialize and deserialize

**The contract.** Preorder plus an explicit **null sentinel** is unambiguous, because every node then
contributes a fully-delimited left and right subtree.

```python
def serialize(root):
    out = []
    def go(node):
        if not node:
            out.append('#'); return
        out.append(str(node.val))
        go(node.left); go(node.right)
    go(root)
    return ','.join(out)

def deserialize(data):
    vals = iter(data.split(','))          # ONE shared cursor
    def go():
        v = next(vals)
        if v == '#': return None
        node = TreeNode(int(v))
        node.left  = go()                 # LEFT FIRST — same hazard as LC 105
        node.right = go()
        return node
    return go()
```

**O(n) time and O(n) output both ways; O(h) recursion.** Verified round-tripping 13 trees including
`[]`, `[1]`, `[-1,-2,-3]`, `[0]`, `[12,3]`, `[1000,-1000]` and right chains.

## Size, and the follow-up

**297 always emits `2n + 1` tokens** — n values and n+1 nulls. (That n+1 is Block 0's counting fact:
`2n` child slots, `n−1` filled, `n+1` empty.) Measured:

| tree | n | 297 tokens | 449 tokens | 297 chars | 449 chars |
|---|---|---|---|---|---|
| perfect h=3 | 15 | 31 | 15 | 66 | 34 |
| perfect h=6 | 127 | 255 | 127 | 653 | 397 |
| chain of 20 | 20 | 41 | 20 | 91 | 49 |

**LC 449 is the follow-up: serialize a *BST*.** There you can drop the sentinels entirely, because the
ordering recovers the structure — rebuild with the same `(lo, hi)` bounds argument from Block 4:

```python
def deserializeBST(data):
    if not data: return None
    vals = [int(x) for x in data.split(',')]
    i = 0
    def go(lo, hi):
        nonlocal i
        if i >= len(vals) or not (lo < vals[i] < hi): return None
        node = TreeNode(vals[i]); i += 1
        node.left  = go(lo, node.val)
        node.right = go(node.val, hi)
        return node
    return go(float('-inf'), float('inf'))
```

That's Block 4's LC 98 bounds check reused as a *parser* — the interval tells you whether the next
value belongs in this subtree at all. Verified on 6 BSTs including sorted and reverse-sorted inserts.

## The three encoding bugs

**① Index arithmetic instead of a shared cursor.**

```python
def go(i):                                # BUG
    if vals[i] == '#': return None
    n = TreeNode(int(vals[i]))
    n.left  = go(i + 1)
    n.right = go(i + 2)                   # assumes the left subtree is ONE token long
    return n
```

Measured: `1,2,#,#,3,4,#,#,5,#,#` deserializes to **`[1,2]`** — a silently truncated tree, no
exception. Use the iterator (or an index in a `nonlocal`); the iterator version cannot be got wrong.

**② No delimiter.** `''.join` turns `[12,3]` into `123###`, which is unparseable. Comma-join, or
fixed width, or length-prefix.

**③ Negative values.** `-1,-2,#,#,-3,#,#` round-trips fine through `int()`, but a hand-rolled
character-at-a-time parser does not. LC 297 allows `-1000 ≤ Node.val ≤ 1000`.

## A note on the BFS encoding

LeetCode's own display format (`[1,2,3,null,null,4,5]`) is level-order with sentinels, and the table
at the top confirms it's unambiguous. It's a perfectly good answer — but it needs a queue on both
sides and it's strictly longer on sparse trees. **Preorder is the better default**; mention the BFS
one exists if asked about alternatives.

---

# Part 4 — Traps

| LC | Bug | Counterexample | Result |
|---|---|---|---|
| 105 | build right before left | `[3,9,20,null,null,15,7]` | `IndexError` |
| 105 | `inorder.index(v)` instead of a map | n = 16,000 | 678 ms vs 14 ms — O(n²) |
| 105 | assume it works with duplicates | `[1,1]` vs `[1,null,1]` | identical inputs, different trees |
| 106 | copy 105 without reversing | any tree with a right subtree | wrong tree or `IndexError` |
| 108 | correct in-order but unbalanced | `[-10,-3,0,5,9]` | height 4, minimum is 2 |
| 297 | `go(i+1)` / `go(i+2)` index arithmetic | `1,2,#,#,3,4,#,#,5,#,#` | `[1,2]`, silently truncated |
| 297 | `''.join` with no delimiter | `[12,3]` | `123###`, unparseable |
| 297 | preorder with no sentinels | `[1,2]` vs `[1,null,2]` | identical encodings |
| 297 | build right before left in deserialize | any | mirrored or truncated |
| 889 | claim the answer is unique | one-child node | it isn't — say so |

---

# Part 5 — Recognition

1. **Two traversals given?** → check the table at the top. If one of them is **inorder**, you have the
   split and it's LC 105/106. If not, say the answer isn't unique.
2. **A sorted array?** → the array is the in-order; take the middle. LC 108, 109.
3. **"Encode to a string / design a codec"?** → preorder + sentinels. If it's a **BST**, drop them and
   parse with bounds. LC 297, 449.
4. **"Find duplicate subtrees" / "is this a subtree of that"?** → serialize each subtree and use the
   string as a **key**. LC 652, 572 — that's Block 6, idiom 8, and it's this block's machinery reused
   for a completely different purpose.

---

# Part 6 — Your problems · 40 min

```
cd ~/Desktop/leetcode && python3 block5.py
```

| # | LC | Function | The thing it teaches |
|---|---|---|---|
| 1 | 105 | `build_tree` | shared cursor; left before right; the map |
| 2 | 106 | `build_tree_106` | derive the mirror, don't pattern-match |
| 3 | 108 | `sorted_to_bst` | the array is the in-order |
| 4 | 297 | `serialize` | null sentinels |
| 5 | 297 | `deserialize` | one shared cursor again |

Verified the checker catches all three headline bugs:

| bug | caught by |
|---|---|
| 105 builds right first | `IndexError: list index out of range` |
| 108 correct in-order, not balanced | *"height 4, minimum possible is 2 — not balanced"* |
| deserialize uses `go(i+1)/go(i+2)` | round-trips `[3,9,20,...]` to `[3,9]` |

**Exit criterion:** LC 105 cold, and you can say why swapping the two recursive calls throws rather
than silently mis-building.

---

**Next: Block 6 — tricks and patterns.** Twelve reusable idioms with the statement-tell for each,
including LC 437 — prefix sums from your hashing notes, run along a root-to-node path.
