# Linked List Cycle II

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/linked-list-cycle-ii
**Topics:** Hash Table, Linked List, Two Pointers, Floyd's Cycle Finding Algorithm
**Main Pattern:** Fast/slow pointers — Floyd's tortoise and hare, two-phase
**CSV Position:** 126
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are handed the head of a singly linked list. Somewhere the `next` pointers may loop back on
themselves. We must return the **node object where the loop begins** — not its index, not its
value, the node itself. If the list runs off the end into `None`, return `None`.

The shape of a list with a cycle is always the same: a straight **tail** of some length `a`
leading into a **cycle** of some length `c`. The entrance is the first node that belongs to the
cycle — equivalently, the only node in the cycle with two things pointing at it (its predecessor
in the cycle and the last tail node), and equivalently the first node you would visit twice if
you just kept walking.

Details that shape the algorithm:

- **`pos` is not a parameter.** The statement mentions it only to describe how the test harness
  builds the list. You cannot use it; you have to discover the entrance from the pointers.
- **"Do not modify the linked list."** That rules out the tempting destructive tricks — marking
  visited nodes by overwriting `val`, reversing the list in place, or nulling out `next`
  pointers as you go. Everything must be read-only.
- **Node values are not unique.** `-10^5 <= Node.val <= 10^5` with up to 10⁴ nodes, so values
  repeat freely. Two nodes with the same value are *not* the same node. Every comparison in the
  solution must be identity (`is`), never `==`.
- **The list can be empty** (`0` nodes), so `head` may be `None` before you touch anything.
- **The follow-up asks for O(1) memory**, and that is the real content of the problem. Detecting
  *whether* a cycle exists in O(n) time is easy; finding the *entrance* without extra memory is
  the part worth learning.

What makes it hard: the O(n)-space answer is trivial and gives you no insight. The O(1)-space
answer needs a genuinely non-obvious fact — that after two pointers collide, walking from the
head and from the collision point at the same speed lands both on the entrance simultaneously.
That fact is not guessable; it has to be derived. Section 12 derives it.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it as "return the node, not a boolean and not an index", and confirm the list is
   read-only.
2. Draw the shape out loud: tail of length `a`, cycle of length `c`. Naming those two numbers
   immediately gives you the vocabulary for everything that follows.
3. Give the hash-set solution straight away — it is correct, it is O(n) time, and it takes ten
   seconds to describe. Establish the baseline before optimising.
4. Say what is actually being optimised: **space, not time.** That reframes the whole
   conversation and stops you from hunting for a faster algorithm that does not exist.
5. Only then bring up fast/slow pointers.

Something you could actually say:

> "Every list with a cycle looks the same: a straight run of `a` nodes into a loop of `c` nodes,
> and I want the first node of the loop. The obvious solution is to walk the list putting node
> objects — identities, not values, since values repeat — into a set, and the first node I see
> twice is the entrance. That's O(n) time and O(n) space and it's correct. The interesting
> constraint is the follow-up: O(1) memory. There's also a naive way to get O(1) memory by
> re-scanning the prefix at every step, but that's O(n²). So the real question is whether I can
> have both, and that's where the tortoise-and-hare pointers come in. Let me set up the
> baseline first."

---

# 3. Clarifying Questions

- **Can I mutate the nodes at all — even temporarily, restoring them afterwards?** The statement
  says do not modify the list, but it is worth confirming whether "temporarily flip a bit and put
  it back" counts, because that reopens a whole family of solutions (and is unsafe under
  concurrency, which is a good thing to say).
- **Is there any extra field on the node I can use, like a spare `visited` slot?** Almost always
  no, but if the answer is yes the problem becomes trivial and it is better to find out in ten
  seconds than after writing Floyd's algorithm.
- **Should I return the node or its index?** The signature says the node. If a caller wanted the
  index I would need to count steps in phase 2, which is one extra variable.
- **Is `head` guaranteed non-null?** The constraints say the list may have 0 nodes, so no — but
  confirming it out loud shows you spotted it.
- **Could the "cycle" be a self-loop on the head itself?** That is `a = 0, c = 1`, the most
  degenerate case, and it is the one that breaks implementations that unconditionally take a
  step in phase 2.

**Which constraints actually decide the algorithm:** up to 10⁴ nodes means anything from O(n) to
O(n²) will pass on the judge — 10⁸ pointer hops in Python would be slow but not fatal — so the
*time* constraint is not what is being tested. The binding constraint is the follow-up's O(1)
memory, and secondarily "do not modify the list", which together eliminate the set, the
in-place marking, and the reverse-the-list trick, leaving pointer arithmetic as the only option.
The 10⁴ node count also quietly rules out a recursive traversal: Python's default recursion
limit is 1000, so a recursive walk would raise `RecursionError` long before the end.

---

# 4. What Should I Notice?

### "Return the node where the cycle begins" — not a boolean

*Linked List Cycle I* asks only whether a cycle exists, and fast/slow pointers answer that
directly: if the pointers ever collide there is a cycle. This problem wants a specific node, and
the collision point is emphatically **not** that node — in the official Example 1 the pointers
collide at index 3 while the entrance is index 1. So the algorithm needs a second phase, and
the whole interest of the problem lives in what that second phase is.

### "Do not modify the linked list" plus "O(1) memory"

Take these two together and count what is left. You cannot store visited nodes (that is memory).
You cannot mark them in place (that is modification). You cannot reverse the list to detect the
loop (modification). What survives is: a constant number of pointers, and arithmetic on how far
they have travelled. The moment a problem forbids both extra storage and mutation on a pointer
structure, **multiple pointers moving at different rates** is essentially the only tool left.
That is the clue-to-technique jump.

### The structure is "tail of length `a` into a cycle of length `c`"

Once you name `a` and `c`, positions inside the cycle become arithmetic mod `c`, and "two
pointers are at the same node" becomes a congruence. That is what makes an exact answer
derivable rather than something you have to memorise. If you cannot name the two quantities you
cannot do the algebra.

### The speed ratio 2:1 is not arbitrary

Fast gains exactly **one** step on slow per tick. A gain of exactly one is what guarantees the
gap cannot leap over zero — it must land on zero. With a 3:1 ratio the gap changes by 2 per tick
and can skip past zero when `c` is even, so the collision is no longer guaranteed on the first
pass and the clean `distance_fast = 2 · distance_slow` identity that phase 2 depends on
disappears. The ratio is load-bearing, not decorative.

### Values repeat

`-10^5 <= Node.val <= 10^5` over up to 10⁴ nodes means duplicate values are expected. Any
comparison written as `slow.val == fast.val` is a bug that will pass the given examples and fail
on a list like `[9,9,9,9]`. Use `is`.

---

# 5. Brute-Force Approach

## Intuition

Walk the list from the head and remember every node you have stepped on. The first node you are
about to step on for the second time is, by definition, the first node reachable twice — which
is exactly the cycle entrance. If you fall off the end into `None`, there is no cycle.

Store **node objects**, not values. Python's default `__hash__`/`__eq__` on a plain class are
identity-based, so a `set` of `ListNode`s is effectively a set of object identities, which is
what we want.

## Algorithm

1. `seen = set()`, `node = head`.
2. While `node is not None`:
   1. If `node` is already in `seen`, return `node` — this is the first repeat.
   2. Add `node` to `seen`.
   3. `node = node.next`.
3. Return `None`.

## Python Code

```python
from typing import Optional


# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, x):
#         self.val = x
#         self.next = None


class Solution:
    def detectCycle(self, head: Optional[ListNode]) -> Optional[ListNode]:
        seen = set()  # holds node objects; hashing falls back to identity

        node = head
        while node is not None:
            if node in seen:
                return node
            seen.add(node)
            node = node.next

        return None
```

## Time Complexity

**O(n).** Every node is visited at most once before either the loop returns or `node` becomes
`None`: the tail's `a` nodes are visited once each, and the cycle's `c` nodes are visited once
each before we arrive back at the entrance and find it in the set. So the walk is at most
`a + c + 1 = n + 1` steps, each doing one O(1) expected hash lookup and one O(1) expected
insert.

## Space Complexity

**O(n).** In the worst case (no cycle) the set ends up holding every node in the list — 10⁴
entries. That is the entire problem with this solution.

## Why This Approach Is Too Slow / Not Ideal

It is not slow — it is already linear time, and no algorithm can beat that, because you must at
minimum walk far enough to observe the loop. **The waste here is memory, not time.** We are
storing `n` node references purely to answer one repeated question: "have I been here before?"

Every entry in that set is used at most once, and `n − 1` of them are never used at all in the
cyclic case (only the entrance is ever looked up successfully). We are paying `n` words to
extract one bit of structural information.

There is a second baseline that trades the other way: get O(1) space by re-deriving "have I been
here?" from scratch each step, walking the prefix again from the head.

```python
from typing import Optional


# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, x):
#         self.val = x
#         self.next = None


class Solution:
    def detectCycle(self, head: Optional[ListNode]) -> Optional[ListNode]:
        tail = head
        index = 0

        while tail is not None:
            # Re-walk the prefix and look for the node we are standing on.
            probe = head
            for _ in range(index):
                if probe is tail:
                    return tail  # the first node that repeats is the entrance
                probe = probe.next

            tail = tail.next
            index += 1

        return None
```

This is correct — the first index `k` at which node `k` equals an earlier node is `k = a + c`,
and the earlier node it matches is node `a`, the entrance — but it costs **O(n²) time**: index
`k` re-walks `k` nodes, so the total is `0 + 1 + … + n = n(n+1)/2` pointer hops, about 5×10⁷ at
`n = 10^4`.

So the honest starting position is two baselines on a Pareto frontier: `O(n)` time with `O(n)`
space, or `O(n²)` time with `O(1)` space. The optimal solution beats both at once.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Look at the two baselines side by side; they waste in mirror-image ways.

The **hash set** version stores one entry per node in order to answer the question "is this node
one I have already visited?". But the answer to that question is `False` for the first `a + c`
nodes and `True` exactly once. We build an `n`-entry index to serve a single successful query.
The repetition is *storage of facts we will never consult*.

The **prefix re-scan** version answers the same question with zero storage, but re-derives the
entire history at every step: to test node `k` it walks nodes `0 … k − 1` again, re-traversing
`Θ(k)` pointers that it already traversed on the previous step. The repetition is *re-walking
the same prefix `n` times*.

Both are attacking "have I been here before?" node-by-node. That question is about **individual
node identity**, and answering it needs either memory of identities or repeated traversal.

## What information do I wish I had?

> "I do not actually care which specific nodes I have visited. I only care about one global
> structural fact: **where the loop starts.** I wish I could detect and locate the loop from
> *distances travelled* rather than from *node identities*, because distances are two integers
> and identities are `n` references."

That reframing is the whole step. A cycle is not a property of any one node; it is the property
that the list's positions become periodic with period `c` after position `a`. Periodicity is an
arithmetic fact, and arithmetic facts can be detected with counters instead of tables.

The concrete sub-wish: *"if I had two walkers moving at different speeds, one would lap the
other, and the lap would tell me `c` — and the position where they meet would tell me something
about `a`."*

## What data structure or technique provides that?

**Two pointers on the same list, moving at rates 1 and 2** — Floyd's tortoise and hare.

Why the rate difference detects the cycle at all: once both pointers are inside the cycle, the
fast pointer gains exactly **one** position on the slow pointer every tick. A quantity that
changes by exactly ±1 per step cannot jump over an intermediate value, so the gap between them
must pass through 0 — they must collide — and it must happen within `c` ticks of slow entering
the cycle, because the gap is measured mod `c`. In the acyclic case, `fast` simply runs off the
end and we return `None`.

Why the rate ratio must be exactly 2:1 rather than "any two different speeds": the collision
gives us the identity **`distance_fast = 2 × distance_slow`**, and phase 2 is derived entirely
from that equation. A 3:1 ratio gives `distance_fast = 3 × distance_slow` and a different
(and messier) relation, and it also breaks the "gap changes by exactly 1" guarantee. Two is the
smallest ratio that works and the only one with clean algebra.

Why the collision point locates the entrance: that is the non-obvious part, and it is pure
arithmetic on `a` and `c`. Section 12 derives it in full; the punchline is that the collision
happens at a distance from the head that is an **exact multiple of `c`**, which makes the
collision node sit exactly `a mod c` steps *before* the entrance going forward — the same
residue as walking `a` steps from the head. So two walkers, one from the head and one from the
collision point, both moving one step at a time, arrive at the entrance on the same tick.

## What complexity does that remove?

- It removes the `O(n)` **space** of the hash set: the entire state is three or four node
  references and one boolean, regardless of `n`.
- It removes the `O(n)` **re-scan per step** of the quadratic baseline: phase 1 runs at most
  `a + c ≤ n` ticks and phase 2 runs exactly `a ≤ n` steps, so the total pointer movement is
  bounded by `slow: a + c`, `fast: 2(a + c)`, `entry: a`, `slow again: a` — at most `4n + 2c`
  hops, i.e. `Θ(n)` with a small constant.

**Result: O(n) time and O(1) space simultaneously**, strictly dominating both baselines. That is
unusual — most optimisations trade one resource for another — and it is why this algorithm is
worth knowing rather than deriving from scratch under time pressure.

---

# 7. Optimal Approach

## Core Idea

Two phases, each with a one-line purpose.

**Phase 1 (detect):** move `slow` one node per tick and `fast` two. If `fast` reaches `None`
there is no cycle. Otherwise they collide somewhere inside the cycle; remember that node.

**Phase 2 (locate):** put one walker back at `head`, leave the other at the collision node, and
advance **both one step at a time**. The node where they meet is the cycle entrance.

## Why This Works

Set up the two numbers precisely, because everything depends on them:

- `a` = number of edges from `head` to the entrance. The head is at distance 0; the entrance is
  at distance `a`. If the cycle starts at the head, `a = 0`.
- `c` = number of nodes in the cycle, `c >= 1`.

For a pointer that is inside the cycle, define its **offset** as the number of forward steps
from the entrance to it, taken mod `c`. The entrance has offset 0.

After `t` ticks of phase 1, `slow` has walked `t` edges and `fast` has walked `2t`. Once
`t >= a` both are inside the cycle, with

```text
offset_slow(t) = (t - a) mod c
offset_fast(t) = (2t - a) mod c
```

They are at the same node exactly when those offsets are equal:

```text
(2t - a) ≡ (t - a)   (mod c)
        t ≡ 0        (mod c)
```

So a collision happens precisely at the ticks that are multiples of `c`, and the first one at or
after `t = a` is `m = c · ceil(a / c)`, which satisfies `a <= m < a + c`. A collision therefore
always occurs, within at most `a + c <= n` ticks. Phase 1 is guaranteed to terminate with a
meeting whenever a cycle exists, and to fall off the end when it does not.

Section 12 takes it from there and derives phase 2. The result: the collision node's offset is
`(-a) mod c`, so advancing it `a` steps puts it at offset 0 — the entrance — at exactly the same
tick that a walker starting from the head reaches the entrance.

## Invariant

**Phase 1:** at the top of each iteration, `slow` is the node at distance `t` from the head and
`fast` is the node at distance `2t`, where `t` is the number of iterations completed. The loop
condition `fast is not None and fast.next is not None` guarantees the two `next` dereferences
inside the body are legal, so `fast` never walks past the end.

**Phase 2:** at the top of each iteration, `entry` is the node at distance `s` from the head and
`slow` is the node at cycle offset `((-a) + s) mod c`, where `s` is the number of steps taken so
far. While `s < a`, `entry` is on the tail and `slow` is on the cycle — disjoint sets of nodes —
so they cannot be equal. At `s = a`, `entry` is the entrance and `slow`'s offset is 0, which is
also the entrance. So the first equality occurs exactly at `s = a`, on the entrance.

That second invariant is what makes the loop condition `while entry is not slow` safe: the loop
cannot exit early on a false match, and it cannot overshoot.

---

# 8. Step-by-Step Optimal Algorithm

1. Set `slow = head` and `fast = head`, and a flag `met = False`.
2. Loop while `fast is not None and fast.next is not None`:
   1. `slow = slow.next` (one step).
   2. `fast = fast.next.next` (two steps).
   3. If `slow is fast`, set `met = True` and break — they have collided inside the cycle.
3. If `met` is still `False`, the loop ended because `fast` ran out of list. There is no cycle;
   return `None`.
4. Set `entry = head`. Leave `slow` where it is, at the collision node.
5. While `entry is not slow`: advance `entry = entry.next` and `slow = slow.next`, one step each.
6. Return `entry` — it is the cycle entrance. (If `a = 0` the loop body never runs and we return
   `head` immediately, which is correct.)

Two ordering points that matter: the equality test in step 2 must come **after** both pointers
move, otherwise they compare equal at `t = 0` when both sit on the head and you return the head
for every input. And in step 5 the test comes **before** the moves, so the `a = 0` case exits
without stepping.

---

# 9. Optimal Python Solution

```python
from typing import Optional


# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, x):
#         self.val = x
#         self.next = None


class Solution:
    def detectCycle(self, head: Optional[ListNode]) -> Optional[ListNode]:
        slow = head
        fast = head
        met = False

        # Phase 1 - detect. Fast takes two steps for every one of slow's.
        while fast is not None and fast.next is not None:
            slow = slow.next
            fast = fast.next.next
            if slow is fast:
                met = True
                break

        if not met:
            return None  # fast reached the end, so the list is acyclic

        # Phase 2 - locate. Restart one walker at the head, leave the other at
        # the meeting node, and step both once at a time.
        entry = head
        while entry is not slow:
            entry = entry.next
            slow = slow.next

        return entry
```

---

# 10. Optimal Complexity

Let `n` be the number of nodes, `a` the tail length and `c` the cycle length, so `n = a + c` when
a cycle exists and `n` is the full length otherwise.

## Time Complexity

**O(n).** Counting actual pointer movements rather than asserting:

- **Phase 1, cyclic case:** the loop runs `m` times where `m = c · ceil(a/c) < a + c = n`. `slow`
  moves `m` times and `fast` moves `2m` times, so at most `3n` hops.
- **Phase 1, acyclic case:** `fast` advances two nodes per iteration and the list has `n` nodes,
  so the loop runs at most `⌈n/2⌉` times — about `n` hops for `fast` and `n/2` for `slow`.
- **Phase 2:** exactly `a` iterations, each moving two pointers, so `2a <= 2n` hops.

Total pointer movement is bounded by roughly `5n`, and every iteration does O(1) work (two
assignments and one identity comparison). So **Θ(n)** with a small constant, and unlike the hash
set version there is no hashing involved, so it is worst case rather than expected.

## Space Complexity

**O(1).** Three node references (`slow`, `fast`, `entry`) and one boolean, independent of `n`.
No recursion, so no stack growth — which matters concretely here, since a recursive traversal of
10⁴ nodes would exceed Python's default recursion limit of 1000.

---

# 11. Why Is This Optimal?

**Time is optimal, with a real argument.** Any algorithm must detect the cycle, and to do that it
must at minimum traverse far enough to reach the cycle and go around enough of it to observe the
repetition. In the worst case (a self-loop at the very end of a long tail) that means visiting
essentially every node, giving an Ω(n) lower bound. Floyd's algorithm is Θ(n), so it is
asymptotically tight.

**Space is optimal in the strongest sense available:** O(1) auxiliary space cannot be improved
on, since you need at least a constant number of pointers to walk a list at all.

So this genuinely dominates both baselines rather than trading between them, and there is no
tradeoff to name. The only honest caveat is a constant-factor one: the hash-set solution makes
about `n` pointer hops while Floyd's makes about `5n`, so on a machine where memory is cheap and
pointer chasing is cache-hostile, the "worse" algorithm can be faster in wall-clock terms. That
is worth saying if the interviewer pushes on practical performance, but it does not change the
asymptotics, and the O(1) space is what the follow-up asks for.

---

# 12. Correctness Reasoning

This is the section the problem exists for, so here is the full derivation rather than the
quoted result. Recall the setup: `a` edges from head to the entrance, cycle of length `c >= 1`,
and a pointer inside the cycle has *offset* = number of forward steps from the entrance, mod `c`.

### Step 1 — the pointers must collide, and the collision time is a multiple of `c`

After `t` ticks, `slow` sits at distance `t` from the head and `fast` at distance `2t`. Both are
inside the cycle once `t >= a` (`fast` gets there first, at `t = ⌈a/2⌉`). For `t >= a`:

```text
offset_slow(t) = (t  - a) mod c
offset_fast(t) = (2t - a) mod c
```

They occupy the same node iff their offsets agree:

```text
(2t - a) ≡ (t - a)  (mod c)
     2t  ≡ t        (mod c)
      t  ≡ 0        (mod c)
```

So collisions happen exactly at ticks that are multiples of `c`. The smallest such tick that is
at least `a` is

```text
m = c · ⌈a / c⌉        with        a <= m < a + c
```

which exists and is finite, so the collision is guaranteed. (Equivalently, and more intuitively:
once both are in the cycle, `fast` gains exactly one position per tick, so the gap between them —
a value in `{0, 1, …, c−1}` — decreases by exactly 1 each tick and therefore hits 0 within `c`
ticks. It cannot step over 0, which is precisely why the ratio 2:1 matters.)

Since the loop tests equality only after both pointers have moved, the collision the code
observes is the first `t >= 1` satisfying `t ≡ 0 (mod c)` and `t >= a`, which is exactly `m`.

### Step 2 — the collision distance is `k` whole laps

Write `m = k · c`. From `m ≡ 0 (mod c)` and `m >= 1` we get an integer `k >= 1`. Here is the same
fact in the form people usually say out loud, which is worth being able to reproduce:

```text
slow travelled   m  edges
fast travelled  2m  edges
they are at the same node, so their distances differ by a whole number of laps:
        2m - m = m  must be a multiple of c
   =>   m = k·c
```

That is the entire content of "fast goes twice as fast": the *extra* distance fast covers is
exactly `m`, and extra distance between two pointers on the same node is necessarily a whole
number of laps.

### Step 3 — where the collision node sits relative to the entrance

The collision node is at distance `m` from the head, so it is `m − a` edges past the entrance,
and its offset is

```text
offset = (m - a) mod c
       = (k·c - a) mod c
       = (-a) mod c            because k·c ≡ 0 (mod c)
```

Read that literally: **the collision node sits `a` steps *before* the entrance**, measured
forward around the cycle and reduced mod `c`. It is not `a` steps *after* anything, and it is
generally not the entrance itself.

### Step 4 — the two walkers meet at the entrance

Start `entry` at the head (distance 0) and leave `slow` at the collision node (offset
`(-a) mod c`). Advance both by one edge per step, and let `s` be the number of steps taken.

- `entry` is at distance `s` from the head. At `s = a` it is, by definition of `a`, **the
  entrance**.
- `slow` stays inside the cycle (once in, never out) and its offset is
  `((-a) + s) mod c`. At `s = a` that is `(-a + a) mod c = 0`, which is **the entrance**.

So at `s = a` both pointers are on the entrance, and the loop terminates there.

### Step 5 — they cannot meet anywhere else first

For `0 <= s < a`, `entry` is at distance `s < a` from the head, so it is a **tail** node —
strictly before the entrance and therefore not part of the cycle. `slow` is always a **cycle**
node. The tail and the cycle are disjoint sets of nodes (the tail is exactly the nodes not
reachable from within the cycle). Hence `entry is not slow` for every `s < a`, and the first
equality is the one at `s = a`. The algorithm returns the entrance, not some earlier accidental
match.

### Step 6 — the degenerate cases

- **`a = 0`** (the cycle starts at the head): step 3 gives offset `(-0) mod c = 0`, so the
  collision node *is* the entrance, which is the head. Phase 2's `while entry is not slow` is
  false immediately and we return `head` without stepping. Correct.
- **`c = 1`** (a self-loop): every tick with `t ≡ 0 (mod 1)` qualifies, so the pointers collide
  as soon as both are on the looping node, and that node is the entrance. Phase 2 walks `a`
  steps from the head to reach it.
- **No cycle:** `fast` advances two nodes per tick along a finite list, so within `⌈n/2⌉` ticks
  either `fast` or `fast.next` is `None`, the loop exits with `met == False`, and we return
  `None`. The guard tests `fast` before `fast.next`, so the `fast.next.next` dereference inside
  the body is always legal.
- **Empty list:** `head` is `None`, so `fast is None` fails the loop guard on entry, `met` stays
  `False`, and we return `None` without dereferencing anything.

### Termination

Phase 1 either exits by the guard (acyclic, at most `⌈n/2⌉` iterations) or by the break (cyclic,
at exactly `m < n` iterations). Phase 2 runs exactly `a <= n` iterations by Steps 4 and 5. Both
are finite for every input.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Empty list | `head = None` | `head.next` raises `AttributeError` before the loop | The guard checks `fast is not None` first, so the loop never runs and we return `None` |
| Single node, no cycle | `[1], pos = -1` | Comparing `slow is fast` *before* moving returns the head as a false positive | The equality test comes after both moves, and here `fast.next` is `None` so the loop never executes |
| Single node, self loop | `[7], pos = 0` | Phase 2 unconditionally taking one step and returning the wrong node (there is only one) | `a = 0`, so `while entry is not slow` is false immediately and `head` is returned |
| Cycle is the whole list | `[1,2,3,4,5], pos = 0` | Assuming there is always a tail to walk in phase 2 | `a = 0`; collision offset is `(-0) mod c = 0`, phase 2 returns `head` with zero steps |
| Long tail, cycle of length 1 | `list(range(30)), pos = 29` | An off-by-one that returns the node before or after the loop | `m` is a multiple of `c = 1`; phase 2 walks exactly `a = 29` steps to the last node |
| Even vs odd length acyclic list | `list(range(50)), pos = -1` | Guarding only `fast is not None` — `fast.next.next` then throws on the last node | The guard tests both `fast` and `fast.next` before the double hop |
| All values identical | `[9]*12, pos = 4` | Using `slow.val == fast.val`, which "collides" on the first tick | Every comparison uses `is`, so only object identity counts |
| Maximum size | 10⁴ nodes, `pos = 5000` | A recursive walk hits Python's 1000-frame recursion limit | The solution is iterative; the only state is three pointers |

---

# 14. Dry Run the Optimal Solution

`head = [3, 2, 0, -4]`, `pos = 1`. So node indices 0–3 with `node[3].next = node[1]`, giving
`a = 1` (one tail node, index 0) and `c = 3` (indices 1, 2, 3).

**Phase 1** — the equality check happens after both pointers move:

| t | slow | fast | `slow is fast`? |
| - | ---- | ---- | --------------- |
| 0 | idx 0 (val 3) | idx 0 (val 3) | *loop not entered yet* |
| 1 | idx 1 (val 2) | idx 2 (val 0) | no |
| 2 | idx 2 (val 0) | idx 1 (val 2) | no |
| 3 | idx 3 (val −4) | idx 3 (val −4) | **yes — break** |

Check the algebra against the trace: the collision time is `m = 3`, which is a multiple of
`c = 3` as Step 1 requires, and `m = c·⌈a/c⌉ = 3·⌈1/3⌉ = 3` exactly. The collision node's offset
from the entrance (idx 1) is `(m − a) mod c = (3 − 1) mod 3 = 2`, and idx 1 → idx 2 → idx 3 is
indeed 2 steps. It also equals `(−a) mod c = (−1) mod 3 = 2`, as Step 3 predicts.

**Phase 2** — `entry` from the head, `slow` left at idx 3, one step each:

| s | entry | slow | `entry is slow`? |
| - | ----- | ---- | ---------------- |
| 0 | idx 0 | idx 3 | no → both step |
| 1 | idx 1 | idx 1 | **yes → return idx 1** |

They meet after exactly `s = a = 1` step, on index 1 — the official answer. Note that the
collision node (idx 3) was *not* the entrance, which is the whole reason phase 2 exists.

---

# 15. How I Would Explain This While Coding

> "Baseline first: walk the list, put node identities in a set, and the first repeat is the
> entrance. O(n) time, O(n) space. The follow-up wants O(1) space and I'm told not to modify the
> list, so I can't store anything and I can't mark anything — which leaves pointers moving at
> different speeds.
>
> Phase one is the standard tortoise and hare. Slow moves one, fast moves two. Because fast gains
> exactly one position per tick, the gap between them inside the loop shrinks by exactly one each
> tick and has to hit zero — they can't skip past each other. If fast falls off the end instead,
> there's no cycle.
>
> Phase two is the part that isn't obvious. Call the tail length `a` and the cycle length `c`.
> When they collide, slow has gone `m` and fast has gone `2m`, and since they're on the same
> node the extra `m` that fast covered must be a whole number of laps — so `m` is a multiple of
> `c`. That means the collision node sits at offset `(m − a) mod c = (−a) mod c` from the
> entrance, i.e. exactly `a` steps short of it going forward. Meanwhile the head is exactly `a`
> steps short of the entrance by definition. So if I put one pointer back at the head and step
> both one at a time, they land on the entrance on the same tick — and they can't meet earlier,
> because until step `a` one of them is on the tail and the other is on the cycle, and those
> node sets are disjoint.
>
> Two ordering details while I write it: I compare after moving, otherwise they're both on the
> head at tick zero and I'd return the head every time; and in phase two I compare before moving,
> so a cycle that starts at the head returns the head with zero steps."

---

# 16. How I Should Code It in an Interview

1. Initialise `slow = head`, `fast = head`, and an explicit `met = False` flag. Resist the urge
   to use Python's `while … else`; it is real Python but half your interviewers will have to
   stop and think about it, and clarity is worth more than two saved lines.
2. Write the guard as `while fast is not None and fast.next is not None:` and say why out loud:
   the body dereferences `fast.next.next`, so both links must be checked, and `and` short-circuits
   so the order matters.
3. Inside the body: move `slow` one, move `fast` two, **then** compare. Narrate the ordering.
4. After the loop, `if not met: return None`.
5. Phase 2: `entry = head`, then `while entry is not slow:` moving both by one. Return `entry`.

Order-of-operations traps that actually bite here:

> **Compare after moving in phase 1, not before.** If you test `slow is fast` at the top of the
> loop, both pointers are on the head at tick 0, you "detect" a cycle immediately, and phase 2
> returns `head` for every input — including acyclic ones. The examples `[1], pos = -1` and
> `[1,2], pos = 0` will not both catch this; `[3,2,0,-4], pos = 1` will.

> **Compare before moving in phase 2, not after.** A do-while shape (step both, then test) walks
> one node too far when `a = 0` and returns the node after the entrance. Test `[1,2,3], pos = 0`.

> **Use `is`, never `==`.** `slow == fast` compares with the default `object.__eq__`, which
> happens to be identity for a plain `ListNode`, so it *works* — but if anyone ever adds an
> `__eq__` to the node class it silently breaks, and writing `slow.val == fast.val` (a very
> common slip) breaks immediately on duplicate values. Say "identity comparison" out loud.

> **Do not return `slow` at the end of phase 1.** That is *Linked List Cycle I*'s answer, and the
> collision node is generally not the entrance. In the dry run above it is index 3, not index 1.

> **Keep `head` intact.** Phase 2 needs a pointer that starts at the original head. If you
> reused `head` as your walking variable in phase 1, you have destroyed the one thing phase 2
> requires.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
head = [3,2,0,-4], pos = 1
Expected: the node at index 1 (val 2)
The official example, and the one where the collision node (index 3) differs from the
entrance (index 1). Catches returning the phase-1 meeting point instead of running phase 2.
```

```text
head = [1], pos = -1
Expected: None
Single node, no cycle. Catches comparing slow and fast before moving them (which would
report a cycle at the head) and catches dereferencing fast.next.next without the guard.
```

```text
head = [1,2,3,4,5], pos = 0
Expected: the head node
The cycle starts at the head, so a = 0. Catches a phase 2 written as do-while, which steps
once too many and returns index 1.
```

```text
head = [7], pos = 0
Expected: the head node
Self-loop, a = 0 and c = 1 together. Catches both the phase-2 off-by-one and any assumption
that the cycle needs at least two nodes.
```

```text
head = [9,9,9,9,9,9,9,9,9,9,9,9], pos = 4
Expected: the node at index 4
All values identical. Catches slow.val == fast.val, which "collides" on the very first tick
and returns the head.
```

```text
head = list(range(10000)), pos = -1
Expected: None
Maximum size with no cycle. Catches a recursive implementation (RecursionError past 1000
frames) and confirms fast terminates cleanly on an even-length list.
```

---

# 18. Common Interview Mistakes

- **Returning the meeting node from phase 1.** This is *Cycle I*'s answer and it is wrong here
  whenever `a mod c != 0`. It passes a surprising number of hand-made examples, which is exactly
  what makes it dangerous.
- **Testing equality before moving the pointers.** Both start on the head, so the test fires at
  tick 0 and every list looks cyclic.
- **Guarding only `while fast:`** and then writing `fast.next.next` — throws `AttributeError` on
  the last node of an acyclic list of odd length.
- **Comparing values instead of identities**, either `slow.val == fast.val` or an `==` that you
  cannot justify. Values repeat by construction here.
- **Advancing in phase 2 before testing**, which overshoots by one node whenever the cycle
  starts at the head.
- **Reusing `head` as the phase-1 walker**, leaving nothing to start phase 2 from.
- **Trying to remember the formula instead of deriving it.** If you half-remember it as "walk `c`
  steps" or "start from the meeting point and walk to the head", you will write something that
  fails on `a > c`. The derivation is four lines; learn the derivation.
- **Marking nodes by mutating `val`** (say, setting them all to a sentinel). The statement
  forbids modification, it destroys the caller's data, and it breaks entirely if a legal value
  collides with your sentinel — `Node.val` covers `-10^5 … 10^5` and there is no spare value.
- **Recursing over the list.** 10⁴ nodes versus a 1000-frame default limit.
- **Claiming O(1) space while using a set.** If you use the hash-set version, say "O(n) space"
  and then offer the O(1) improvement; do not mislabel it.

---

# 19. Pattern Recognition

## Main Pattern

**Fast/slow pointers (Floyd's cycle finding), two-phase: collide, then re-walk from the head.**

## What clues should make me think of it?

- The data structure is a **linked list or a functional graph** (every node has exactly one
  successor) and the question is about **repetition or periodicity** — a cycle, a duplicate, a
  repeating decimal, a sequence that eventually loops.
- You are told **not to modify** the structure **and** to use **O(1) extra space**. Those two
  constraints together eliminate every marking and storing strategy and leave pointer speeds.
- You cannot index into the structure, so binary search and random access are unavailable — you
  can only walk, which means the only free variable is *how fast* you walk.
- The answer is a **structural position** (where the loop starts, which value repeats) rather
  than a count.

## When should I NOT use this pattern?

- **When the graph is not functional** — if a node can have several successors, "the" next step
  is undefined and Floyd's does not apply. Use iterative DFS with a colour array and look for a
  back edge instead.
- **When you need *all* cycles, or the cycle's length and membership as data.** Floyd's gives you
  one entrance cheaply; enumerating cycles is a different problem.
- **When O(n) extra space is genuinely free.** The hash-set version is shorter, easier to get
  right under pressure, and makes about a fifth of the pointer hops. If the interviewer does not
  ask for O(1) memory, offering the set first and Floyd's second is the better answer.
- **When the "list" can be mutated and is single-threaded.** Marking visited nodes is simpler and
  faster; the constraint here is what makes Floyd's necessary.

## Related pattern

*Find the Duplicate Number* (LeetCode 287) is this exact algorithm in disguise: treat the array
as a function `i -> nums[i]`, which makes it a linked list with a guaranteed cycle, and the
duplicate value is the cycle entrance. Recognising that a "find the repeated element in O(1)
space without modifying the array" problem is really this problem is one of the highest-value
pattern transfers in the whole list. *Happy Number* (202) is the same idea on the
digit-square-sum function. The lighter sibling is *Linked List Cycle I* (141), which is phase 1
alone, and the middle-of-the-list trick (`fast` two steps, `slow` one, return `slow`) is the same
machinery used for a different purpose.

---

# 20. Interview Follow-Ups

**"Also return the length of the cycle."**
After the collision, keep one pointer parked and walk the other around until it comes back:
`length = 1; p = slow.next; while p is not slow: p = p.next; length += 1`. That is `c` extra
steps, still O(n) time and O(1) space.

**"Also return the tail length `a`, or the index of the entrance."**
Count the steps in phase 2 — that counter *is* `a`, by Step 4 of section 12. Zero extra cost.

**"Why exactly 2:1? Would 3:1 work?"**
For pure detection, any two distinct positive speeds eventually collide inside a cycle, but the
gap then changes by more than 1 per tick and can step over 0, so you may need several laps and
the collision time is no longer simply a multiple of `c`. Phase 2's derivation depends on
`distance_fast = 2 · distance_slow`, so with 3:1 the collision satisfies `2m ≡ 0 (mod c)` and the
"walk `a` from the head" trick breaks whenever `c` is even. 2:1 is the smallest ratio and the
only one with clean algebra.

**"Can you do it without the second phase?"**
Yes, at the cost of a third pass: after colliding, measure `c` (the follow-up above), then run
two pointers from the head with one starting `c` nodes ahead; they meet at the entrance. Same
complexity, more code, and it is really the same algebra rearranged — but it is a good answer to
give if you have forgotten which pointer resets in phase 2, because it is easier to re-derive.

**"What if it's a graph, not a list?"**
Floyd's needs out-degree 1. For a general directed graph, do an iterative DFS with three colours
(unvisited / on-stack / done); a back edge to an on-stack node reveals a cycle, and the on-stack
segment from that node is the cycle. O(V + E) time, O(V) space.

**"Do it for a sequence defined by a function `f`, where you can only call `f(x)`."**
Identical algorithm with `x -> f(x)` in place of `node -> node.next`. This is the classic use of
Floyd's for cycle detection in pseudorandom generators and in Pollard's rho factorisation.
Brent's algorithm is a variant that uses fewer `f` evaluations by doubling the search window
instead of running a 2× pointer.

---

# 21. Alternative Optimal Approach

**Brent's cycle detection** is the genuinely different alternative worth knowing.

Instead of two pointers moving at different rates, keep one pointer parked and let the other run,
doubling the allowed distance each time: park `tortoise` at a node, let `hare` advance up to
`power` steps looking for `hare is tortoise`; if it does not find it, move `tortoise` to `hare`,
double `power`, and repeat. This finds the cycle length `c` directly, and then the entrance
follows by running two pointers from the head with one `c` steps ahead.

- Time: **O(n)**, same asymptotics, but it makes strictly fewer `next` dereferences than Floyd's
  in practice — the hare never re-walks ground the tortoise already covered.
- Space: **O(1)**, same.

It is worth knowing because it wins whenever *stepping is expensive*: in Pollard's rho, each step
is a modular multiplication, and Brent's fewer evaluations translate directly into a faster
factorisation. For a linked list interview, Floyd's is the right answer — it is shorter, more
widely recognised, and the phase-2 derivation is the thing being tested.

The hash-set solution from section 5 is the other alternative, and it is the right choice when
O(n) memory is acceptable: fewer pointer hops, far less to get wrong under pressure. Name it,
then say why the follow-up rules it out.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Floyd's tortoise and hare — phase 1 collide, phase 2 re-walk from the head
**Brute Force:** Walk the list adding node identities to a set; first repeat is the entrance
**Brute Time:** O(n) time but **O(n) space** — the O(1)-space alternative (re-scan the prefix at
every index) costs O(n²) time
**Bottleneck:** Space, not time: `n` stored references answer one successful "seen before?" query
**Key Insight:** With `a` = tail length and `c` = cycle length, the pointers collide at tick
`m ≡ 0 (mod c)`, so fast's extra distance `m` is a whole number of laps; the collision node's
offset is `(m − a) mod c = (−a) mod c`, i.e. exactly `a` steps short of the entrance — the same
as the head — so two one-step walkers from head and collision point land on the entrance together
**Optimal Algorithm:** Phase 1: `slow += 1`, `fast += 2`, compare **after** moving, break on
identity; no collision → `None`. Phase 2: `entry = head`; while `entry is not slow` step both;
return `entry`
**Optimal Time:** O(n) — about `5n` pointer hops worst case
**Optimal Space:** O(1) — three pointers, no recursion
**Invariant:** In phase 2, after `s` steps `entry` is at distance `s` and `slow` at cycle offset
`((−a) + s) mod c`; while `s < a` one is on the tail and the other on the cycle, so no false match
**Main Edge Case:** `a = 0` (cycle starts at the head) — phase 2 must test before stepping and
return `head` with zero steps
**Main Coding Trap:** Compare **after** moving in phase 1 (else both sit on the head at tick 0)
and **before** moving in phase 2; and use `is`, never `.val ==`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py` files, no
notebooks. Searching by title, by the LeetCode slug `linked-list-cycle-ii`, and by the
normalised filename `126_linked_list_cycle_ii` found nothing to compare against.

If an implementation appears here later, the five things to check it against are: (a) does it run
phase 2 at all, or does it return the phase-1 meeting node, (b) does phase 1 compare *after*
advancing both pointers, (c) does phase 2 compare *before* advancing (so `a = 0` returns the
head), (d) does the loop guard test both `fast` and `fast.next` before the double dereference,
and (e) does every comparison use identity rather than `.val`.
