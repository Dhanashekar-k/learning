# Block 1 — The frame and the three shapes

**90 minutes. The most important block of the day** — everything after it is an instance of what's
here. Every code block and every number below was executed before it was written down.

**Files:** `~/Desktop/leetcode/block1.py` (8 stubs + self-grading checker), `tree.py` (harness).

---

## First: the three Block 0 items this block is built on

You missed all three. They're not optional here, so they're stated once, correctly, and then used.

**① The three orders. You had pre and in swapped.** Verified on `[1,2,3,4,5]`:

| order | where the **root** is visited | result |
|---|---|---|
| **pre**order | **root** first, then left, then right | `[1,2,4,5,3]` |
| **in**order | left, **root** in the middle, right | `[4,2,5,1,3]` |
| **post**order | left, right, **root** last | `[4,5,2,3,1]` |

The prefix tells you where the root goes. *Pre* = root before the children. *Post* = root after.

**② The base case IS the convention.**

```python
def depth_nodes(n):   return  0 if not n else 1 + max(...)   # 0 empty, 1 leaf  <- LC 104
def height_edges(n):  return -1 if not n else 1 + max(...)   # -1 empty, 0 leaf <- textbook
```

Same body. The base case decides the unit. Pick it deliberately, every time.

**③ The base case's value is the identity element** — the value that makes your combine step a
no-op. `max` → `-inf`, `min` → `+inf`, `+` → `0`, `and` → `True`, `or` → `False`, "find a node" →
`None`. If you can't name the identity, you haven't decided what combine is.

---

# Part 1 — Why you need a frame

A tree in these problems has up to 10⁴ nodes. You cannot hold it in your head, and you cannot write
a rule that mentions specific nodes. So you need a rule that is **local**: it talks about *one* node,
*its* children, and *its* parent — and nothing else.

Tree recursion is the machine that turns a local rule into a global answer. Your entire job on a tree
problem is to **find the local rule**. Once you have it, the code is three lines and writing it is
clerical.

Everything that goes wrong goes wrong at the local rule, not in the code.

---

# Part 2 — The three questions

Before writing anything, answer these in order. Out loud.

| | Question | Where it lives in code |
|---|---|---|
| **DOWN** | What does my parent have to tell me that I can't see from here? | function **parameters** |
| **UP** | What does my parent need from me? | **return value** |
| **BASE** | What's the answer for the empty tree? | `if not node: return ...` |

## Derive LC 104 with them

*"Maximum Depth: the number of nodes along the longest path from the root down to the farthest leaf."*

- **DOWN — what does my parent tell me?** Nothing. Depth of *my* subtree doesn't depend on what's
  above me. Parameter list is just `node`.
- **UP — what does my parent need?** The depth of my subtree, so it can add itself. One integer.
- **BASE — empty tree?** Zero nodes on the longest path, so `0`. (The problem says "number of nodes",
  so this is the node convention — item ② above.)

Now the local rule writes itself. *My* longest path is: me, plus the longer of my children's longest
paths.

```python
def max_depth(root):
    if not root:
        return 0
    return 1 + max(max_depth(root.left), max_depth(root.right))
```

**Notice `None` is the base case, not "leaf".** A leaf is just a node whose two children are both
empty: `1 + max(0, 0)` = 1. You never write a leaf case. Handling `None` handles leaves for free,
and that's why `None` is the right base — special-casing leaves means writing the combine step twice
and getting it wrong once.

---

# Part 3 — The contract test

> **If my children hand me exactly `X`, can I produce `X` for my parent?**

This is a **diagnostic you run before coding**, and it has two outcomes.

**Yes — LC 104.** `X` = "depth of my subtree." Children give me `3` and `1`; I return `1 + max(3,1)`
= `4`. The contract closes. Write the code.

**No — LC 110 (Balanced).** `X` = "is my subtree balanced?" Children both hand me `True`.
**Am I balanced?** I have no idea. Balance *at me* is a claim about my children's **heights**, and a
`True` doesn't carry a height.

Verified counterexample — `[1,2,3,4,5,null,null,6]`:

```
        1              left subtree (2):  height 3, balanced  -> True
       / \             right subtree (3): height 1, balanced  -> True
      2   3
     / \                |3 - 1| = 2 > 1
    4   5               root is NOT balanced
   /
  6                     a bool-only version returns True. Correct answer: False.
```

**"No" always means the same thing: your return type is too small.** It never means the body is
wrong. Debugging the body of a function with the wrong contract is the single biggest time-waster in
this topic.

There are exactly **two ways out**, and they're the subject of Parts 6 and 7.

---

# Part 4 — Shape 1: bottom-up

Return the answer, compose it from your children's answers, ignore everything above you.

```python
def solve(node):
    if not node:
        return IDENTITY
    l, r = solve(node.left), solve(node.right)
    return combine(node.val, l, r)
```

**Invariant:** every call returns the correct answer for its own subtree, using only information
inside that subtree. Induction on height; base case is the empty tree.
**O(n) time, O(h) space.**

The visit happens **after** both recursive calls — that's the **postorder** position, and that's the
whole connection to item ①: *postorder = bottom-up = compose the children's answers.*

## LC 226 — Invert. Combine is a swap.

```python
def invert(root):
    if not root: return None
    root.left, root.right = invert(root.right), invert(root.left)
    return root
```

Contract test: children hand me their fully-inverted subtrees; I hang them on opposite sides. Closes.
The tuple assignment evaluates both right-hand sides before assigning either — write it as two
statements and you must use a temp, or you'll invert the left subtree twice.

## LC 100 / 101 — the **pair** contract

*"Are these two trees the same?"* is not a property of one node. It's a property of a **pair**. So
the contract is over a pair, the function takes two nodes, and the base case has **three** branches:

```python
def is_same(p, q):
    if not p and not q: return True       # both empty
    if not p or not q:  return False      # exactly one empty -> different SHAPE
    return p.val == q.val and is_same(p.left, q.left) and is_same(p.right, q.right)
```

The middle line is what makes `[1,2]` and `[1,null,2]` different — verified, they return `False`.
Skip it and you compare values while ignoring structure.

**LC 101 is LC 100 with one character changed.** Symmetry means my left subtree mirrors my right, so
compare `a.left` against `b.right`:

```python
def is_symmetric(root):
    def mirror(a, b):
        if not a and not b: return True
        if not a or not b:  return False
        return a.val == b.val and mirror(a.left, b.right) and mirror(a.right, b.left)
    return True if not root else mirror(root.left, root.right)
```

`[1,2,2,3,4,4,3]` → `True`. `[1,2,2,null,3,null,3]` → `False`, and it's the test that catches the
`mirror(a.left, b.left)` bug — both children have one child, but on the *same* side.

---

# Part 5 — Shape 2: top-down

Bottom-up covers a lot. Here's where it breaks.

## LC 112 — Path Sum. Try bottom-up first, and watch it fail.

*"Is there a **root**-to-leaf path summing to `targetSum`?"*

Contract test: `X` = "does my subtree contain a path summing to target?" Children hand me `False`,
`False`. Can I answer? **No** — and not because my return type is too small. Because the question
mentions **the root**, and my subtree has no idea how much of the target was already spent getting
down to me. That's information from **above**, and no return value from below can supply it.

**That's the tell.** When a node needs to know *where it sits*, information has to flow **down**, as
a parameter.

```python
def solve(node, state):
    if not node: return IDENTITY
    if violates(node, state): return FAIL
    return solve(node.left,  extend(state, node)) or solve(node.right, extend(state, node))
```

```python
def has_path_sum(root, target):
    if not root: return False
    if not root.left and not root.right:        # LEAF: the path ends here
        return target == root.val
    rest = target - root.val
    return has_path_sum(root.left, rest) or has_path_sum(root.right, rest)
```

The state going down is "how much target is left." The visit is at the **preorder** position — you
consume `node.val` on the way *in*. Item ① again: *preorder = top-down = the answer depends on the
path from the root.*

**O(n) time, O(h) space.** Top-down is not more expensive than bottom-up. It's differently informed.

## The leaf-vs-null trap — and it bites twice

Part 2 said the base case is `None`, not "leaf." **Here it's the opposite**, and you need to know
why: the problem's objects are root-to-**leaf** paths. `None` is not a path of length zero — it is
not a path at all, and **a node with one child is not a leaf**.

Write `if not root: return target == 0` and it treats the missing child of a one-child node as a
finished path. Measured:

| tree | target | correct | `if not root: return target == 0` |
|---|---|---|---|
| `[1,2]` | 1 | `False` | **`True`** — 1 isn't a leaf, but its missing right child answered |
| `[]` | 0 | `False` | **`True`** — an empty tree has no path |
| `[5,4,8,11,null,13,4,7,2,null,null,null,1]` | 22 | `True` | `True` — **LeetCode's own sample doesn't catch it** |

That third row is the lesson. Test with the provided example and you ship the bug.

## LC 111 — the same trap, and here it's silent

*Minimum* depth to a **leaf**. The tempting line is wrong:

```python
return 1 + min(min_depth(root.left), min_depth(root.right))     # BUG
```

On a one-child node the missing side returns `0`, `min` picks it, and you report a depth no path has.
Measured on `[2,null,3,null,4,null,5,null,6]` — a right chain: **returns 1, correct answer 5.**

```python
def min_depth(root):
    if not root: return 0
    if not root.left:  return 1 + min_depth(root.right)     # only one real side
    if not root.right: return 1 + min_depth(root.left)
    return 1 + min(min_depth(root.left), min_depth(root.right))
```

**Why 104 doesn't have this problem:** `max` never picks the `0` from a missing child, because the
real side is always ≥ it. `min` always picks it. The asymmetry is the whole bug.

---

# Part 6 — Shape 3: the accumulator

## Derive it from LC 543, by failing first

*"Diameter: the length of the longest path between **any two** nodes, in **edges**. It may or may not
pass through the root."*

**Attempt — bottom-up.** `X` = "the diameter of my subtree." Children hand me `4` and `2`. My
diameter is the largest of:

1. the best path entirely inside my left subtree — I have that, it's `4`
2. the best path entirely inside my right subtree — I have that, it's `2`
3. **the path that goes down-left, through me, and down-right** — I do **not** have that

For (3) I need my children's **heights**, and a diameter doesn't carry a height. **Contract fails.**

**And here's the failure that hides.** The obvious patch is "just use the heights at the root":

```python
def diameter(root):                       # WRONG
    def h(n): return 0 if not n else 1 + max(h(n.left), h(n.right))
    return h(root.left) + h(root.right)
```

That's case (3) only — it assumes the longest path bends *at the root*. Measured:

```
      1        longest path: 5-3-2-4-6 = 4 edges
       \       through the root:  0 + 3 = 3 edges
        2
       / \     through-root version returns 3.  Correct: 4.
      3   4
     /     \   ...and on [1,2,3,4,5] it returns 3, which IS correct.
    5       6  The bug is invisible on the textbook tree.
```

Array form: `[1,null,2,3,4,5,null,null,6]`. **Keep this tree.** It's the standard test for anything
in this family.

## The two ways out of a failed contract

**Way A — widen the return.** Hand back a tuple carrying both things:

```python
def diameter(root):
    def go(node):
        if not node: return (0, 0)                       # (height, best diameter here)
        lh, ld = go(node.left)
        rh, rd = go(node.right)
        return (1 + max(lh, rh), max(ld, rd, lh + rh))
    return go(root)[1]
```

**Way B — return the ingredient, accumulate the answer on the side.**

```python
def diameter(root):
    best = 0
    def height(node):
        nonlocal best
        if not node: return 0
        l, r = height(node.left), height(node.right)
        best = max(best, l + r)            # RECORD the answer (edges through me)
        return 1 + max(l, r)               # RETURN the ingredient (my height)
    height(root)
    return best
```

**Both are correct** — verified identical on 8 fixed trees plus 3,000 random ones, 0 mismatches.
Way A is more explicit and needs no `nonlocal`; **Way B is the one to own**, because it's the shape
LC 124, 687, 337 and 1372 all use, and because the split makes the reasoning visible.

## Why the split contract exists at all

> **The quantity the problem asks for is not composable. The quantity you pass up is.**

You cannot build the best *bent* path from your children's best bent paths — theirs both turn
downward and can't be joined. What *is* composable is the one-sided, downward-only version: height
(543), best downward path sum (124), best downward chain (687). So you pass the composable thing up
and catch the answer as it goes by.

**Two invariants, and state both in the room:**

1. `height(node)` returns the best **one-sided** value — realized by a path starting at `node` and
   only going down. That's what makes it usable by the parent: the parent can extend it.
2. When `height(node)` returns, `best` is correct for every path whose **highest point** is at or
   below `node`. Every path has exactly one highest point, so every path is considered exactly once.

Invariant 2 is why one pass is enough and why you never "check the other subtrees too."

Note the unit shift, deliberately: `l` and `r` are node counts; `l + r` is an **edge** count. A
subtree of node-depth `l` hangs off me by `l` edges, so `l + r` edges is exactly down-left, through
me, down-right. Item ② — decide your units and say them.

## The three ways the accumulator fails

**Failure A — returning the answer instead of the ingredient.** You write
`return max(l + r, l, r)` because that's the diameter. Measured:

| tree | returns | correct |
|---|---|---|
| `[1,2,3,4,5]` | **0** | 3 |
| `[1,2]` | **0** | 1 |
| `[1,null,2,3,4,5,null,null,6]` | **0** | 4 |

**Zero for every input.** Leaves return 0 and nothing ever adds the `+1` that only the *height*
carries. **The answer has no growth rule; the ingredient does.** If your recursion returns a
constant, this is why.

**Failure B — assuming the path crosses the root.** The `[1,null,2,3,4,5,...]` tree above. Invisible
on `[1,2,3,4,5]`.

**Failure C — a local `best` instead of `nonlocal`.** Measured on `[1,2,3,4,5]` (correct = 3):

| written as | result |
|---|---|
| `best = max(best, l+r)`, no `nonlocal` | `UnboundLocalError: cannot access local variable 'best'` |
| same, plus `best = 0` at the top of the helper | returns **0** — no error, silently wrong |

The loud one is the lucky one. Two keyword-free alternatives if `nonlocal` slips your mind: a
one-element list `best = [0]` mutated as `best[0]`, or `self.best`. Know all three — an interviewer
who doesn't write Python daily will ask why it's needed.

---

# Part 7 — LC 110, and a complexity claim I got wrong

Part 3 showed the bool contract failing. Both ways out apply:

```python
def is_balanced(root):                          # Way B: -1 as a poison value
    def h(node):
        if not node: return 0
        l = h(node.left)
        if l == -1: return -1                   # already failed below — stop
        r = h(node.right)
        if r == -1: return -1
        return -1 if abs(l - r) > 1 else 1 + max(l, r)
    return h(root) != -1
```

`-1` is a legal encoding here **only because a real height is never negative** in the node
convention. That's the same trick as `float('-inf')` for `max` — a value outside the answer's range,
used to carry a second meaning. The tuple version `(height, is_balanced)` is equally fine.

## The correction

In the day plan I wrote "why the naive version is O(n²)". **I measured it, and that's wrong** for the
version people actually write. The naive version recomputes `height` at every node:

```python
def is_balanced_naive(root):
    if not root: return True
    return abs(height(root.left) - height(root.right)) <= 1 \
       and is_balanced_naive(root.left) and is_balanced_naive(root.right)
```

Measured, on perfect trees (where the answer is `True`, so nothing short-circuits):

| n | `height()` calls | calls / n | ms | growth |
|---|---|---|---|---|
| 1,023 | 18,434 | 18.0 | 3.0 | — |
| 2,047 | 40,962 | 20.0 | 6.6 | 2.22× |
| 4,095 | 90,114 | 22.0 | 14.3 | 2.18× |
| 8,191 | 196,610 | 24.0 | 31.2 | 2.18× |
| 16,383 | 425,986 | 26.0 | 68.2 | 2.19× |

`calls / n` = 18, 20, 22, 24, 26 — that's **2·log₂n**, each node's height recomputed once per
ancestor. Doubling n multiplies time by ~2.2, not 4. **It is Θ(n log n), not Θ(n²).**

And on a degenerate chain — the shape that *should* be the n² case — it's **linear** (2,000 calls at
n=1,000; 16,000 at n=8,000), because `and` short-circuits at the root, which is exactly where the
imbalance is.

To actually reach n² you have to defeat the short-circuit:

| n (chain) | `height()` calls | calls / n² | ms | growth |
|---|---|---|---|---|
| 500 | 250,500 | 1.002 | 55 | — |
| 1,000 | 1,001,000 | 1.001 | 224 | 4.06× |
| 2,000 | 4,002,000 | 1.000 | 927 | 4.13× |
| 4,000 | 16,004,000 | 1.000 | 3,666 | 3.96× |

**What to say in the room:** *"The naive version recomputes height at every node — that's O(n log n)
on a balanced tree, since each node's height gets recomputed once per ancestor. The one-pass version
returns the height and a failure flag together, so it's O(n)."* Measured, one-pass is **12–24× faster**
at these sizes.

If you'd said "O(n²)" and a sharp interviewer asked you to justify it, you'd have been stuck. This is
what "verify the claim" means — I asserted it, measured it, and it was wrong.

---

# Part 8 — The choosing rule

Mechanical. Run it before writing.

> **Can a node decide its own answer knowing only its two children's answers?**
>
> **Yes** → bottom-up. Return that answer.
> **No, it needs to know where it sits** → top-down. Pass state down as a parameter.
> **Yes, but that answer isn't what the parent needs** → accumulator. Return the ingredient,
> record the answer in `nonlocal`.

| | Shape | Down | Up | Answer is | Visit position | Problems |
|---|---|---|---|---|---|---|
| 1 | bottom-up | nothing | the answer | root's return value | **post**order | 104, 226, 100, 101, 111, 236 |
| 2 | top-down | path context | a verdict | root's return value | **pre**order | 112, 113, 129, 98, 1448 |
| 3 | accumulator | nothing | an **ingredient** | a side variable | **post**order | **543, 124**, 687, 1372 |
| — | widened return | nothing | a **tuple** | root's return value | **post**order | 110, 337, 333 |

---

# Part 9 — Your problems · 55 min

```
cd ~/Desktop/leetcode && python3 block1.py
```

Eight stubs. **Before each one, say the three questions out loud** — down, up, base. If you can't
answer them, you're not ready to type.

| # | LC | Function | Shape | The thing it teaches |
|---|---|---|---|---|
| 1 | 104 | `max_depth` | bottom-up | the frame, cleanly |
| 2 | 226 | `invert` | bottom-up | combine is a swap; simultaneous assignment |
| 3 | 100 | `is_same` | bottom-up, **pair** | three-branch base case |
| 4 | 101 | `is_symmetric` | bottom-up, pair | `a.left` vs `b.right` |
| 5 | 111 | `min_depth` | bottom-up + **leaf** guard | `min` picks the phantom 0 |
| 6 | 112 | `has_path_sum` | **top-down** | state flows down; leaf base case |
| 7 | 110 | `is_balanced` | **widened return** | the contract test's "no" |
| 8 | 543 | `diameter` | **accumulator** | first contact with the shape Block 7 lives on |

The checker runs 5 cases each and names the first input you got wrong. I've verified it catches the
classic wrong version of all seven non-trivial ones — a green result means something:

| the bug | caught by |
|---|---|
| `invert` recurses but never swaps | `[4,2,7,1,3,6,9]` unchanged |
| `is_same` compares values, ignores structure | `[1,2]` vs `[1,null,2]` → True |
| `is_symmetric` compares same-side children | `[1,2,2,3,4,4,3]` → False |
| `min_depth` uses plain `1+min(l,r)` | `[2,null,3,null,4,null,5,null,6]` → 1, want 5 |
| `has_path_sum` uses the `None` base case | `[]`, target 0 → True |
| `is_balanced` returns a bare bool | `[1,2,2,3,3,null,null,4,4]` → True |
| `diameter` assumes the path crosses the root | `[1,null,2,3,4,5,null,null,6]` → 3, want 4 |

**Exit criterion:** 8/8, **and** you can say — without prompting — *"a bool isn't composable; balance
at me is a claim about my children's heights."* That sentence is the block.
