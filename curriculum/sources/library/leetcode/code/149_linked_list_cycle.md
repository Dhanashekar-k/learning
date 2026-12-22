# Linked List Cycle

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/linked-list-cycle
**Topics:** Hash Table, Linked List, Two Pointers, Floyd's Cycle Finding Algorithm
**Main Pattern:** Fast/slow pointers — Floyd cycle detection (detection only)
**CSV Position:** 149
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We get the head of a singly linked list. Starting at `head` and repeatedly following `next`,
either we eventually hit `None` — the list ends — or we never do, because the pointers loop
back on themselves. Return `True` in the second case and `False` in the first.

That is the entire question. We are not asked *where* the loop starts, *how long* it is, or
*which* nodes are in it. One bit of output.

Details that shape the code:

- **`pos` is not an input.** The statement mentions it only to explain how the judge wires up
  the test list. The function signature is `hasCycle(self, head)` and nothing else. You have to
  discover the loop from the pointers alone.
- **A "repeat" means the same node object, not the same value.** Values live in
  `[-10^5, 10^5]` with up to 10⁴ nodes, so duplicates are not just possible, they are expected.
  `[9, 9, 9]` with no cycle must return `False`. Every comparison here has to be `is`, never `==`.
- **The list may be empty.** `head` can be `None` before you touch anything, so any code that
  starts with `head.next` crashes on a legal input.
- **A cycled list has no end to walk to.** This is the part that makes an "easy" problem
  interesting: the usual linked-list loop `while node is not None` *never terminates* on half
  the inputs. Termination is not a detail you check afterwards; it is the thing being designed.
- **The follow-up asks for O(1) memory,** and that is where the real content is. Detecting a
  repeat with a set takes thirty seconds to describe. Detecting it with two integers' worth of
  state does not.

Constraints: `0 <= number of nodes <= 10^4`, `-10^5 <= Node.val <= 10^5`.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it as "does walking `next` from the head ever revisit a node" — and stress
   **revisit a node**, not revisit a value.
2. Say the empty-list and single-node cases out loud immediately; they are the two inputs that
   crash a careless first draft.
3. Give the set-based answer straight away as a correct baseline, with its cost.
4. Then say what is actually being optimised here: **space, not time.** Both the baseline and
   the final answer are O(n) time. Naming that early stops you from hunting for a faster
   algorithm that does not exist, and points the conversation at the follow-up.

Something you could actually say:

> "So I walk from the head following `next`. If I fall off into `None`, there's no cycle. If I
> don't, there is one — but 'if I don't' isn't something I can wait for, because that walk runs
> forever. So the question is really: how do I notice that I've come back to a node I've already
> stood on? The easy version is to remember every node I've visited in a set and check
> membership — one pass, O(n) time, O(n) space. The values can repeat, so the set has to hold
> the node objects themselves, not the values. Let me write that, and then see whether I can get
> rid of the set, since I suspect that's the interesting half."

---

# 3. Clarifying Questions

- **Am I allowed to modify the list?** (Marking nodes destructively — nulling `next`, or
  stamping a sentinel into `val` — is a real technique and it is worth asking before using it.
  Most interviewers say no, and it is a bad habit regardless.)
- **Can two different nodes hold the same value?** (Yes — this decides `is` vs `==`.)
- **Should an empty list be `False` or an error?** (`False`.)
- **Is the input guaranteed to be a proper singly linked list** — i.e. can I assume every node
  has exactly one `next`, so there is no branching? (Yes; that assumption is what makes the
  two-pointer trick valid at all.)
- **Do you want the O(1)-space version, or is O(n) space acceptable?** (Ask it explicitly; it
  turns the follow-up into part of the conversation instead of a gotcha at minute 25.)

Questions **not** worth asking: whether `pos` is available (the statement says it is not), or
how long the list is in the worst case (it is in the constraints).

**Which constraints actually decide the algorithm:** `n <= 10^4` is small enough that even an
O(n²) approach would probably squeak past the judge — so the constraint on *time* is not what
picks the algorithm here. The **follow-up** does: "could you solve it using O(1) memory" rules
out the hash set and leaves exactly one family of techniques, relative-speed pointers. The
value range `[-10^5, 10^5]` with 10⁴ nodes matters for a different reason: values are not
unique and are not usable as identities, so there is no "mark the value as seen" shortcut, and
no sentinel value you could safely stamp into `val` (every value in range is a legal value a
node might genuinely hold).

---

# 4. What Should I Notice?

### "A node can be reached again by following the next pointer"

The problem literally defines a cycle as *revisiting*. Revisit-detection is duplicate
detection, and the reflex for duplicate detection is a hash set. That reflex gives you a
correct O(n)/O(n) solution in one line of thought — take it, say it, and move on. The reason
this problem is not trivial is that the reflex is exactly what the follow-up forbids.

### The output is a single boolean

We are asked for one bit. Storing 10⁴ node references to produce one bit should feel
disproportionate. Whenever the output is tiny but the baseline's memory is proportional to the
input, ask whether the input can be *streamed* — processed with a fixed amount of state. That
question is what leads to the two-pointer idea.

### The traversal itself might not terminate

Every other linked-list problem you have written ends with `while node:`. Here that loop is an
infinite loop on exactly the inputs you are trying to detect. So the algorithm cannot be
"traverse, then decide" — the decision has to be made *during* the traversal, from a condition
that is guaranteed to trigger. That reframing ("what condition provably fires inside a loop?")
is what makes the meeting-of-two-pointers idea findable rather than magic.

### Node values repeat, and there is no `pos`

There is no identifier to compare, no index, no key. The only distinguishing thing you have is
object identity. So the check has to be `slow is fast`, and the structure is a **functional
graph**: every node has exactly one outgoing edge. In a functional graph, a walk from any start
node is a "rho" shape — a straight tail of length `a` running into a cycle of length `c` —
and it has no other possible shape. That fact is worth saying aloud, because it is what
licenses everything that follows.

### "Could you solve it using O(1) memory?"

O(1) memory means the only state you may carry is a constant number of node pointers. With no
memory of the past, you cannot compare "where I am" to "where I have been". The only thing
left to compare is **one pointer against another pointer** — so the algorithm must involve at
least two walkers, and they must move at different rates, otherwise they never separate and
never learn anything. That chain of reasoning derives the tortoise-and-hare rather than
remembering it.

---

# 5. Brute-Force Approach

## Intuition

Walk the list one node at a time and keep a set of the nodes already visited. Before stepping
onto a node, ask whether it is already in the set. If it is, we have arrived somewhere twice,
which by definition is a cycle. If we fall off the end into `None`, there is no cycle.

The single subtlety: the set must hold the **node objects**, not their values. Python's default
`__hash__`/`__eq__` for a plain class are identity-based, so `node in seen` compares by object
identity and duplicated values cause no false positives. (`id(node)` in a set of ints works
too, and is what you would say in a language where you must be explicit about it.)

## Algorithm

1. Create an empty set `seen`.
2. Set `node = head`.
3. While `node` is not `None`:
4. &nbsp;&nbsp;If `node` is already in `seen`, return `True`.
5. &nbsp;&nbsp;Add `node` to `seen`.
6. &nbsp;&nbsp;Advance `node = node.next`.
7. If the loop exits, return `False`.

## Python Code

```python
from typing import Optional


# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, x):
#         self.val = x
#         self.next = None


class SolutionBruteForce:
    def hasCycle(self, head: Optional[ListNode]) -> bool:
        seen = set()  # holds node OBJECTS, hashed by identity, not by value

        node = head
        while node is not None:
            if node in seen:
                return True
            seen.add(node)
            node = node.next

        return False
```

## Time Complexity

**O(n) expected.** Each iteration does one set membership test, one insert and one pointer
hop — all O(1) expected for identity-hashed objects. How many iterations? If there is no
cycle we visit each of the `n` nodes once and stop. If there is a cycle of length `c` after a
tail of length `a`, the very first node we meet twice is the cycle entrance, reached again at
step `a + c`; since `a + c <= n`, the loop runs at most `n + 1` times. So the walk is bounded
by `n + 1` iterations either way, i.e. O(n).

## Space Complexity

**O(n).** In the no-cycle case every one of the `n` nodes ends up in the set before we return.
The set stores references, not copies, but it is still `n` entries of hash-table slot plus
pointer.

## Why This Approach Is Too Slow / Not Ideal

It is not slow — it is O(n) time, which is asymptotically as good as anything can be here. It
is **wasteful in the wrong dimension**: we build a complete record of every node we have ever
stood on, an `n`-entry structure, in order to emit a single boolean. Concretely, on the maximum
input that is a 10⁴-entry hash table allocated and thrown away to answer yes/no.

That fails the stated follow-up, and in an embedded or kernel context (cycle detection in a
free-list, in a pointer chain, in a filesystem's inode links) it fails for real: you often
cannot allocate memory proportional to the structure you are diagnosing, precisely because the
structure is the thing that is broken.

It is worth noticing the *other* naive option too, because it fails in the opposite direction.
If you refuse to allocate anything, you can still detect a repeat: for each step `t`, re-walk
the first `t` nodes from the head and check whether any of them **is** the node you are
currently standing on. That uses O(1) memory and terminates (the first repeat happens at step
`a + c <= n`), but the re-walks cost `1 + 2 + ... + n`, i.e. **O(n²) time**. So the two obvious
baselines each pay in a different currency — one burns memory, one burns time — and the
interesting question is whether some single technique can avoid both.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Look at the two baselines side by side, because the answer is different for each and the
comparison is what points at the solution.

- The **hash-set** version repeats no traversal at all: every node is touched exactly once.
  Nothing is recomputed. What it repeats is *storage* — it writes down the identity of node 1,
  node 2, ... node n, and then uses at most one of those records.
- The **rescan** version stores nothing but repeats the prefix walk: at step `t` it re-reads
  nodes `0 .. t-1`, which it already read at step `t-1`, and at `t-2`, and so on. Its
  `n(n-1)/2` total node visits are the classic "answer the same membership question from
  scratch, over and over" waste.

The common structure is that both are trying to answer *"have I been here before?"*, and that
question inherently needs a memory of the past — either stored (set) or recomputed (rescan).
There is no third way to answer *that* question cheaply.

So the productive move is not to answer that question faster. It is to **stop asking it.**

## What information do I wish I had?

> "I wish I had a signal that fires if and only if the list is circular — one that I can
> observe from the present state alone, without knowing anything about the past."

Rephrase what a cycle actually is, physically. A cycle is a **closed track**. On a track with an
end, two runners starting together and running at different speeds separate forever: the faster
one leaves and never comes back. On a **closed** track, the faster one keeps lapping and must
eventually run into the slower one from behind.

That is the signal. "The fast walker caught up with the slow walker" is a statement about the
present positions of two pointers. It needs no history. And it is exactly equivalent to
circularity:

- If the fast walker ever coincides with the slow walker at different step counts, the walk has
  reached the same node twice — a cycle exists.
- If the track ends, the fast walker falls off the end and the question is settled the other
  way.

So the wish is granted not by a data structure but by a **second pointer moving at a different
rate**. The past is encoded in the *relative position* of the two pointers instead of in a set.

## What data structure or technique provides that?

**Floyd's tortoise and hare.** Two pointers from the head; `slow` advances one link per step,
`fast` advances two. Loop while `fast` and `fast.next` both exist. After each move, test
`slow is fast`.

Why two-and-one and not, say, three-and-one? Because the *gap closes by exactly one node per
step*, and "exactly one" is what makes the meeting unmissable. Write it out. Once both pointers
are inside the cycle, let `g` be the forward distance from `fast` to `slow` measured along the
cycle — the number of steps `fast` must take to land on `slow` — so `g` is in `{0, 1, ..., c-1}`.
In one iteration `slow` gains 1 and `fast` gains 2, so `fast` closes exactly `2 - 1 = 1` node of
that distance:

```
g_next = (g - 1) mod c
```

Starting from `g`, the sequence is `g, g-1, g-2, ..., 1, 0` — it visits **every** integer down
to zero, so it cannot step over zero. The pointers must land on the same node within `g <= c-1`
further iterations.

With a speed of 3, the gap would close by 2 per step and could jump from 1 to −1 (mod `c`),
skipping the meeting on that lap. It would still meet eventually — after enough laps, when the
parities line up — but the argument stops being one line, and the bound gets worse. Speed 2 is
chosen precisely so that "closes by one" gives a clean proof and a tight bound.

## What complexity does that remove?

It removes both wastes at once:

- The set disappears entirely: **O(n) space → O(1) space** (two pointers, nothing else).
- No prefix is ever re-walked: **O(n²) time → O(n) time**. Slow takes at most `a` steps to
  enter the cycle and at most `c - 1` more to be caught, so the loop runs at most
  `a + c - 1 < n` times, with `fast` doing two hops per iteration — under `3n` pointer
  dereferences in total.

The trade is honest and worth stating: Floyd's does roughly three times as many pointer
dereferences as the set-based walk does, so on a cache-friendly list the set version can be
*faster in wall-clock* while using more memory. We choose Floyd's because O(1) space was the
stated goal, not because it is faster.

---

# 7. Optimal Approach

## Core Idea

Send two pointers from the head. `slow` moves one node per step, `fast` moves two. If `fast`
(or `fast.next`) ever becomes `None`, the list has an end — return `False`. If `fast` ever
lands on the same node object as `slow`, the walk has revisited a node — return `True`.

## Why This Works

The list is a functional graph: each node has exactly one successor. So the walk from `head` is
either a finite path ending in `None`, or a path of length `a >= 0` (the tail) leading into a
cycle of length `c >= 1` which is then repeated forever. There is no third shape.

- **Finite path.** `fast` moves twice as fast, so it reaches the end first, after about `n/2`
  iterations. The guard `fast is not None and fast.next is not None` catches it and we return
  `False`. `slow` is never dereferenced unsafely, because `slow` is always behind `fast` on a
  path `fast` has already proven to be non-`None`.
- **Rho shape.** Once inside the cycle, `fast` can never fall off — every node in the cycle has
  a non-`None` `next` — so the `None` guard never fires and the only way out of the loop is the
  meeting. The gap argument above guarantees that meeting happens.

Both directions of the equivalence hold, which is what makes the boolean correct:
a meeting implies a cycle (the same node was reached at two different step counts), and a cycle
implies a meeting (the gap argument). So the algorithm never lies in either direction.

## Invariant

**After the loop body has executed `t` times, `slow` is the node reached by exactly `t` hops
from `head`, and `fast` is the node reached by exactly `2t` hops from `head`.**

And, once both are inside the cycle, a second invariant carries the proof:

**The forward distance from `fast` to `slow` around the cycle decreases by exactly 1 per
iteration, modulo `c`.**

Two consequences fall out of the first invariant:

- The equality test is only ever performed with `t >= 1`, so `slow is fast` means one node was
  reached at two *different* hop counts (`t` and `2t`, and `t != 2t` for `t >= 1`). That is why
  the check must come **after** the moves — checking before the first move would compare the
  head against itself and report a cycle on every input.
- `2t` hops being legal implies `t` hops are legal, so `slow` never needs its own `None` check.
  Guarding `fast` guards both.

---

# 8. Step-by-Step Optimal Algorithm

1. Set `slow = head` and `fast = head`. (Both at the same place; the check-after-move ordering
   is what stops this from being an instant false positive.)
2. Repeat while **both** `fast is not None` and `fast.next is not None`:
3. &nbsp;&nbsp;Advance `slow` by one: `slow = slow.next`.
4. &nbsp;&nbsp;Advance `fast` by two: `fast = fast.next.next`.
5. &nbsp;&nbsp;If `slow is fast`, return `True`.
6. If the loop condition fails, `fast` ran out of list — return `False`.

Step 2 is doing double duty and deserves to be narrated: `fast is not None` covers the empty
list and the case where `fast` landed exactly on the last node's `next`; `fast.next is not None`
makes the two-hop `fast.next.next` legal. Evaluating them in that order matters, because
Python's `and` short-circuits — swapping them raises `AttributeError` on an empty list.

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
    def hasCycle(self, head: Optional[ListNode]) -> bool:
        slow = head
        fast = head

        # fast moves two links per step, so BOTH links must exist before we move.
        while fast is not None and fast.next is not None:
            slow = slow.next
            fast = fast.next.next
            if slow is fast:  # identity, never ==: values repeat, nodes do not
                return True

        # fast fell off the end, so the list is finite.
        return False
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n).**

*No-cycle case:* `fast` advances two nodes per iteration and the path has `n` nodes, so the
loop runs at most `⌈n/2⌉` times before `fast` or `fast.next` is `None`.

*Cycle case:* write `n = a + c` where `a` is the tail length and `c` the cycle length. `slow`
needs exactly `a` iterations to reach the cycle entrance. At that moment `fast` is somewhere in
the cycle, so the forward gap `g` is at most `c - 1`, and the gap shrinks by exactly one per
iteration, so at most `c - 1` more iterations are needed. Total iterations
`<= a + c - 1 = n - 1`.

Each iteration is a constant number of pointer dereferences and one identity comparison. So the
total is bounded by `n` iterations of O(1) work: **O(n)**, with roughly `3n` dereferences
(`slow` once, `fast` twice, per iteration) in the worst case.

Note that this bound is *worst case*, not expected — unlike the hash-set version, whose O(n) is
expected-case because it depends on hash table behaviour. Floyd's has no hashing and therefore
no probabilistic caveat.

## Space Complexity

**O(1).** Two pointer variables, allocated once. Nothing grows with `n`, nothing is recursive,
so there is no stack cost either.

---

# 11. Why Is This Optimal?

**Time is optimal up to constants,** with a defensible lower bound. Any correct algorithm must
follow pointers from the head, and it cannot conclude "no cycle" without having reached `None`
— which means having visited every node on the path. If an algorithm claimed `False` without
visiting some reachable node `v`, an adversary could set `v.next` to point back at the head:
the algorithm's observations are unchanged, but the answer flips. So Ω(n) pointer traversals
are necessary, and this algorithm does O(n). 

**Space is trivially optimal:** O(1) is the floor, and we hit it.

The honest caveat, so this is not overclaimed: *optimal asymptotically* is not the same as
*fastest in practice*. Floyd's touches each node up to three times and jumps `fast` around in a
memory-unfriendly pattern; the hash-set version touches each node once. On a short list in a
warm cache the set version often wins on the clock while losing on memory. And Brent's
algorithm (section 21) has the same O(n)/O(1) profile as Floyd's with strictly fewer pointer
dereferences. So the right claim is: **this is the standard interview-optimal solution, and it
is asymptotically optimal in both time and space; the constant factor is not the best known.**

---

# 12. Correctness Reasoning

Let `n` be the number of nodes reachable from `head`. Because every node has exactly one
successor, the walk from `head` has exactly one of two shapes: a finite path into `None`, or a
tail of `a >= 0` nodes leading into a cycle of `c >= 1` nodes.

**Soundness — if we return `True`, a cycle exists.**
By the invariant, when the test fires after `t >= 1` iterations, `slow` is the node at hop `t`
and `fast` is the node at hop `2t`, and `t != 2t` because `t >= 1`. So one node object occupies
two distinct positions of the walk. A walk that reaches the same node at two different times
must repeat forever from there — the successor is a function of the node alone — so the list
contains a cycle. Note this argument never uses the rho structure; a meeting is *self-evidently*
proof of a cycle.

**Completeness — if a cycle exists, we return `True`.**
Suppose the shape is tail `a`, cycle `c`. The loop can only exit early via the `None` guard,
and once `fast` is inside the cycle it can never be `None` (every cycle node has a successor).
`fast` is inside the cycle from iteration `⌈a/2⌉` onward, so the guard is permanently satisfied
and the loop cannot exit. Now consider iteration `a`: `slow` sits exactly on the cycle entrance
and `fast` is somewhere in the cycle. Define `g` as the number of forward steps `fast` must take
to reach `slow`, so `0 <= g <= c - 1`. Each further iteration changes `g` to `(g - 1) mod c`,
because `fast` gains two positions and `slow` gains one. Since `g` starts at most `c - 1` and
drops by exactly one, it takes the value `0` after exactly `g` more iterations — it cannot skip
past `0`, because the decrement is `1`, not `2`. When `g = 0` the two pointers are on the same
node and the test returns `True`.

**Termination when no cycle exists.** `fast` advances two nodes per iteration along a path of
`n` nodes, so after at most `⌈n/2⌉` iterations `fast` or `fast.next` is `None` and the loop
exits with `False`.

**No unsafe dereference.** `fast.next.next` is evaluated only when `fast` and `fast.next` are
both non-`None`. `slow.next` is safe because `slow` is at hop `t` while `fast` reached hop `2t`
with `2t >= t`, so every node up to `slow` has a successor that has already been traversed.

**Values are never compared.** The only comparison is `slow is fast`, so two distinct nodes
holding equal values can never be confused for one node.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Empty list | `head = None` | `head.next` raises `AttributeError`; or a loop that assumes at least one node | `fast is None` fails the guard immediately, returns `False` without dereferencing |
| Single node, no cycle | `[1], pos = -1` | Initialising `fast = head.next` then testing before moving | `fast.next is None` fails the guard on entry, returns `False` |
| Single node self-loop | `[7], pos = 0` | Loop never runs, or `slow`/`fast` compared before moving | Guard passes (`fast.next` is the node itself), one iteration puts both on that node, `slow is fast` → `True` |
| Cycle of length 1 at the end of a tail | `[1,2,3,4,5], pos = 4` | Assuming the meeting takes several laps | `g` is already `0` when `slow` arrives (`c - 1 = 0`), so they meet on that very iteration |
| Duplicate values, no cycle | `[9,9,9,9,9], pos = -1` | Comparing `slow.val == fast.val` → false positive `True` | Comparison is `slow is fast`, object identity, so equal values are irrelevant |
| Whole list is one cycle (`a = 0`) | `[1,2,3,4], pos = 0` | Code that assumes a non-empty tail before the cycle | `slow` is already in the cycle at iteration 0; the gap argument needs `a >= 0`, not `a >= 1` |
| Odd vs even length without a cycle | `[1,2,3]` and `[1,2,3,4]` | Guarding only `fast is not None` (crashes on odd) or only `fast.next is not None` (crashes on even) | Both conditions are checked, short-circuited left to right |
| Maximum size | 10⁴ nodes, cycle at index 5000 | O(n²) rescan approach times out; a recursive walk hits Python's ~1000-frame recursion limit | Iterative, at most `n - 1` iterations, constant memory |

---

# 14. Dry Run the Optimal Solution

`head = [3, 2, 0, -4]` with the tail linked back to index 1 — so tail length `a = 1`, cycle
length `c = 3` over nodes `B(2) → C(0) → D(-4) → B`. Label the nodes `A B C D`.

| iter | guard `fast`/`fast.next` | slow after move | fast after move | `slow is fast`? | gap `fast→slow` |
| ---: | ------------------------ | --------------- | --------------- | --------------- | --------------- |
| — (init) | — | A (hop 0) | A (hop 0) | not tested yet | — |
| 1 | A, B — ok | B (hop 1) | C (hop 2) | no | 2 |
| 2 | C, D — ok | C (hop 2) | B (hop 4) | no | 1 |
| 3 | B, C — ok | D (hop 3) | D (hop 6) | **yes → True** | 0 |

Notice the gap column: `2 → 1 → 0`, decreasing by exactly one per iteration, exactly as the
proof predicts. `slow` entered the cycle at iteration 1 with `g = 2 <= c - 1 = 2`, and they met
`g = 2` iterations later.

Now the same trace on a list with no cycle, `[1, 2, 3]`:

| iter | guard | slow after move | fast after move | `slow is fast`? |
| ---: | ----- | --------------- | --------------- | --------------- |
| 1 | node1, node2 — ok | node2 | node3 | no |
| 2 | node3, `None` — **fails** | — | — | loop exits → `False` |

That second row is the case that crashes any version guarding only `fast is not None`: `fast`
is a real node, but `fast.next` is `None`, so `fast.next.next` would raise.

---

# 15. How I Would Explain This While Coding

> "The baseline is a set of visited nodes — one pass, O(n) time, O(n) space, and it has to hold
> node objects rather than values because values repeat. That's correct but it spends `n`
> memory to produce one boolean, and the follow-up asks for constant space, so let me get rid
> of the set.
>
> The trick is to stop asking 'have I been here before', which needs history, and instead ask a
> question about the present. Two runners on a track: if the track has an end, the faster one
> reaches it and we're done. If the track is a loop, the faster one laps the slower one and they
> collide. So I'll run `slow` one node at a time and `fast` two.
>
> The loop condition has to check `fast` and `fast.next`, in that order, because `fast` takes two
> hops and both links must exist — and Python short-circuits, so the order protects me on an
> empty list. Then I move both and compare with `is`, not `==`. Comparing after moving matters:
> they both start on the head, so if I compared first I'd return `True` for every input.
>
> Why they're guaranteed to meet: once both are in the cycle, `fast` closes the gap by exactly
> one node per step, since it gains two and `slow` gains one. A quantity that starts at most
> `c-1` and decreases by exactly one has to hit zero — it can't jump over it. So they meet
> within `c-1` steps of `slow` entering the loop. Overall that's under `n` iterations, O(n) time
> and O(1) space."

---

# 16. How I Should Code It in an Interview

1. Handle nothing specially at the top. Resist writing `if not head: return False` — the loop
   guard already covers it, and saying *why* it covers it is a better signal than adding the
   line.
2. `slow = head` and `fast = head`. Say out loud that they start together and that the equality
   test therefore has to come after the first move.
3. Write the guard as `while fast is not None and fast.next is not None:` — both parts, in that
   order.
4. Move `slow` first, then `fast`. (Order between the two moves does not affect correctness
   here, but writing `slow` first keeps the narration "one step, then two steps" aligned with
   the code.)
5. Compare with `is`. Say the word "identity" while you type it.
6. `return False` after the loop.

Order-of-operations traps that actually bite in this problem:

> **Compare after moving, never before.** With `slow = fast = head`, a `while slow is not fast`
> loop or an `if slow is fast` placed before the two assignments returns `True` on
> `[1]` — on every input, in fact.

> **Guard both `fast` and `fast.next`, in that order.** Only `fast is not None` crashes on
> `[1, 2, 3]` (odd length, `fast` lands on the last node with `fast.next` `None`). Only
> `fast.next is not None` crashes on `[1, 2]` and on `head = None`. Writing `fast and fast.next`
> is fine in Python but slightly sloppy: a node whose `val` is `0` is still truthy because
> `ListNode` defines no `__bool__`, so it works — but `is not None` says what you mean.

> **`is`, not `==`.** With the standard `ListNode` (no `__eq__` defined) the two happen to
> behave identically, so this bug will not show up on LeetCode. It will show up the moment
> someone adds `__eq__` to the node class, and an interviewer may well ask what happens then.
> Use `is` and be able to explain why.

There is a variant that starts `slow = head`, `fast = head.next` and tests **before** moving,
looping `while slow is not fast`. It is correct, and it is what Brent's algorithm uses, but it
needs its own `head is None` guard and reads less obviously. Pick the symmetric-start version;
it has one fewer special case.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
head = None
Expected: False
The empty list. Catches any dereference of head before the loop guard, and catches a guard
written as `fast.next is not None and fast is not None` (wrong order — raises here).
```

```text
head = [1], pos = -1   (single node, next = None)
Expected: False
Catches `fast = head.next` initialisations that then test equality before moving, and catches a
loop guard that only checks `fast is not None`.
```

```text
head = [7], pos = 0   (single node pointing at itself)
Expected: True
The smallest possible cycle, c = 1, a = 0. Catches a loop that never executes its body and
catches an off-by-one in "advance then compare".
```

```text
head = [9,9,9,9,9], pos = -1
Expected: False
Five equal values, no cycle. Catches `slow.val == fast.val` used in place of `slow is fast` —
that version reports True immediately.
```

```text
head = [1,2,3], pos = -1
Expected: False
Odd length with no cycle. This is the specific input where `fast` ends on the last node and
`fast.next.next` raises AttributeError if fast.next is not guarded.
```

```text
head = [1,2,3,4,5], pos = 4   (tail of 4 into a self-loop on the last node)
Expected: True
Long tail, cycle of length 1. Catches an implementation that assumes the meeting happens only
after several laps, or that bounds the loop by some fixed number of iterations.
```

---

# 18. Common Interview Mistakes

- **Testing `slow is fast` before the pointers move.** They both start at `head`, so the answer
  is `True` for every input including a single node with `next = None`. This is the single most
  common bug here.
- **Guarding only one of `fast` / `fast.next`.** Half the lengths crash. Which half depends on
  which check you dropped, which is why the two tests `[1,2,3]` and `[1,2]` are both worth
  running.
- **Comparing values instead of identities.** `slow.val == fast.val` returns `True` on
  `[1,1]` with no cycle. The values are explicitly allowed to repeat.
- **Walking with `while node.next is not None`** out of habit and hanging forever on a cyclic
  input. Remember that on this problem the ordinary traversal loop is an infinite loop.
- **Counting steps against the constraint** — "if I've taken more than 10⁴ steps there must be
  a cycle." It passes the judge and it is a legitimate engineering hack in a pinch, but it is
  not an algorithm: it hard-codes an input bound into the logic and breaks the moment the list
  is longer. Mention it as a hack if you like; do not present it as the answer.
- **Destroying the list to mark it** — setting `node.val` to a sentinel, or nulling `next`
  behind you. There is no safe sentinel (every value in `[-10^5, 10^5]` is legal) and mutating
  an input you were only asked to inspect is the kind of thing that fails code review even when
  it passes tests.
- **Recursing** to walk the list. 10⁴ nodes blows Python's default ~1000-frame recursion limit,
  and on a cyclic list it recurses forever.
- **Asserting "they meet" without being able to say why.** For an Easy problem the code is not
  what is being tested. Being able to produce the one-line gap argument on demand is.

---

# 19. Pattern Recognition

## Main Pattern

**Fast/slow pointers (Floyd cycle detection) on a functional graph — detection half only.**

## What clues should make me think of it?

- The structure is a **functional graph**: every state has exactly one successor. Linked lists
  are the obvious case, but so is any repeated deterministic function `x -> f(x)` — digit-square
  sums, `nums[i] -> nums[nums[i]]` indexing, pseudorandom generators, hash chains.
- You are asked whether a walk **repeats**, and the natural traversal **may not terminate**.
- The follow-up (or the environment) demands **O(1) extra memory** while the obvious answer uses
  a set. That combination is nearly a signature for two-pointer relative motion.
- You need to compare "where I am" against "where I have been" but cannot afford to store
  "where I have been".

## When should I NOT use this pattern?

- **General directed graphs**, where a node can have several outgoing edges. The rho-shape
  argument dies immediately — there is no single "the walk". Use DFS with white/grey/black
  colouring (see problem 13, *Course Schedule*) or Kahn's algorithm.
- **When you may allocate.** If O(n) memory is fine and you also need extra information —
  which nodes are in the cycle, how many nodes precede it, the full visit order — a set or dict
  gives you all of that for free while Floyd's gives you none of it.
- **When the "next" relation is expensive** (a network hop, a disk seek). Floyd's dereferences
  each node up to three times; the set version once. Then memory is the cheap resource and you
  should spend it.
- **Doubly linked lists with a trustworthy `prev`**, where a corrupt `next` chain can often be
  diagnosed by a single `prev`/`next` consistency check instead.

## Related pattern

The direct sequel is **problem 126, *Linked List Cycle II***, which asks for the node where the
cycle begins. It reuses this exact loop as its phase one, then adds a second phase — reset one
pointer to the head and advance both one step at a time until they meet again — which requires
proving the `a ≡ (c - b) mod c` relation between tail length and meeting point. That algebra is
the *only* thing this problem does not need. Detection needs "they meet"; location needs "where
they meet".

The same machinery, one abstraction level up, solves **problem 202, *Happy Number*** (iterate
digit-square-sum and detect a loop) and **LC 287, *Find the Duplicate Number*** (treat
`i -> nums[i]` as a linked list and find the cycle entrance). Recognising that a sequence
defined by repeated application of a function *is* a linked list is what makes those problems
easy.

---

# 20. Interview Follow-Ups

**"Can you do it in O(1) space?"**
That is the version already written. The whole point of the two-pointer construction is that the
history lives in the *relative* position of the pointers rather than in a set.

**"Now return the node where the cycle starts."**
LC 142 / problem 126. Keep phase one unchanged. After the meeting, put one pointer back at the
head, leave the other at the meeting point, and step both one node at a time; they meet at the
entrance. The proof: `slow` walked `a + b` steps where `b` is the offset of the meeting point
into the cycle, `fast` walked twice that, and the difference `a + b` must be a whole number of
laps, giving `a ≡ (c - b) mod c` — which is exactly the number of steps from the meeting point
forward to the entrance.

**"How long is the cycle?"**
Once the pointers have met, freeze one and walk the other forward, counting, until it returns
to the frozen node. That count is `c`. O(c) time, O(1) space.

**"What if I'm allowed to modify the list?"**
Then you can reverse the list in place from the head: if the list is cyclic you end up back at
the head, and if not you end at the old tail. It is O(n)/O(1) and it is a genuinely cute trick
— but it corrupts the input, so you must reverse it back, and it is unusable when other threads
can see the list. Worth naming, not worth choosing.

**"What if `next` could point to one of several successors?"**
Different problem entirely — a general directed graph. Cycle detection there is DFS with a
recursion stack (grey set), O(V + E) time and O(V) space, and there is no O(1)-space trick.

**"The values are guaranteed distinct — does that help?"**
Only marginally: it would let you use a set of values instead of a set of nodes, which changes
nothing asymptotically. It does not help the O(1)-space version at all.

**"Can you detect a cycle in a stream where you can't rewind?"**
No — Floyd's needs two independent read heads over the same sequence. With a single
non-rewindable pass, cycle detection provably requires storing state proportional to the cycle
length. This is a good question to ask back, because it exposes exactly which property of a
linked list the algorithm depends on: random re-entry via stored pointers.

---

# 21. Alternative Optimal Approach

**Brent's cycle detection ("teleporting tortoise").**

Same O(n) time and O(1) space as Floyd's, but with fewer pointer dereferences, which makes it
the better choice when following `next` is expensive.

The idea: instead of two pointers moving at different speeds, keep the tortoise **still** and
let the hare run. Give the hare a budget — 1 step, then 2, then 4, then 8 — and when the budget
runs out without a collision, teleport the tortoise to wherever the hare is and double the
budget. Because the budget eventually exceeds the cycle length `c`, and because after a teleport
the tortoise is guaranteed to be inside the cycle, some power-of-two run is long enough for the
hare to lap all the way back to the stationary tortoise.

```python
class SolutionBrent:
    def hasCycle(self, head: Optional[ListNode]) -> bool:
        if head is None:
            return False

        power = 1       # current teleport budget: 1, 2, 4, 8, ...
        length = 1      # links walked since the tortoise last teleported
        tortoise = head
        hare = head.next

        while hare is not None and tortoise is not hare:
            if length == power:      # budget spent: teleport tortoise to the hare
                tortoise = hare
                power *= 2
                length = 0
            hare = hare.next
            length += 1

        return hare is not None
```

- Time: **O(n)** — the hare advances one link per iteration and the total number of iterations
  is bounded by `a + c` rounded up to the next power of two, which is `O(a + c) = O(n)`.
- Space: **O(1)** — two pointers and two integers.
- Dereferences: the hare walks the list once per phase and the tortoise never walks at all, so
  it does roughly `n` hops where Floyd's does roughly `3n`. It also computes the exact cycle
  length `c` as a by-product (it is the value of `length` when they meet).

Why Floyd's is still the right interview answer: it is four lines, the meeting proof is one
sentence, and it extends directly to *Cycle II*. Brent's is worth knowing as the answer to "can
you do better than 3n dereferences?" — a question that comes up when the pointer chase is I/O.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Fast/slow pointers — Floyd cycle detection on a functional graph
**Brute Force:** Walk the list, keep a set of visited node objects, return `True` on a repeat
**Brute Time:** O(n) expected time, O(n) space — plus a memory-free O(n²) rescan variant
**Bottleneck:** Not time — *space*. Storing `n` node identities to emit one boolean, because
"have I been here before?" needs a memory of the past
**Key Insight:** Stop asking about the past. Two walkers at different speeds on a closed track
must collide; on an open track the faster one falls off the end
**Optimal Algorithm:** `slow += 1`, `fast += 2` each iteration; guard `fast` and `fast.next`;
return `True` when `slow is fast`, `False` when `fast` runs out
**Optimal Time:** O(n) worst case — at most `a + c - 1 < n` iterations
**Optimal Space:** O(1)
**Invariant:** After `t` iterations `slow` is at hop `t` and `fast` at hop `2t`; inside the
cycle the forward gap `fast → slow` shrinks by **exactly one** per iteration, so it cannot skip
zero
**Main Edge Case:** `head = None` and `[1]` with `next = None` — the guard must cover both
without a special case
**Main Coding Trap:** Compare `slow is fast` **after** both moves, and use `is`, not `==`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — there are no source directories and no
Python, Java, C++ or notebook files anywhere in it. Searching by problem title, by the LeetCode
slug `linked-list-cycle`, and by the normalised filename `141` / `149_linked_list_cycle`
returned nothing to audit.

If an implementation shows up here later, four things are worth checking it against: (a) does
the loop guard test **both** `fast` and `fast.next`, in that order; (b) is the meeting test
performed **after** the pointers move rather than before; (c) is it comparing node identity
(`is`) rather than `.val`; and (d) does it avoid mutating the input list or hard-coding the
10⁴ constraint as a step counter — both of which pass the judge while being wrong as code.
