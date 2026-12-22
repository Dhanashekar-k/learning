# Block 7 — The frequency-ranked seven

**120 min. The highest-value block of the day.** All seven already have notes on your Mac; I audited
every one before writing this.

**Backlog:** 43 functions outstanding across block0–block6.

---

# Part 0 — The audit, and a correction I have to make first

I extracted all **25 Python blocks** from your seven notes, executed each one, and ran every entry
point against a hand-built battery **plus 1,500 random trees each** (differential against my own
verified reference).

**Result: every real solution in all seven notes is correct.** 23 of 24 entry points passed; the one
"failure" is a deliberate 8-line fragment showing an alternative formulation, not a solution.

| note | LC | entry points | battery | 1,500 random trees |
|---|---|---|---|---|
| `048_lowest_common_ancestor…` | 236 | 3 | 5/5 each | **0 mismatches** |
| `060_house_robber_iii` | 337 | 4 | 6/6 each | **0 mismatches** |
| `071_diameter_of_binary_tree` | 543 | 4 | 6/6 each | **0 mismatches** |
| `116_binary_tree_maximum_path_sum` | 124 | 3 | 7/7 each | **1 gap — see below** |
| `139_path_sum_iii` | 437 | 3 | 7/7 each | **0 mismatches** |
| `143_maximum_width_of_binary_tree` | 662 | 3 | 6/6 each | **0 mismatches** |
| `157_binary_search_tree_to_greater_sum_tree` | 1038 | 3 | 4/4 each | **0 mismatches** |

## The correction

Two of my first-pass "failures" were **my** errors, not the notes'. I put `5` in my battery for LC
543 on `[1,2,3,4,5,null,null,6,7]` and `12` for LC 437 on `([1,-1,-1,1,1,1,1], 0)` — **I made both
numbers up rather than computing them.** The notes said 4 and 6.

I then computed both two independent ways:

| case | notes said | my battery said | accumulator impl | independent brute force |
|---|---|---|---|---|
| 543 `[1,2,3,4,5,null,null,6,7]` | 4 | ~~5~~ | **4** | **4** (BFS from every node) |
| 437 `[1,-1,-1,1,1,1,1]`, t=0 | 6 | ~~12~~ | **6** | **6** (all-starts DFS) |

**The notes were right both times.** This is exactly the failure I've been telling you to guard
against all day — an unverified expected value looks like a bug in correct code. It's worth seeing me
do it, because you will do it under time pressure on Wednesday.

## The one real gap

**`116` block [0]** — the brute-force `maxPathSum` — crashes on the empty tree:

```python
def collect(node):
    neighbours.setdefault(node, [])
    for child in (node.left, node.right):     # AttributeError when node is None
        ...
collect(root)                                 # called unguarded
```

**LC 124's constraint is `[1, 3·10⁴]` nodes, so the judge never passes `None`.** It's a robustness
gap, not a wrong answer — one `if not root: return 0` fixes it. Nothing else in 340 KB of notes
failed.

## The complexity claims

I checked every unusual complexity expression across all seven. **They are all correct, and several
are sharper than what you'd find in a published editorial:**

- **`139` (437)** derives the brute force as `Σ_v (depth(v)+1)` — giving O(n log n) balanced and
  O(n²) skewed — rather than hand-waving "O(n·h)". It claims 500,500 visits and **137 ms** on a
  1000-node chain. I measured **500,500 visits and 150 ms**. Correct within noise.
- **`143` (662)** gives the bigint word-count analysis: without re-basing, "an index at depth `d`
  needs `d` bits and each multiply costs O(d/64) words, so the total degrades to O(n·D/64) — still
  fine at n = 3000, but no longer strictly linear." **This is exactly what I measured independently
  in Block 6** (1.3× at depth 3,000, 4.4× at 40,000) — and it is *more* careful than the folklore I
  went in expecting to correct. It also says plainly that keeping the raw index "is still *correct*,
  it just abandons the normalisation." That is right, and most sources get it wrong.
- **`143`** also claims that after re-basing, the transient child index still needs 64 bits.
  Verified: the widest allowed level is 2³¹−1, so the largest re-based index is 2³¹−2, and its right
  child is `2(2³¹−2)+1 = 4,294,967,293` — **above int32**. Sharp and correct.
- **`143`** claims a V-shape with 30-deep chains both ways is "61 nodes, answer 2³⁰". Verified
  exactly: **61 nodes, width 1,073,741,824 = 2³⁰**, and it fits in int32.
- **`048`** (binary lifting O(n log n)/O(log n), Euler tour + sparse table O(n log n)/O(1)),
  **`071`** (general-graph diameter O(V·E)), **`116`** (HLD / link-cut O(log n)–O(log² n) dynamic) —
  all correct.

**Verdict: use these notes.** They are better than most published solutions. What follows is the
teaching, not a replacement.

---

# Part 1 — LC 543 and LC 124 are one algorithm ★★

**Do not learn these separately.** 124 is 543 with three lines changed, and the changes are forced by
two ideas.

## Side by side

```python
def diameterOfBinaryTree(root):              def maxPathSum(root):
    best = 0                                     best = float('-inf')          # ①
    def gain(node):                              def gain(node):
        nonlocal best                                nonlocal best
        if not node: return 0                        if not node: return 0
        l = gain(node.left)                          l = max(0, gain(node.left))    # ②
        r = gain(node.right)                         r = max(0, gain(node.right))   # ②
        best = max(best, l + r)                      best = max(best, node.val + l + r)   # ③
        return 1 + max(l, r)                         return node.val + max(l, r)          # ③
    gain(root)                                   gain(root)
    return best                                  return best
```

**The shared skeleton is Block 1's accumulator, unchanged:** `gain` returns the best **one-sided**
value (a path starting here and going only down), and `best` records the best **bent** path — the one
whose highest point is this node. Every path has exactly one highest point, so every path is
considered exactly once.

## The three changes, and why each is forced

**③ — count edges → sum values.** 543 measures a path in edges, so each level adds `1`. 124 measures
it in node values, so each level adds `node.val`. That single substitution is the whole problem
change. Everything else follows from it.

**② — clamp at zero.** Once you're summing values, a **negative arm is worth discarding**: taking it
strictly reduces the total. `max(0, …)` means "use this side, or use nothing." In 543 you never
discard an arm, because more edges is always more path — there is nothing to clamp.

**① — the seed.** In 543 a single node has diameter 0 and 0 is achievable, so `best = 0` is correct.
In 124 every value can be negative — `[-3]` has answer `-3` — so seeding at 0 would return 0 on a
tree that contains no non-negative path. **`best = 0` on 124 is the single most common wrong
answer.** Seed with `-inf`; it's Block 1's identity-element rule again.

## Say this out loud in the room

> *"The quantity I want isn't composable — I can't build the best bent path from my children's best
> bent paths, because theirs both turn downward and can't be joined. The composable quantity is the
> best **downward** path. So I return that and record the bent answer as it goes by."*

Then, converting to 124: *"Same shape. Two changes: I'm summing values instead of counting edges, and
because values can be negative I clamp each arm at zero — a negative arm is worth dropping."*

## Verified

| LC 543 | | LC 124 | |
|---|---|---|---|
| `[1,2,3,4,5]` | 3 | `[1,2,3]` | 6 |
| `[1,2]` | 1 | `[-10,9,20,null,null,15,7]` | 42 |
| `[1]` | 0 | `[-3]` | **−3** ← kills `best = 0` |
| `[1,null,2,3,4,5,null,null,6]` | **4** ← kills "through the root" | `[-2,-1]` | **−1** ← kills `best = 0` |
| `[1,2,3,4,5,null,null,6,7]` | 4 | `[2,-1,-1,9,null,null,9]` | **18** ← a negative node worth crossing |
| | | `[5,-1,3]` | **8** ← one arm helps, one hurts |
| | | `[0,-1,0]` | **0** ← zeros and ties |

**LC 687 (Longest Univalue Path) is the third member.** Same skeleton; the arm is usable only if the
child's value equals yours:

```python
l = l + 1 if node.left and node.left.val == node.val else 0
```

Verified: `[5,4,5,1,1,null,5]` → 2, `[1,4,5,4,4,null,5]` → 2.

## Your three-minute drill

Write 543 cold. Then convert it to 124 **without retyping** — change `best`'s seed, wrap both `gain`
calls in `max(0, …)`, and swap the two `1`s for `node.val`. **That is the exit test.**

---

# Part 2 — LC 236, LCA

Block 6, idiom 11. The contract is the unusual part:

> `lca(node)` returns the **LCA if both targets are in this subtree**; otherwise **whichever single
> target it found**; otherwise `None`.

```python
def lowestCommonAncestor(root, p, q):
    if not root or root is p or root is q:
        return root
    l = lowestCommonAncestor(root.left,  p, q)
    r = lowestCommonAncestor(root.right, p, q)
    if l and r: return root          # they split HERE
    return l or r                    # both on one side, or neither
```

**O(n) time, O(h) space.** Three cases and you should be able to name all three:

1. **They split.** Both recursive calls return non-`None` ⇒ this node is the deepest node with both
   below it ⇒ it's the LCA.
2. **Both on one side.** That side already returned the LCA; passing it up unchanged is correct.
3. **One is an ancestor of the other.** The ancestor returns itself the moment it's reached and the
   descendant is never searched for. **This is the case people get wrong** — verified,
   `[3,5,1,6,2,0,8,null,null,7,4]` with p=5, q=4 → **5**.

**Use `is`, not `==`.** LeetCode passes node references; the judge compares by identity. Block 0 Q10.

**The assumption to state:** this returns garbage if a target is absent — it will happily return the
other one. LC 236 guarantees both exist. Say so; the fix is a found-flag pair.

**Your note's follow-up section is right and worth reading:** for many queries on one tree, binary
lifting gives O(n log n) build and O(log n) per query; Euler tour + sparse table gives O(n log n)
build and O(1) per query.

---

# Part 3 — LC 662, Maximum Width

Block 6, idioms 4 and 5. Width counts the null gaps *between* the ends, so you need **positions**.

```python
def widthOfBinaryTree(root):
    if not root: return 0
    best, q = 0, deque([(root, 0)])
    while q:
        first = q[0][1]
        last = first
        for _ in range(len(q)):
            node, i = q.popleft()
            i -= first                                # re-base this level to 0
            last = i
            if node.left:  q.append((node.left,  2*i))
            if node.right: q.append((node.right, 2*i + 1))
        best = max(best, last + 1)
    return best
```

**O(n) time, O(w) space.** Two things to say:

- **Never enqueue `None` children.** Push placeholders "to keep the arithmetic simple" and you've
  re-implemented the exponential brute force — your note calls this out and is right: it's
  **O(2^D)**, so `2^3000` work for a 3000-node chain whose answer is 1.
- **Re-basing is deliberate, not a correctness fix.** Block 6 measured this: raw indices give the
  same answer under int32 and int64 wraparound, because the answer is a *difference*. What re-basing
  buys is small integers. Your note already says this correctly.

**The example worth remembering:** root with a 30-deep left chain and a 30-deep right chain — 61
nodes, answer **2³⁰**. Verified. Tiny tree, billion-wide answer, and it's why the problem guarantees
the answer fits in int32.

---

# Part 4 — LC 1038, BST to Greater Sum Tree

Block 4, fact 1, run backwards. **Reverse in-order (right, node, left) visits a BST in descending
order**, so a running total accumulates exactly the sum of everything greater.

```python
def bstToGst(root):
    running = 0
    def go(node):
        nonlocal running
        if not node: return
        go(node.right)          # everything LARGER, first
        running += node.val
        node.val = running      # overwrite in place
        go(node.left)
    go(root)
    return root
```

**O(n) time, O(h) space.** It is `show()` from Block 0 with two lines of state — the same
right-node-left order.

**The order of the two middle lines matters.** `running += node.val` **then** `node.val = running`
gives "sum of all keys ≥ mine", which is what LC 1038 asks. Swapping them gives "strictly greater".
The maximum node is the discriminator: it should keep its own value (`[0,null,1]` → `[1,null,1]`).

**LC 538 is the identical problem** under a different name. Recognize it and say so.

---

# Part 5 — LC 437, Path Sum III

Block 6, idiom 9 — the one to actually understand. It is `04-hashing-prefix-sums.md` pattern 4 (LC
560) run along a root-to-node path, plus **one** tree-specific line.

```python
def pathSum(root, targetSum):
    seen = defaultdict(int)
    seen[0] = 1                              # same seed as LC 560
    count = 0
    def go(node, running):
        nonlocal count
        if not node: return
        running += node.val
        count += seen[running - targetSum]   # count BEFORE inserting
        seen[running] += 1
        go(node.left, running)
        go(node.right, running)
        seen[running] -= 1                   # <-- UNDO. The tree-only line.
    go(root, 0)
    return count
```

**O(n) time, O(h) space.** The undo keeps `seen` equal to the prefixes on the **current path** and
nothing else; without it a node matches a sibling branch's prefix. Minimal counterexample, found by
exhaustive search over all trees ≤ 4 nodes: **`[-1,-1,-1]`, target 0 → correct 0, no-undo returns 1.**

**The narration that earns the points.** Give the brute force first, then derive:

> *"Brute force is: from every node, walk down accumulating. That's `Σ_v (depth(v)+1)` — O(n log n)
> on a balanced tree, O(n²) on a chain. The inner walk keeps re-summing prefixes that differ by one
> term, and 'does some ancestor's prefix equal `running − target`' is a lookup, not a scan."*

Measured: on a chain of 2,000, brute force is **616 ms**, this is **1.58 ms** — 389×.

---

# Part 6 — LC 337, House Robber III

Block 6, idiom 3. The contract test fails for a single number: children hand you their best totals,
but you can't use them without knowing whether their best involved robbing *them*. So return both.

```python
def rob(root):
    def go(node):                              # -> (best if we ROB node, best if we SKIP node)
        if not node: return (0, 0)
        lr, ls = go(node.left)
        rr, rs = go(node.right)
        return (node.val + ls + rs,            # rob me  => must SKIP both children
                max(lr, ls) + max(rr, rs))     # skip me => children choose freely
    return max(go(root))
```

**O(n) time, O(h) space.** The asymmetry is the algorithm: robbing me *forces* the children's skip
value; skipping me *frees* them to take their max.

**This is array House Robber (topic 9) on a different graph** — `dp[i-1]`/`dp[i-2]` becomes "the two
children's two states." Say that; recognizing tree DP as array DP is the point.

**The bug: "rob alternate levels."** The constraint is about parent–child links, not depth parity.
Measured on `[4,1,null,2,null,3]`: alternate-levels gives **6**, correct is **7**.

---

# Part 7 — What to actually do with the notes

They're correct, so read them for the parts this document doesn't cover:

| note | read it for |
|---|---|
| `071` (543) | §4 "What Should I Notice" — the *unique highest node* argument, stated better than I did |
| `116` (124) | §13 edge cases — 11 of them, including `[0,-1,0]` and `[2,-1,-1,9,null,null,9]` |
| `048` (236) | §20 follow-ups — binary lifting and Euler tour, for "now answer 10⁶ queries" |
| `143` (662) | the O(2^D) brute-force analysis, and the int32-transient argument |
| `157` (1038) | §13 — the max node keeping its own value |
| `139` (437) | the `Σ_v (depth(v)+1)` derivation; the Fenwick-tree follow-up for "at most targetSum" |
| `060` (337) | the memoised version, as the bridge from brute force to the tuple contract |

**One edit to make:** add `if not root: return 0` to the brute force in `116`.

---

# Exit criterion

1. **Write LC 543 cold. Convert it to LC 124 in under three minutes**, out loud, naming the three
   changes and why each is forced.
2. State the LCA contract's three cases without looking.
3. Explain 437's `seen[running] -= 1` in your own words.

---

**Next: Block 8 — the exit test and cold drill.** That one cannot be read; it has to be written.
