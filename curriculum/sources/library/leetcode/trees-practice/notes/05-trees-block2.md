# Block 2 — Traversals, recursive and iterative

**75 min.** Condensed format — you're reading rather than typing, so this keeps the counterexamples
and the measured numbers and drops the hand-holding. Everything below was executed before it was
written down.

**File:** `~/Desktop/leetcode/block2.py` (4 stubs, self-grading).
**Backlog:** block0 (6), block1 (8), block2 (4) = **18 functions outstanding.**

---

## The one thing to take away

**Preorder, inorder and postorder are one traversal read at three moments — not three traversals.**
Block 1 established the mapping; here it is as a working rule:

| position | you know | so this is | shape |
|---|---|---|---|
| **pre** | everything on the path from the root, nothing below | top-down | pass state down |
| **in** | (BST) every smaller key is already emitted | sorted order | order statistics |
| **post** | both children's complete answers, nothing above | bottom-up | compose children |

```python
def traverse(node, out, order):
    if not node: return
    if order == 'pre':  out.append(node.val)     # BEFORE descending
    traverse(node.left, out, order)
    if order == 'in':   out.append(node.val)     # BETWEEN the children
    traverse(node.right, out, order)
    if order == 'post': out.append(node.val)     # AFTER both
```

On `[1,2,3,4,5,null,6]`: pre `[1,2,4,5,3,6]` · in `[4,2,5,1,3,6]` · post `[4,5,2,6,3,1]`.

---

# 1. Iterative in-order — the one to own

**Invariant.** The stack holds exactly the ancestors of `cur` whose **left subtrees are fully
explored but which have not yet been emitted**. Popping therefore emits in in-order, and the stack
never exceeds `h`.

```python
def inorder_iter(root):
    out, stack, cur = [], [], root
    while cur or stack:              # "more to push"  OR  "more to pop"
        while cur:
            stack.append(cur)
            cur = cur.left           # dive to the leftmost
        cur = stack.pop()
        out.append(cur.val)          # <-- the visit
        cur = cur.right              # now do the right subtree
    return out
```

**O(n) time** — each node pushed once, popped once. **O(h) space.**

## The loop condition, measured

Both disjuncts are load-bearing. `while cur` = "there is more to push"; `while stack` = "there is
more to pop"; the traversal ends only when neither holds.

| tree | correct | `while cur` only | `while stack` only |
|---|---|---|---|
| `[1,2]` | `[2,1]` | **`[2]`** — root dropped | **`[]`** |
| `[2,1,3]` | `[1,2,3]` | **`[1]`** | `[]` |
| `[1,2,3,4,5,null,6]` | `[4,2,5,1,3,6]` | **`[4]`** | `[]` |
| `[1,null,2]` | `[1,2]` | `[1,2]` ✓ | `[]` |

`while stack` never starts — the stack is empty at entry. `while cur` stops the instant it emits a
node with no right child, which is the *first* node emitted. **Note the last row:** on a
right-skewed tree the bug is invisible, because `cur` is never null until the end.

---

# 2. Iterative preorder

Different skeleton — preorder emits on the way *down*, so it never needs the "dive left first" phase.
Push the whole node, pop it, emit, push its children.

```python
def preorder_iter(root):
    if not root: return []
    out, stack = [], [root]
    while stack:
        node = stack.pop()
        out.append(node.val)
        if node.right: stack.append(node.right)   # RIGHT first...
        if node.left:  stack.append(node.left)    # ...so LEFT pops first
    return out
```

**The bug: pushing left first.** A stack reverses. Measured:

| tree | correct | push-left-first |
|---|---|---|
| `[1,2,3,4,5,null,6]` | `[1,2,4,5,3,6]` | `[1,3,6,2,5,4]` |
| `[1,2,3]` | `[1,2,3]` | `[1,3,2]` |
| `[5,3,8,1,4,7,9]` | `[5,3,1,4,8,7,9]` | `[5,8,9,7,3,4,1]` |

Plausible output, wrong order, no exception. It's a *mirrored* preorder.

---

# 3. Iterative postorder

**The trick:** postorder is `left, right, node`. Reverse it → `node, right, left`, which is a
preorder with the children swapped. So run the preorder loop pushing **left** first, then reverse.

```python
def postorder_iter(root):
    if not root: return []
    out, stack = [], [root]
    while stack:
        node = stack.pop()
        out.append(node.val)
        if node.left:  stack.append(node.left)    # left first => right emitted first
        if node.right: stack.append(node.right)
    return out[::-1]                              # node,right,left -> left,right,node
```

**Forgetting the `[::-1]` gives you exactly the push-left-first preorder bug above** — same wrong
output, `[1,3,6,2,5,4]`. The two bugs are indistinguishable from the output alone.

O(n) time; the stack is O(h) but the output list makes it O(n) overall.

The true single-pass version needs a `last` pointer to tell "arriving from above" from "returning
from my right child":

```python
def postorder_true(root):
    out, stack, last, cur = [], [], None, root
    while cur or stack:
        while cur:
            stack.append(cur); cur = cur.left
        peek = stack[-1]
        if peek.right and last is not peek.right:   # right subtree not done yet
            cur = peek.right
        else:
            out.append(peek.val); last = stack.pop()
    return out
```

Note `last is not peek.right` — **identity**, not `!=`. Block 0 Q10 again. Know this version exists;
write the reversed one unless asked for strict O(h) space.

---

# 4. LC 173 — BST Iterator, and the amortized argument

The in-order loop **cut in half**. The state between two `next()` calls *is* the stack.

```python
class BSTIterator:
    def __init__(self, root):
        self.stack = []
        self._push_left(root)

    def _push_left(self, node):
        while node:
            self.stack.append(node)
            node = node.left

    def hasNext(self):
        return bool(self.stack)

    def next(self):
        node = self.stack.pop()
        self._push_left(node.right)
        return node.val
```

**The claim: `next()` is amortized O(1), worst case O(h), space O(h).** Measured — total pushes
across a full drain, on four shapes:

| tree | n | height | total pushes | pushes per `next()` | worst single `next()` |
|---|---|---|---|---|---|
| perfect h=10 | 2,047 | 11 | **2,047** | **1.00** | 11 |
| perfect h=14 | 32,767 | 15 | **32,767** | **1.00** | 15 |
| left chain | 2,000 | 2,000 | **2,000** | **1.00** | 1 |
| BST from sorted | 2,000 | 2,000 | **2,000** | **1.00** | 2 |

**Total pushes equals n exactly, every time.** Each node is pushed once and popped once across the
whole traversal, so n calls do n pushes: average 1. A *single* call can cost up to `h` (32,767-node
tree, one `next()` costs 15) — that's the worst case, and both numbers are true at once.

Same potential argument as monotonic stacks (topic 7) and LC 125's skip loops
(`03-two-pointers.md`). **Say "amortized O(1) per call, O(h) worst case on one call, O(h) space."**
Saying just "O(1)" is an overclaim and this is the problem where they check.

**The wrong answer that produces correct output:** flatten the whole tree into a list in `__init__`,
then index it. Drains correctly, but it's **O(n) space**, which is the entire thing the problem is
asking about. The checker in `block2.py` fails it explicitly.

---

# 5. When iterative is required, not merely nice

Four cases. Outside them, write the recursion — it's shorter and you'll make fewer mistakes.

**① Depth exceeds the recursion limit.** Measured, at the default limit of 1000:

| left chain | recursive in-order | iterative |
|---|---|---|
| 900 nodes | 900 values | 900 values |
| 5,000 | **`RecursionError`** | 5,000 values |
| 30,000 | **`RecursionError`** | 30,000 values |

LC 94 caps at 100 nodes so it never bites there — but LC 98 and 230 allow 10⁴ and LC 124 allows
3·10⁴. (Our own `bst_from` blew up at n=2,000 building a sorted BST while I was measuring this.)

**② You must pause and resume** — LC 173, or any "design an iterator" follow-up.

**③ Genuine early termination.** LC 230, k-th smallest: stop at the k-th pop. Measured on a
1,023-node BST:

| k | nodes popped | % of tree |
|---|---|---|
| 1 | 1 | 0% |
| 5 | 5 | 0% |
| 50 | 50 | 5% |
| 500 | 500 | 49% |

**O(h + k), not O(n).** A recursion can return early too, but it still unwinds every frame it built;
showing the loop makes the claim visible.

**④ They ask.** Standard follow-up to LC 94 and 144. Have in-order cold; derive the other two from it
in the room.

---

# 6. Your problems · 45 min

```
cd ~/Desktop/leetcode && python3 block2.py
```

| # | LC | Function | The thing it teaches |
|---|---|---|---|
| 1 | 94 | `inorder_iter` | the template; `while cur or stack` |
| 2 | 144 | `preorder_iter` | push right first |
| 3 | 145 | `postorder_iter` | reversed preorder |
| 4 | 173 | `BSTIterator` | amortized O(1); **must be lazy** |

The checker runs 7 trees each and catches all four classic bugs — verified:

| bug | caught by |
|---|---|
| `while cur` instead of `while cur or stack` | `[1,2,3,4,5,null,6]` → `[4]` |
| preorder pushes left first | → `[1,3,6,2,5,4]` |
| postorder forgets `[::-1]` | → `[1,3,6,2,5,4]`, identical to the above |
| `BSTIterator` flattens in `__init__` | "stored 8191 nodes — that is a flatten, not O(h)" |

**Exit criterion:** iterative in-order from a blank editor in under 3 minutes, plus the sentence
*"total pushes equals n, so n calls cost n pushes — amortized O(1), worst case O(h) on one call."*

---

**Next: Block 3 — BFS and levels.** The `for _ in range(len(q))` boundary, why it's evaluated exactly
once, and the two bugs that produce plausible-looking wrong levels.
