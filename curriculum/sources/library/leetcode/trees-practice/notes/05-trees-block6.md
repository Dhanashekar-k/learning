# Block 6 — Tricks and patterns

**90 min.** Twelve reusable idioms: the mechanism, the **tell** in the problem statement, and the bug
that kills it. This is the block that converts an unseen tree problem into one you've already solved.

Everything below was executed before it was written down — including one piece of widely-repeated
folklore that **did not survive testing**. See idiom 5.

**File:** `~/Desktop/leetcode/block6.py` (7 stubs).
**Backlog:** 36 + 7 = **43 functions outstanding.**

---

## The twelve, at a glance

| # | Idiom | The tell in the statement | Problems |
|---|---|---|---|
| 1 | `nonlocal` accumulator | "path that may **bend** at a node" | 543, 124, 687, 1372 |
| 2 | Poison return value | a bool that needs a measurement | 110, 1361 |
| 3 | **Tuple contract** — a pair of states | "cannot use two **adjacent**" | 337, 968 |
| 4 | **`(node, extra)` in the queue** | position / depth / parent needed per node | 662, 993, 116 |
| 5 | **Index encoding** `2i`, `2i+1` | "width", "positions on a level" | 662 |
| 6 | Reverse in-order | "greater", "larger than or equal" | 1038, 538 |
| 7 | **Parent map + BFS** | "distance K", "all nodes within", "burn the tree" | 863, 742 |
| 8 | **Serialize as a subtree key** | "duplicate subtrees", "is X a subtree of Y" | 652, 572 |
| 9 | **Prefix sum along the path** ★ | "how many paths sum to k, any start" | 437 |
| 10 | **Backtracking paths** | "return **all** root-to-leaf paths" | 113, 257, 988 |
| 11 | **Return the node** | "lowest common ancestor" | 236, 1650 |
| 12 | Morris traversal | O(1) space asked for explicitly | 94 follow-up |

**1, 2 and 6 you already have** — Blocks 1 and 4. The rest are new.

---

# Idiom 3 — the tuple contract

**When one bool or one number isn't enough, return a pair of *states*.** This is Block 1's "widen the
return", but where the second field isn't a measurement — it's *the answer under a different
assumption*.

**LC 337, House Robber III.** You can't rob a node and its parent. The contract test fails for a
single number: children hand me their best totals, but I can't use them, because I don't know
whether their best involved robbing *them*. So return **both**:

```python
def rob(root):
    def go(node):                                  # -> (best if we ROB node, best if we SKIP node)
        if not node: return (0, 0)
        lr, ls = go(node.left)
        rr, rs = go(node.right)
        return (node.val + ls + rs,                # rob me  => must SKIP both children
                max(lr, ls) + max(rr, rs))         # skip me => children choose freely
    return max(go(root))
```

**The asymmetry is the whole algorithm:** robbing me *forces* the children's skip value; skipping me
*frees* them to take their max. **O(n) time, O(h) space.**

**The bug: "just rob alternate levels."** It's the obvious greedy and it's wrong — the constraint is
about parent–child links, not depth parity. Measured on `[4,1,null,2,null,3]` (a chain 4→1→2→3):
alternate-levels gives **6** (4+2), correct is **7** (4+3).

This is the same shape as topic 9's House Robber on an array, with `dp[i-1]`/`dp[i-2]` replaced by
"the two children's two states." **Say that** — recognizing tree DP as array DP on a different graph
is the point.

---

# Idiom 4 — carry state in the queue

BFS gives you levels; sometimes you need something *per node* that the queue must carry. Push tuples.

```python
q = deque([(root, 0)])                      # (node, whatever you need)
while q:
    for _ in range(len(q)):
        node, extra = q.popleft()
        if node.left:  q.append((node.left,  f(extra)))
```

**LC 993, Cousins** — same depth, **different parents**. So carry both:

```python
q = deque([(root, None, 0)])                # (node, parent, depth)
```

Then `dx == dy and px is not py`. Note **`is not`**, not `!=` — Block 0 Q10 again, and here it's
load-bearing because two distinct parents can hold equal values.

**LC 116** carries nothing extra, but is worth knowing as the O(1)-space follow-up: on a *perfect*
tree you can wire the `next` pointers of level d+1 while standing on level d, using the `next`
pointers you already built. No queue at all.

---

# Idiom 5 — index encoding, and a piece of folklore that fails

**LC 662, Maximum Width.** Width counts the null gaps *between* the two end nodes, so you need
positions, not counts. Give the root index 0 and use the heap rule: a node at `i` has children at
`2i` and `2i+1`. Then a level's width is `last − first + 1`.

```python
def width(root):
    if not root: return 0
    best, q = 0, deque([(root, 0)])
    while q:
        first = q[0][1]
        last = first
        for _ in range(len(q)):
            node, i = q.popleft()
            i -= first                              # normalize this level to start at 0
            last = i
            if node.left:  q.append((node.left,  2*i))
            if node.right: q.append((node.right, 2*i + 1))
        best = max(best, last + 1)
    return best
```

## The overflow question, tested rather than repeated

The standard advice is *"normalize each level or the index overflows."* **I tested it and it is
mostly wrong.**

| tree | Python normalized | Python raw | int64 normalized | int64 raw | int32 raw |
|---|---|---|---|---|---|
| chain d=62, then a fan | 4 | 4 | 4 | 4 | 4 |
| chain d=64, then a fan | 4 | 4 | 4 | 4 | 4 |
| chain d=500, then a fan | 4 | 4 | 4 | 4 | 4 |
| chain d=2000, then a fan | 4 | 4 | 4 | 4 | 4 |

And over **4,000 random trees** in Python: **0 disagreements** between normalized and raw.

**Why the folklore fails.** The answer is a *difference*, and differences survive wraparound:
`(a − b) mod 2ᵏ` is the true difference whenever the true difference fits in k bits. LC 662
**guarantees the answer fits in a signed 32-bit int**, so the gap always fits — even when the raw
indices themselves have wrapped to garbage.

**What normalization actually buys, in Python: speed.** Raw indices are ~2^depth, and bigint
arithmetic costs scale with bit length. Measured:

| depth | normalized | raw | ratio |
|---|---|---|---|
| 3,000 | 1.6 ms | 2.2 ms | 1.3× |
| 10,000 | 5.5 ms | 10.6 ms | 1.9× |
| 20,000 | 10.4 ms | 29.8 ms | 2.9× |
| 40,000 | 21.5 ms | 94.9 ms | 4.4× |

At LC 662's constraint of n ≤ 3,000 that's 1.6 ms versus 2.2 ms — irrelevant.

**So what do you say in the room?** Normalize — it costs one line and it is defensive. But say *why*
honestly: *"In Python ints are unbounded so this can't overflow; I normalize per level so the indices
stay small, which matters for portability to Java or C++ and keeps the bigint arithmetic cheap. And
note the answer is a difference, so it would survive wraparound anyway."* That is a far better answer
than reciting "otherwise it overflows," and it's true.

**One real caveat:** C++ signed overflow is *undefined behaviour*, not wraparound, so there raw
indices genuinely are unsafe. Java and Python are fine.

---

# Idiom 7 — parent map: turn the tree into a graph on purpose

**LC 863, All Nodes Distance K.** Distance k in *any* direction — up as well as down. Child pointers
only go down, so the tree can't answer this. **Give every node a parent pointer and run a graph BFS.**

```python
def distance_k(root, target_val, k):
    parent = {}
    def wire(node, par):
        if not node: return
        parent[node] = par
        wire(node.left, node); wire(node.right, node)
    wire(root, None)

    target = ...                                    # find the node holding target_val
    seen, q, d = {target}, deque([target]), 0
    while q and d < k:
        for _ in range(len(q)):
            n = q.popleft()
            for nxt in (n.left, n.right, parent[n]):     # THREE neighbours now
                if nxt and nxt not in seen:
                    seen.add(nxt); q.append(nxt)
        d += 1
    return sorted(n.val for n in q)
```

**The `seen` set is now mandatory.** Block 0 Q5: a tree DFS needs no visited set *because child
pointers only go down*. The moment you add parent edges you have an undirected graph and you will
bounce child→parent→child forever without it. This idiom is the bridge to Monday.

**The bug: only walking down.** Measured on `[3,5,1,6,2,0,8,null,null,7,4]`, target 5, k=2 — walking
only downward gives `[4,7]`; the answer is `[1,4,7]`. The node `1` is *up* through the root and back
down, which is exactly the direction a tree traversal can't go.

**Same idiom:** LC 742 (nearest leaf), LC 2385 (time to infect), LC 1367. Any phrasing with
"distance", "spread", "infect", "burn" is telling you the edges are undirected.

---

# Idiom 8 — serialize a subtree, use the string as a key

Block 5 built an encoding to *reconstruct* a tree. Here you use the same encoding as an **identity**:
two subtrees are identical iff their serializations match.

**LC 652, Duplicate Subtrees:**

```python
def find_duplicate_subtrees(root):
    seen, out = defaultdict(int), []
    def go(node):
        if not node: return '#'
        key = f"{node.val},{go(node.left)},{go(node.right)}"
        seen[key] += 1
        if seen[key] == 2: out.append(node)          # report on the SECOND sighting only
        return key
    go(root)
    return out
```

`seen[key] == 2` rather than `>= 2` — otherwise a subtree appearing four times gets reported three
times.

**LC 572, Subtree of Another Tree** — serialize both and ask for substring containment:

```python
def is_subtree(root, sub):
    def ser(n):
        if not n: return '#'
        return f"^{n.val},{ser(n.left)},{ser(n.right)}"
    return ser(sub) in ser(root)
```

**The bug: a key without delimiters.** Concatenating raw values makes `12` and `1,2` the same string.
Measured: with no null markers or separators, `is_subtree([1,2], [12])` returns **True**. The `^`
prefix and the null `#` are what make the encoding a *canonical form* — the same requirement as LC
49's anagram key in `04-hashing-prefix-sums.md`, pattern 2.

**Complexity honesty:** the string keys are O(n) each, so this is O(n²) in the worst case, not O(n).
Say so, and mention hashing the key to a tuple id (`(val, left_id, right_id)`) as the O(n) fix.

---

# Idiom 9 — prefix sums along the path ★

**This is the one to actually understand. LC 437 is LC 560 from your hashing notes, run along a
root-to-node path instead of an array.**

*"How many downward paths sum to `targetSum`? A path can start and end at any node."*

**The bridge.** Let `run(v)` = sum from the root down to `v`. For any ancestor `a` of `v`, the path
`a→v` (excluding `a`) sums to `run(v) − run(a)`. So *"is there an ancestor making this path equal
target"* becomes *"have I seen the prefix `run(v) − target` on the way down?"* — a lookup, exactly as
in LC 560.

```python
def path_sum_iii(root, target):
    seen = defaultdict(int)
    seen[0] = 1                              # the empty prefix — same seed as LC 560
    count = 0
    def go(node, running):
        nonlocal count
        if not node: return
        running += node.val
        count += seen[running - target]      # COUNT before inserting
        seen[running] += 1
        go(node.left, running)
        go(node.right, running)
        seen[running] -= 1                   # <-- UNDO. The only tree-specific line.
    go(root, 0)
    return count
```

**Three lines carry over unchanged from LC 560:** `seen[0] = 1`, count-before-insert, and the map
holding *counts* rather than indices. If any of those is unfamiliar, reread
`04-hashing-prefix-sums.md` pattern 4 — it's the same argument.

## Why the undo is necessary

`seen` must contain the prefixes on **the current root-to-node path**, and nothing else. When you
return from a subtree, its prefixes are no longer ancestors of anything you're about to visit — they
belong to a *sibling* branch. Leave them in and a node will match a prefix that isn't above it.

**Minimal counterexample, found by exhaustive search over all trees of ≤ 4 nodes:**

```
      -1          target 0.  No downward path sums to 0.   Correct: 0
     /  \         Without the undo:                        Returns 1
   -1    -1
```

Trace: at the left child, `running = −2`, so `seen[−2] = 1`. Returning without undoing leaves it
there. At the right child, `running = −2` again and `seen[−2 − 0] = 1` — **it matches the left
child's prefix, which is not one of its ancestors.**

## Why it's worth it

Brute force is "for every node, walk its whole subtree accumulating" — **O(n·h)**, which is O(n²) on
a chain. Measured against the prefix map:

| shape | n | brute | prefix | ratio |
|---|---|---|---|---|
| perfect h=10 | 2,047 | 4.3 ms | 1.36 ms | 3× |
| perfect h=14 | 32,767 | 83.4 ms | 23.2 ms | 4× |
| **chain of 2,000** | 2,000 | **616 ms** | **1.58 ms** | **389×** |

The brute force is a fine first answer — say it, say it's O(n·h), then say *"but the inner walk is
recomputing sums that differ by one term, and that's a lookup"* and derive this. **That's the
narration they're grading.**

---

# Idiom 10 — backtracking paths

*"Return **all** root-to-leaf paths"* means enumeration, not optimization. Choose / recurse /
un-choose:

```python
def all_paths(root):
    out, path = [], []
    def go(node):
        if not node: return
        path.append(str(node.val))                       # CHOOSE
        if not node.left and not node.right:
            out.append("->".join(path))                  # record AT THE LEAF
        go(node.left); go(node.right)
        path.pop()                                       # UN-CHOOSE
    go(root)
    return out
```

**Two bugs, both measured on `[1,2,3,null,5]` (correct: `['1->2->5', '1->3']`):**

| bug | result |
|---|---|
| forget `path.pop()` | `['1->2->5', '1->2->5->3']` — the path keeps growing |
| `out.append(path)` instead of a copy (in LC 113, which returns lists) | `[[], []]` — every entry **aliases** the same list, which is empty by the end |

For LC 113 you must copy: `out.append(path[:])`. **Copy at the leaf, never at every node** — copying
per node makes it O(n·h) instead of O(#paths · h).

Note this is Block 1's "undo on the way back up" and idiom 9's `seen[running] -= 1` — **the same
move**. Anything that maintains "state for the current path" needs a matching un-do.

---

# Idiom 11 — return the node, not a bool

**LC 236, LCA of a binary tree.** The contract is unusual and worth stating precisely:

> `lca(node)` returns **the LCA if both targets are in this subtree**, otherwise **whichever single
> target it found**, otherwise `None`.

```python
def lca(root, p, q):
    if not root or root is p or root is q:
        return root                              # found one (or ran out)
    l, r = lca(root.left, p, q), lca(root.right, p, q)
    if l and r: return root                      # they split HERE -> I am the LCA
    return l or r                                # both below one side, or neither
```

**Why it's correct.** If both targets are found in different subtrees, the current node is the
deepest node with both below it. If both are on one side, that side's return value is already the
answer and passes straight up. If one target is an ancestor of the other, the ancestor is returned
the moment it's reached and the deeper one is never searched for — which is the right answer.

**Why a bool fails.** `has(p) and has(q)` tells you *whether* both are present but not *where the
deepest such node is* — you'd have to re-run it at every node, giving O(n²). The node-valued return
carries the location for free. Measured: the bool version on `[3,5,1,...]` returns `True`, which
isn't an answer.

**Use `is`, not `==`** — Block 0 Q10. LeetCode passes actual node references, and the judge compares
by identity.

**Assumption to state:** this returns garbage if one target is absent. LC 236 guarantees both exist;
say so, and mention the fix (a found-flag pair) if asked.

---

# Idiom 12 — Morris traversal

In-order in **O(1) space** by temporarily threading `right` pointers back to the in-order successor,
then un-threading them.

```python
def morris_inorder(root):
    out, cur = [], root
    while cur:
        if not cur.left:
            out.append(cur.val); cur = cur.right
        else:
            pred = cur.left
            while pred.right and pred.right is not cur: pred = pred.right
            if not pred.right:
                pred.right = cur                 # thread
                cur = cur.left
            else:
                pred.right = None                # UN-thread — restores the tree
                out.append(cur.val); cur = cur.right
    return out
```

Verified on 6 trees: correct in-order **and** the tree is byte-identical afterwards.

**Know it exists; don't spend time on it today.** It is the answer to an explicit "can you do O(1)
space?" and nothing else. It mutates the tree mid-traversal, which makes it thread-unsafe and a bad
default. It has not been the difference between an offer and no offer at L4.

---

# Traps

| LC | Bug | Counterexample | Result |
|---|---|---|---|
| 337 | rob alternate levels | `[4,1,null,2,null,3]` | 6, want 7 |
| 437 | no `seen[run] -= 1` on the way up | `[-1,-1,-1]`, target 0 | 1, want 0 |
| 437 | brute force at scale | chain of 2,000 | 616 ms vs 1.58 ms |
| 662 | claim raw indices overflow the answer | any | they don't — the answer is a difference |
| 863 | only walk downward | `[3,5,1,6,2,0,8,null,null,7,4]`, t=5, k=2 | `[4,7]`, want `[1,4,7]` |
| 863 | no `seen` set after adding parents | any | infinite bounce child→parent→child |
| 652 | `seen[key] >= 2` | a subtree appearing 4× | reported 3 times |
| 572 | key with no delimiters | `[1,2]` vs `[12]` | `True`, want `False` |
| 257 | forget `path.pop()` | `[1,2,3,null,5]` | `['1->2->5','1->2->5->3']` |
| 113 | `out.append(path)` not `path[:]` | any | every entry aliases one list |
| 236 | bool contract | any | tells you *whether*, not *where* |
| 993 | `!=` instead of `is not` for parents | equal values, different parents | wrong |

---

# Your problems · 50 min

```
cd ~/Desktop/leetcode && python3 block6.py
```

| # | LC | Function | Idiom |
|---|---|---|---|
| 1 | 337 | `rob` | tuple contract |
| 2 | 662 | `width` | index encoding |
| 3 | **437** | `path_sum_iii` | **prefix sums on a path** |
| 4 | 863 | `distance_k` | parent map |
| 5 | 236 | `lca` | return the node |
| 6 | 257 | `all_paths` | backtracking |
| 7 | 572 | `is_subtree` | serialize as key |

Verified the checker catches five classic bugs:

| bug | caught by |
|---|---|
| rob alternate levels | `[4,1,null,2,null,3]` → 6, want 7 |
| 437 missing the undo | `[-1,-1,-1]` target 0 → 1, want 0 |
| 863 walks only downward | → `[4,7]`, want `[1,4,7]` |
| 257 forgets `path.pop()` | → `['1->2->5','1->2->5->3']` |
| 572 key with no delimiters | `[1,2]` contains `[12]` → True |

**Exit criterion:** name the idiom for 10 of 12 unseen statements in under 10 seconds each, and
explain idiom 9's decrement in your own words.

---

**Next: Block 7 — the frequency-ranked seven**, all of which have notes already on your Mac. 543 → 124
taught as a single diff, and I critique each note against what we've built.
