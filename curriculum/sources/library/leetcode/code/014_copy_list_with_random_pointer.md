# Copy List with Random Pointer

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/copy-list-with-random-pointer
**Topics:** Hash Table, Linked List
**Main Pattern:** Hash Map keyed by object identity (original node → cloned node)
**CSV Position:** 14
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given the head of a singly linked list. Each node carries the usual `val` and `next`,
plus a third pointer `random` which may point at **any** node in the list — ahead, behind,
itself — or at `null`. Return the head of a **deep copy**: `n` brand-new nodes, same values,
same shape, where every `next` and every `random` points at a *copy* node, never at an original.

Details that actually matter:

- **Deep copy is a statement about object identity, not values.** A test that only compares
  `val` sequences would pass a shallow copy. The real requirement: walk the result, and none of
  the objects you touch may be objects from the input.
- **`random` can point forward.** This is the entire difficulty. If it only pointed backwards,
  one left-to-right pass would work, because every target would already exist when needed.
- **Values are not unique.** Example 3 is `[[3,null],[3,0],[3,null]]` — three nodes holding `3`.
  So "the node whose value is 3" is not well-defined, and nothing we key on can be `val`.
- **The list is only reachable from the head.** No array, no index, no back pointer. Without
  extra storage the only way to *name* a node is "k steps from the head", and computing `k`
  costs a walk.
- Constraints: `0 <= n <= 1000`, `-10^4 <= Node.val <= 10^4`, and `random` is either `null` or a
  node genuinely inside this list — so no dangling pointers to handle.
- `n = 0` is legal. The empty list must return `None`, not crash.

The `[val, random_index]` arrays in the examples are only LeetCode's serialization for the
judge. Your function receives a `Node`, not a list of pairs.

---

# 2. What Should I Say First in an Interview?

A natural order: restate it using the words "deep copy" and "object identity"; name what makes
it harder than copying a plain list (a `random` may reference a node that does not exist yet in
the copy); confirm the shape questions that change the code — can `random` be null, can it be
the node itself, are values unique, must the original survive intact; then name the naive
approach and its cost.

Something you could actually say:

> "The tricky part isn't `next` — copying a plain linked list is a one-pass walk. It's
> `random`. If I'm at node A and `A.random` points at node C further down, then when I create
> `A'` I can't fill in `A'.random` yet, because `C'` doesn't exist. So a single create-and-wire
> pass is impossible; I need some way to refer to 'the copy of C' before I've made it. The
> naive fix is *position*: find that C is at index 3 in the original, then walk 3 steps down the
> copy. That works, but each lookup is a full walk, so it's O(n²). Let me write that and then
> attack the lookup."

---

# 3. Clarifying Questions

- Can `random` be `null`? (Yes — Example 1's first node.)
- Can `random` point at the node itself, or backwards? (Yes to both.)
- Are node values unique? (No. This matters more than it sounds — see section 4.)
- Must the original list be left unchanged when I return, or may I temporarily mutate it? (This
  single answer decides whether the O(1)-space trick in section 21 is even legal.)
- Is `next` guaranteed acyclic? (Yes here; otherwise both my loops spin forever.)
- May I add a scratch field to the node class? (Usually no — assume the class is fixed.)

**Which constraints actually decide the algorithm:** `n <= 1000` is the interesting one. `n²` is
at most `10^6`, which Python runs in well under a second — so **the brute force is not
disqualified by the constraints.** Be honest about that. What is being tested is whether you
*see* the identity-mapping idea, not whether you can beat a time limit. Meanwhile `Node.val` in
`[-10^4, 10^4]` with `n` up to 1000 guarantees duplicate values are possible, which is what
rules out keying anything by value.

---

# 4. What Should I Notice?

### "None of the pointers in the new list should point to nodes in the original list"

That is a requirement about **which objects** the result contains, not about what they contain.
It tells you the correctness check is `is`, not `==`. It also names the failure mode the
problem hunts for: a candidate who builds the `next` spine correctly and then lazily writes
`copy.random = original.random`, producing a list that *serializes* identically and is
completely wrong.

### "random could point to any node in the list or null"

"Any node" includes nodes *after* the current one — a **forward reference**, exactly what a
single sequential pass cannot resolve. Whenever you must wire up a structure whose links may
point at parts not yet built, the standard fix is to split construction in two: **allocate
everything first, wire everything second.** That split is the real idea here, and it
generalises far beyond linked lists.

### Duplicate values are explicitly present in the examples

Example 3 is three nodes all holding `3`. A "map value → copy node" plan silently collapses all
three into one entry and produces garbage random pointers. So the key must distinguish two
nodes with the same value: the node **object** itself. In Python that is free — a plain class
with no `__eq__`/`__hash__` override hashes by `id()`, so `dict[node]` *is* identity-keyed.

### There is no index into a linked list

In an array problem you would say "store the index". Here the only index-like handle is
distance from the head, and obtaining it costs an O(n) walk. Recognising that *position is an
expensive proxy for identity* is what sets up the optimisation: if I can name nodes directly, I
never need positions at all.

### n ≤ 1000 — say the quiet part

The constraints do not force O(n). "The brute force would actually pass here, but let me show
you the linear one anyway because it's simpler to reason about" is a stronger answer than
pretending you were forced into it.

---

# 5. Brute-Force Approach

## Intuition

Copying `next` is easy: one walk, one new node per original, chained together. Only `random` is
hard. With no shared naming scheme between the two lists, use the one thing they *do* share
once the spine is built: **position**. If `X.random` is the node at index `k` of the original,
the copy's random is the node at index `k` of the copy. Finding `k` means walking the original
comparing node identities; then walking the copy `k` steps.

## Algorithm

1. If `head is None`, return `None`.
2. Walk the original once, creating a new node per original node and chaining them with `next`.
   Keep `copy_head`.
3. Walk both lists in lockstep. For each original node with a non-null `random`: walk the
   original from the head counting steps until the node you are on **is** the random target
   (that count is `position`), walk the copy `position` steps, and assign that node to the
   current copy node's `random`.
4. Return `copy_head`.

The search must compare with `is`, not `==`. Python's default `__eq__` *is* identity, so both
happen to work — writing `is` states the intent.

## Python Code

```python
from typing import Optional

# Definition for a Node.
# class Node:
#     def __init__(self, x: int, next: 'Node' = None, random: 'Node' = None):
#         self.val = int(x)
#         self.next = next
#         self.random = random


class Solution:
    def copyRandomList(self, head: 'Optional[Node]') -> 'Optional[Node]':
        if head is None:
            return None

        # Pass 1: build the copied spine, next pointers only.
        copy_head = Node(head.val)
        copy_tail = copy_head
        original = head.next
        while original is not None:
            copy_tail.next = Node(original.val)
            copy_tail = copy_tail.next
            original = original.next

        # Pass 2: translate each random pointer through its POSITION, because
        # position is the only thing the two lists currently share.
        original = head
        copy_node = copy_head
        while original is not None:
            if original.random is not None:
                position = 0
                scan = head
                while scan is not original.random:   # identity, not value
                    scan = scan.next
                    position += 1
                target = copy_head
                for _ in range(position):
                    target = target.next
                copy_node.random = target
            original = original.next
            copy_node = copy_node.next

        return copy_head
```

## Time Complexity

Pass 1 touches each of the `n` nodes once: O(n).

Pass 2 runs `n` iterations. For a node whose random target sits at position `k`, the inner
search walks `k + 1` nodes of the original and then `k` nodes of the copy — roughly `2k` steps.
In the worst case every node's random points at the **tail**, so `k = n - 1` for all `n` nodes,
giving `n × 2(n-1) ≈ 2n²` pointer steps. **O(n²)**, and genuinely so: the
all-randoms-point-at-the-tail input is easy to construct.

## Space Complexity

**O(1)** auxiliary. The `n` new nodes are required output, not scratch space; beyond them we
allocate a handful of cursors and one integer.

## Why This Approach Is Too Slow / Not Ideal

The concrete waste: **we recompute "what position is this node at?" from scratch, once per
random pointer.** It is also conceptually wasteful — position is not information we care about,
just a clumsy substitute for "given this original node, give me its counterpart". Section 6
takes that apart.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Pass 2 does one **linear identity search** per random pointer: `while scan is not
original.random`. That is O(n), executed up to `n` times, each run starting over from `head`
with no memory of the previous one. The list is immutable during this phase, so every one of
those searches answers a question whose answer never changes — if ten nodes all point their
`random` at node `C`, we walk from the head to `C` ten times and discard the answer nine times.

The shape is the same as *Two Sum*'s inner loop: a repeated linear **lookup**, not a repeated
computation. Repeated lookup is almost always the signal that a map belongs here.

## What information do I wish I had?

> "When I'm holding an original node `X` — any node, at any time, in any order — I wish I could
> ask in O(1): *what is the copy of `X`?*"

Say that out loud and the position machinery evaporates. Position was only ever a shared
coordinate system between two lists with no other way to refer to the same node. If I can
translate `X → X'` directly, I do not need coordinates at all: I read `X.next` and `X.random`
and translate each one.

A second, quieter wish resolves the forward reference: that translation must be available for
**every** node before I wire **any** node. If `X'` exists the moment I need it — even
unwired — then "`A.random` points forward to `C`" stops being a problem, because `C'` already
exists as an empty shell waiting to be filled in.

## What data structure or technique provides that?

A **dictionary keyed by the original node object**: `clone_of[original_node] = copy_node`.

Three things make this work in Python specifically:

- A user-defined class with no `__hash__`/`__eq__` override hashes and compares by identity, so
  `clone_of[node]` distinguishes two different nodes that both hold `3` — precisely the
  duplicate-value case that kills a value-keyed map.
- Lookups and inserts are expected O(1), so pass 2's translation is constant time per pointer.
- `None` is hashable and simply absent from the map, so `clone_of.get(None)` returns `None`.
  That single fact makes null `next` and null `random` need zero special-case code.

The two-phase structure falls out of the second wish: **pass 1 allocates** one bare copy per
original node and records the mapping, wiring nothing; **pass 2 wires**, since every original
node now has a copy and both pointers translate with a lookup regardless of direction.

That "allocate everything, then link everything" split is the reusable lesson — it is how you
clone a graph, deserialize an object graph with cross-references, or resolve forward references
in a two-pass assembler.

## What complexity does that remove?

It deletes the inner identity search entirely. Pass 2 goes from `n` iterations × O(n) search to
`n` iterations × O(1) lookup: **O(n²) → O(n)** expected.

The price is **O(1) → O(n)** auxiliary space for the `n`-entry dictionary. A real trade, not a
free win — section 21 buys the space back at the cost of temporarily mutating the input.

---

# 7. Optimal Approach

## Core Idea

Build a dictionary from each original node object to a freshly allocated copy, then make a
second pass in which copying a pointer means looking the pointed-at node up in that dictionary.
Two linear passes, no searching.

## Why This Works

The problem guarantees every `random` is either `null` or a node inside this list. Pass 1
inserts *every* node as a key. So in pass 2, `current.random` is either `None` (and `.get`
yields `None`, the correct copy of "nothing") or a key that is definitely present. Same for
`current.next`. Nothing can be missing, and direction is irrelevant because allocation
completed before any wiring began.

## Invariant

**After pass 1:** `clone_of` has exactly one entry per node of the original list; each value is
a distinct new `Node` with the correct `val` and with `next` and `random` both still `None`.

**During pass 2, before processing the node at position `i`:** the copies of the nodes at
positions `0 … i-1` have both pointers fully and correctly set, and every pointer written so
far refers to an object from `clone_of.values()` — never to an original node. The original list
has not been written to at all, only read.

That second half is the deep-copy guarantee stated precisely: the only `Node` objects that can
ever be assigned into a copy's `next` or `random` are values of `clone_of`, and every value of
`clone_of` was constructed by `Node(current.val)` in pass 1.

---

# 8. Step-by-Step Optimal Algorithm

1. If `head is None`, return `None`. (Without this, step 5 raises `KeyError` on the empty list.)
2. Create an empty dict `clone_of`, mapping an original node object to its copy.
3. Walk the original list from `head`. For each node `current`, set
   `clone_of[current] = Node(current.val)`. Do not touch `next` or `random` yet.
4. Walk the original list again from `head`. For each node `current`: bind
   `copy = clone_of[current]`, then set `copy.next = clone_of.get(current.next)` and
   `copy.random = clone_of.get(current.random)` — `.get` so a null pointer yields `None`.
5. Return `clone_of[head]`.

The order of passes is the whole algorithm: **allocate all, then link all.** Merging them into
one loop is the mistake this problem is built to catch.

---

# 9. Optimal Python Solution

```python
from typing import Optional

# Definition for a Node.
# class Node:
#     def __init__(self, x: int, next: 'Node' = None, random: 'Node' = None):
#         self.val = int(x)
#         self.next = next
#         self.random = random


class Solution:
    def copyRandomList(self, head: 'Optional[Node]') -> 'Optional[Node]':
        if head is None:
            return None

        # Pass 1: one fresh node per original node, keyed by the ORIGINAL node
        # object itself. Identity, not value - values repeat, objects do not.
        clone_of = {}
        current = head
        while current is not None:
            clone_of[current] = Node(current.val)
            current = current.next

        # Pass 2: every original node now has a clone, so both pointers are a
        # dictionary lookup. .get() returns None for a null next/random.
        current = head
        while current is not None:
            copy = clone_of[current]
            copy.next = clone_of.get(current.next)
            copy.random = clone_of.get(current.random)
            current = current.next

        return clone_of[head]
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n) expected.** Pass 1 visits each of the `n` nodes exactly once, doing one object allocation
and one dict insert — both expected O(1) — so it is O(n). Pass 2 visits each node exactly once,
doing one dict lookup and two `.get` calls, again expected O(1) each. Neither loop revisits a
node: both advance strictly via `current.next` on an acyclic list. Total: `2n` node visits with
constant work each.

"Expected" rather than worst case, because dict operations degrade under pathological hash
collisions. Here the keys are object identities hashed from memory addresses, so the
distribution is fine in practice.

## Space Complexity

**O(n)** auxiliary — the dictionary holds exactly `n` key/value pairs and stays alive until the
function returns. No recursion, so no stack cost. The `n` new nodes are the required output and
are conventionally not counted as auxiliary; if the interviewer counts total allocation, say
"O(n) either way, but the *avoidable* O(n) is the map".

---

# 11. Why Is This Optimal?

**In time, yes, with a defensible bound.** Any correct algorithm must allocate `n` new nodes
(that is the output size) and must read every `random` pointer — if it skipped node `k`'s
random, an adversary could re-point it elsewhere and the algorithm would produce the same wrong
answer. So Ω(n) work is unavoidable, and this is O(n).

**In space, no.** O(n) auxiliary is not forced: the interleaving method in section 21 achieves
the same O(n) time with **O(1)** auxiliary, by storing the mapping *inside the list itself*
rather than in a side table. So the honest statement is that this is the standard
interview-optimal solution — linear time, easy to write and narrate — and the tradeoff it makes
is O(n) scratch memory in exchange for never mutating the input.

---

# 12. Correctness Reasoning

**Every lookup in pass 2 succeeds.** Pass 1 ran to completion over the whole list before pass 2
started, inserting every node as a key. In pass 2, `current.next` is either `None` or a node of
this list, and `current.random` is — by the problem's guarantee — either `None` or a node of
this list. `None` is not a key, and `.get` maps it to `None`, which is the correct copy of a
null pointer. Every non-`None` case is a key that exists. No `KeyError`, no missing wire.

**Forward references cannot be hit.** The only step that could fail on a not-yet-created node is
the wiring, and wiring cannot start until allocation has finished. This is exactly why the
passes cannot be merged.

**The copy is structurally identical.** For each original `X`, `X'.next` is set to the copy of
`X.next`, so the copy's spine visits copies in the same order and terminates where the original
terminates; and `X'.random` is set to the copy of `X.random`, so the "points at position `k`"
relation is preserved node for node.

**No object is shared with the original.** The only expressions ever assigned into a copy's
`next` or `random` are `clone_of.get(...)` results — values of `clone_of`, or `None`. Every
value of `clone_of` was produced by `Node(current.val)` in pass 1, which constructs a new
object. So no original node can appear anywhere in the copy. That is the deep-copy requirement,
discharged.

**Distinct originals get distinct copies.** `clone_of` is keyed by identity, so two nodes
holding the same value are two different keys and get two separate allocations. A value-keyed
map fails exactly here, on Example 3.

**The original is unmodified.** Both passes only read `current.val`, `current.next`,
`current.random`; the only writes are to `copy.next` and `copy.random`, and `copy` is never an
original node.

**It terminates.** Both loops advance `current = current.next` along a finite acyclic list, so
each runs exactly `n` times.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Empty list (`n = 0`) | `head = None` | `clone_of[head]` raises `KeyError`; or `head.val` raises `AttributeError` | Explicit `if head is None: return None` before anything else |
| Single node, `random = null` | `[[5, null]]` | Loop assuming at least two nodes; forgetting to terminate `next` | Pass 1 makes one node; `.get(None)` sets both pointers to `None` |
| Single node pointing at itself | `[[5, 0]]` | Setting `copy.random` to the *original* node, which serializes identically | `clone_of.get(current.random)` returns the copy, so the self-loop stays inside the copy |
| All values identical | `[[3,null],[3,0],[3,null]]` | Keying the map by `node.val` collapses three nodes into one entry | The key is the node object; identity hashing keeps them distinct |
| `random` points forward | `[[1,1],[2,1]]` | Wiring during creation → `KeyError` on a node that does not exist yet | Allocation completes before any wiring begins |
| Every `random` is null | `[[1,null],[2,null],[3,null]]` | Unconditional `clone_of[current.random]` raises `KeyError` on `None` | `.get` returns `None`, the correct copy of a null pointer |
| Many nodes share one random target | `[[9,3],[8,3],[7,3],[6,3]]` | Brute force re-walks to the tail four times (quadratic behaviour) | Each is a single O(1) lookup of the same key |
| Maximum size (`n = 1000`) | 1000 nodes, randoms all at the tail | Quadratic version does ~2×10⁶ steps; recursive clones risk `RecursionError` at exactly this depth | Two flat iterative passes, no recursion |

---

# 14. Dry Run the Optimal Solution

Example 1: `[[7,null],[13,0],[11,4],[10,2],[1,0]]`. Label the originals `A B C D E`:
`A(7, next=B, random=null)`, `B(13, next=C, random=A)`, `C(11, next=D, random=E)`,
`D(10, next=E, random=C)`, `E(1, next=null, random=A)`.

`C.random = E` is a **forward** reference — `E'` must exist before `C'` can be wired.

**Pass 1** allocates in order, wiring nothing: `A'(7)`, `B'(13)`, `C'(11)`, `D'(10)`, `E'(1)`,
leaving `clone_of = {A:A', B:B', C:C', D:D', E:E'}` with all copies' pointers still `None`.

**Pass 2** wires; every lookup below hits because pass 1 already finished:

| step | current | `copy.next = get(next)` | `copy.random = get(random)` | note |
| ---- | ------- | ----------------------- | --------------------------- | ---- |
| 1 | A | `A'.next = B'` | `A'.random = get(None) = None` | null random needs no branch |
| 2 | B | `B'.next = C'` | `B'.random = A'` | backward reference |
| 3 | C | `C'.next = D'` | `C'.random = E'` | **forward** reference — `E'` already exists |
| 4 | D | `D'.next = E'` | `D'.random = C'` | |
| 5 | E | `E'.next = get(None) = None` | `E'.random = A'` | tail terminates cleanly |

Return `clone_of[A] = A'`. Serialized: `[[7,null],[13,0],[11,4],[10,2],[1,0]]` — identical
content, and no original node leaked in.

---

# 15. How I Would Explain This While Coding

> "Copying `next` alone would be a one-pass walk. The obstacle is `random`, because it can point
> forward — when I'm making the copy of node A, the copy of A's random target might not exist
> yet. So I'll split it in two. First pass: walk the list and, for every node, allocate its copy
> and record it in a dictionary keyed by the original node object. I'm keying on the object
> rather than the value deliberately — values repeat in this problem, so `val` doesn't identify
> a node, but the object does, and in Python a plain class hashes by identity for free. After
> that pass every original node has a counterpart, wired or not. Second pass: walk again and set
> the copy's `next` to the copy of `current.next` and the copy's `random` to the copy of
> `current.random` — both just dictionary lookups. I'll use `.get` instead of indexing so a null
> `next` or `random` maps to `None` with no special case. Then return the copy of the head. Two
> linear passes, O(n) time, O(n) space for the map. If they push on space, there's a weaving
> trick that gets it to O(1) by hiding the map inside the list itself."

---

# 16. How I Should Code It in an Interview

1. **`if head is None: return None` first.** `n = 0` is inside the constraints, and without this
   the final `clone_of[head]` raises `KeyError`. Write it before anything else and say why.
2. Declare `clone_of = {}` and narrate the key type out loud: "original node object → its copy".
   Saying "object" rather than "value" is the point you want the interviewer to hear.
3. **Write pass 1 completely, and resist wiring inside it.** The tempting line is
   `clone_of[current].next = clone_of[current.next]` while you are already there. It is wrong:
   on the first iteration `current.next`'s copy does not exist yet.
4. Reset `current = head` before pass 2. Forgetting this leaves `current = None`, so pass 2
   silently does nothing and returns a list of unwired copies — which looks like a broken `next`
   chain and is easy to misdiagnose as a pointer bug.
5. In pass 2 bind `copy = clone_of[current]` to a local first; it reads better than writing the
   lookup three times.
6. Use `.get(...)` for `next` and `random`, not `[...]`. If you prefer explicit branches you
   need *two* `is not None` checks, and forgetting the one on `next` breaks the tail.
7. Return `clone_of[head]`, not `head`. Returning the original is a surprisingly common slip and
   produces a correct-looking serialization.

Order-of-operations traps to state explicitly:

> **Allocate every node before wiring any node.** Merging the passes works only if no `random`
> ever points forward, which the examples deliberately violate.

> **Key the map by the node, not by `node.val`.** With `[[3,null],[3,0],[3,null]]` a value-keyed
> map has one entry for three nodes and mis-wires the randoms — and the length is still 3, so a
> careless test passes.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
head = []            (n = 0, the empty list)
Expected: None
Catches the missing `if head is None` guard — without it the final clone_of[head]
raises KeyError rather than returning an empty list.
```

```text
head = [[7,null],[13,0],[11,4],[10,2],[1,0]]
Expected: [[7,null],[13,0],[11,4],[10,2],[1,0]]
The official example, and specifically index 2 whose random points FORWARD to index 4.
Catches any attempt to wire pointers during the allocation pass.
```

```text
head = [[3,null],[3,0],[3,null]]
Expected: [[3,null],[3,0],[3,null]]
All values identical. Catches a map keyed by node.val, which collapses three nodes into
one entry and mis-wires the randoms while keeping the length correct.
```

```text
head = [[5,0]]  (random points at itself)   and   head = [[1,null],[2,null],[3,null]]
Expected: [[5,0]]  and  [[1,null],[2,null],[3,null]]
The first catches assigning copy.random = original.random — the serialization is identical,
so only an identity check exposes it. The second catches an unconditional
clone_of[current.random] (KeyError on None) and a tail whose next was never set to None.
```

```text
Structural assertion to run on top of every case above:
walk the returned list and assert no node object appears in the input list, that all
returned nodes are distinct objects, and that every random lands inside the copy.
This is the only test that distinguishes a deep copy from a shallow one.
```

---

# 18. Common Interview Mistakes

- **Assigning `copy.random = current.random`.** The result serializes byte-identically to the
  expected output and is a shallow copy. If your only test is "does it print the right array",
  you will never catch it. Test identities.
- **Merging allocation and wiring into one pass**, then hitting a `KeyError` on the first
  forward-pointing random and patching it with a `try/except` or an `if x in clone_of` guard —
  which silently drops random pointers instead of fixing the ordering.
- **Keying the dictionary by `node.val`.** Passes Example 1, fails Example 3.
- **Forgetting `current = head` before the second pass**, producing an unwired copy.
- **Omitting the `head is None` guard.** `n = 0` is in the constraints; this is an instant crash.
- **Forgetting to null-terminate the copy's tail.** Automatic with `.get`, a real risk with
  manual branches — and the symptom is an infinite loop in the *judge*, not in your code.
- **Reaching for recursion** ("copy(node) returns the copy, memoised"). Fine at `n = 1000` only
  because Python's default recursion limit is exactly 1000 — a one-frame-per-node clone sits
  right on the edge of `RecursionError`. Mention it, then write the iterative version.
- **Jumping straight to the weaving trick** without presenting the map. It is harder to write
  correctly under pressure, and skipping the map skips the idea being tested.

---

# 19. Pattern Recognition

## Main Pattern

**Hash map keyed by object identity — the "old → new" clone table — combined with a two-phase
build: allocate everything, then link everything.**

## What clues should make me think of it?

- The task is to **duplicate a pointer structure** whose pointers can reference parts not yet
  built (forward references, cycles, cross-links).
- The correctness condition is about **which objects** the result contains, not their values.
- Elements are **not uniquely identified by their payload**, so the key must be the object.
- The naive solution's inner loop is a **linear search for a particular node** — a lookup, not a
  computation.

## When should I NOT use this pattern?

- When the structure is a **plain list or tree with no cross-links** — copying is a single pass
  and a map is pure overhead.
- When memory is the binding constraint and the structure is a list: the weaving trick gets the
  same time in O(1) space.
- When the identity you need is a **stable external id** already on the node (a database key) —
  a normal value-keyed map is then fine and clearer.

## Related pattern

**Clone Graph (LeetCode 133)** is the same idea one step more general: an arbitrary graph with
cycles, cloned by DFS or BFS with an `original → copy` map, where the map does double duty as
the *visited set* — which is what makes cycles terminate. If you can explain why this problem
needs two passes and Clone Graph needs a visited check, you understand both. Python's own
`copy.deepcopy` maintains the same table, a `memo` dict keyed by `id()`.

---

# 20. Interview Follow-Ups

**"Can you do it with O(1) extra space?"**
Yes — the interleaving trick in section 21. Weave each copy in behind its original so that
`X.next` *is* the copy of `X`, wire randoms with `X.next.random = X.random.next`, then unweave.
Three passes, O(n) time, O(1) auxiliary. The catch: it mutates the original list mid-flight, so
it is illegal if another thread can observe the list or the input is conceptually read-only.

**"What if `next` could contain a cycle?"**
Both loops here would spin forever, since they terminate only on `current is None`. The fix is
to make the map do double duty: a single pass with a "get the copy, creating it if absent"
helper, using presence in the map as the visited test. That handles cycles and forward
references at once — and it is exactly Clone Graph.

**"Can you do it in one pass?"**
Yes, with that same lazy allocator: `copy_of(node)` returns `clone_of[node]` if present, else
creates and stores a blank copy first, so one walk can wire as it goes because a forward target
is allocated on demand. Same O(n)/O(n) bounds, slightly slicker, slightly harder to narrate —
mention it, but write the two-pass version if you get one shot at correctness.

**"How would you test that it is really a deep copy?"**
Collect the `id()` of every original node into a set, run the copy, then walk the result and
assert no returned node's `id()` is in that set, that all returned nodes are distinct objects,
and that every `random` lands on a node reachable from the copied head. Comparing serialized
output alone cannot distinguish deep from shallow.

**"What if node values were huge objects?"**
Nothing changes — we copy the reference `current.val`, not the object. Deep-copying the payloads
too is a separate recursive concern; the node table stays exactly as it is.

---

# 21. Alternative Optimal Approach

**Interleave the copies into the original list — O(n) time, O(1) auxiliary space.**

The map exists only to answer "given `X`, where is `X'`?". The trick makes that answer
positional and free: splice each copy in **directly behind** its original, so the list
temporarily reads `A → A' → B → B' → C → C'`. Now `X'` is always `X.next`, so the copy of `X`'s
random target is `X.random.next`. Three passes: weave, wire, unweave. (Same `Node` definition as
above.)

```python
from typing import Optional


class Solution:
    def copyRandomList(self, head: 'Optional[Node]') -> 'Optional[Node]':
        if head is None:
            return None

        # Pass 1: weave each copy in directly behind its original:
        # A -> A' -> B -> B' -> C -> C'
        current = head
        while current is not None:
            copy = Node(current.val)
            copy.next = current.next
            current.next = copy
            current = copy.next

        # Pass 2: the copy of X is always X.next, so the copy of X's random
        # target is X.random.next. No map needed.
        current = head
        while current is not None:
            if current.random is not None:
                current.next.random = current.random.next
            current = current.next.next

        # Pass 3: unweave, restoring the original list exactly as it was.
        copy_head = head.next
        current = head
        while current is not None:
            copy = current.next
            current.next = copy.next
            if copy.next is not None:
                copy.next = copy.next.next
            current = current.next

        return copy_head
```

- **Time:** three sequential passes of O(1) work per node — **O(n)**, with a slightly larger
  constant than the map version but no hashing, so in practice usually faster.
- **Space:** **O(1)** auxiliary; the mapping lives in the list's own `next` pointers.
- **Why pass 2 is correct:** while the weave is intact, `X.next` is `X'` and `X.random` is still
  an *original* node, so `X.random.next` is that original's copy. The `if current.random is not
  None` guard is mandatory — without it `None.next` raises.
- **Why pass 3 needs the inner `if`:** at the last pair `copy.next` is already `None`, so
  `copy.next.next` would raise. That guard is the most-fumbled line in this variant.

**When to prefer which:** write the map version first — shorter, never touches the input, safe if
anything else can read the list concurrently. The weaving version is the right answer to "now do
it in O(1) space". Its real cost is not code length but that the input is temporarily in a
corrupted state: if pass 2 or 3 throws, you have destroyed the caller's list.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Hash map `original node object → copy node`, allocate-all-then-link-all
**Brute Force:** Copy the `next` spine, then translate each `random` via its position — walk
from head to find the index, walk the copy that many steps
**Brute Time:** O(n²) — up to `n` random pointers × an O(n) walk each
**Bottleneck:** Repeatedly recomputing "what position is this node at?", a linear identity
search whose answer never changes
**Key Insight:** Position is a clumsy proxy for identity; a dict keyed by the node *object*
translates `X → X'` in O(1), and allocating every copy before wiring any makes forward-pointing
randoms harmless
**Optimal Algorithm:** Pass 1 `clone_of[node] = Node(node.val)`; Pass 2
`copy.next = clone_of.get(node.next)`, `copy.random = clone_of.get(node.random)`; return
`clone_of[head]`
**Optimal Time:** O(n) expected
**Optimal Space:** O(n) for the map (O(1) via the interleaving trick)
**Invariant:** After pass 1 every original node has a distinct blank copy in the map; during
pass 2 every pointer written into a copy is a value of `clone_of`, never an original node
**Main Edge Case:** `head = None` (n = 0 is allowed), and all-equal values like
`[[3,null],[3,0],[3,null]]` which break a value-keyed map
**Main Coding Trap:** Wiring pointers inside the allocation pass — a forward-pointing `random`
then looks up a copy that does not exist yet

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no Python or
notebook files, nothing importable. Searching by problem title, by LeetCode slug
(`copy-list-with-random-pointer`), by the classic id `138`, and by normalised filename turned up
no implementation to compare against.

If a solution shows up later, check it in this order: (a) does it key its map by the **node
object** rather than `node.val` — a value-keyed version passes Example 1 and fails Example 3;
(b) does it complete allocation before any wiring, or does it wire inside the creation loop and
break on a forward-pointing `random`; (c) does it guard `head is None`, since `n = 0` is inside
the constraints. If it is the interleaving variant, additionally confirm the unweave pass
restores the original list and guards `copy.next is not None` on the final pair.
