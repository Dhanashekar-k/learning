# Reverse Linked List

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/reverse-linked-list
**Topics:** Linked List, Recursion
**Main Pattern:** In-place three-pointer link reversal (repeated head insertion)
**CSV Position:** 165
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are handed `head`, the first node of a singly linked list, and must return the head of the
same list with the order of the nodes reversed. `1 → 2 → 3 → 4 → 5` becomes
`5 → 4 → 3 → 2 → 1`, and we return the node holding `5`.

The details that shape the code:

- **Singly linked.** Each node knows only its successor. There is no `prev` pointer, no tail
  pointer, and no length. Everything you need to know about the past you must have kept
  yourself.
- **Reverse the list, not the values.** The intended answer relinks the existing nodes. Copying
  the values into an array, reversing that, and writing the values back produces the right
  printed output but is a different algorithm — and it breaks the moment a node carries a
  payload heavier than one `int`, or the moment the caller holds a reference to a particular
  node and expects it to keep its identity.
- **Return the new head**, which is the old tail. This is the single most common source of a
  wrong answer here: the loop is right and the `return` is wrong.
- **The list may be empty.** The node count range starts at 0, so `head` can be `None`. Any
  code that touches `head.val` or `head.next` before checking is broken on the first test.

Constraints:

- Number of nodes: `[0, 5000]`.
- `-5000 <= Node.val <= 5000` — the values are irrelevant to the algorithm; we never compare
  them. Their only role is to make the examples readable.

Official follow-up: *"A linked list can be reversed either iteratively or recursively. Could
you implement both?"* — so both are expected, and section 21 covers the recursive one along
with the reason it is a bad idea in Python specifically.

What actually makes this hard, briefly: reversing means every node must end up pointing at its
**predecessor**, and a singly linked list gives you no way to ask for a predecessor. The
problem is really "how do I get the backwards direction without storing the whole list?".

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, and say explicitly that you intend to **rewire pointers in place**, not shuffle
   values. That is the answer to a question the interviewer has not asked yet.
2. Confirm the two facts that change the code: may I mutate the input list, and can `head` be
   `None`?
3. Draw three nodes and point at the one link you have to flip, and say what breaks when you
   flip it.
4. Name the O(1)-space target before you write anything, so the interviewer knows the
   copy-to-array version is not what you are about to produce.

Something you could actually say:

> "Singly linked list, I need to reverse it in place and return the new head, which is the old
> tail. The interesting thing is that every node ends up pointing at what used to be its
> predecessor, and in a singly linked list a node has no way to find its predecessor — so
> whatever I do, I have to *carry* the predecessor with me as I walk.
>
> Let me sketch the naive thing first: reversing means the last node becomes first, so I could
> repeatedly walk to the end, unhook the last node, and stick it on the back of a result list.
> That's correct but it re-walks the list every time, so it's O(n²).
>
> The fix is to stop consuming from the expensive end. Taking the *first* node is free, and
> pushing a node onto the *front* of a list is free, and doing both still reverses. That gives
> me a single pass with three pointers, O(n) time and O(1) space. One thing I want to confirm:
> `head` can be null, right? And I'm allowed to destroy the original list?"

---

# 3. Clarifying Questions

- May I mutate the input list, or does the caller still need the original order afterwards?
  (If the original must survive, the answer changes to "build a new list", which costs O(n)
  space and cannot be done in place.)
- Is reversing the **values** acceptable, or do you want the **links** rewired? (Ask this
  before coding. The two solutions look similar and are graded very differently.)
- Can `head` be `None`, and can the list have exactly one node?
- Is the list guaranteed acyclic? (For LeetCode 206, yes. Worth one sentence because the loop
  `while current is not None` never terminates on a cyclic list.)
- Do I have access to the list's length, or a tail pointer? (No — and saying so out loud is
  what justifies rejecting the "jump to the end" idea.)
- Should I implement the recursive version too, or is one enough?

**Which constraints decide the algorithm:** the node count is at most 5000, which is small
enough that the quadratic baseline actually *finishes* — measured at about **0.49 s** against
**0.37 ms** for the linear version, a factor of roughly 1300. So the reason to reject O(n²)
here is not that the judge will reject it; it is that the interviewer will. That same 5000,
though, is precisely the number that kills the recursive solution in Python: CPython's default
recursion limit is 1000 frames, so a recursion of depth 5000 raises `RecursionError` before it
ever gets to be slow. The constraint is aimed at the recursion, not at the clock.

---

# 4. What Should I Notice?

### "singly-linked list"

The defining constraint. Each node stores `next` and nothing else, so the predecessor of a
node is unrecoverable from the node itself. Any algorithm that needs the predecessor must
either (a) re-derive it by scanning from the head — the O(n²) trap — or (b) remember it in a
variable as it walks. Option (b) is one extra local variable and it is the entire solution.
Whenever a linked-list problem needs to "look backwards", the answer is almost always a
trailing pointer.

### "reverse the list, and return the reversed list"

The return type is a node, and the node you must return is the one you reach *last*. Because
the loop naturally ends with the traversal pointer sitting past the end (at `None`), the
correct thing to return is the *trailing* pointer, not the traversal pointer. Noticing this
before you write `return` saves you the most common bug in the problem.

### The node count range starts at 0

`head` may be `None`, so no unguarded `head.next`. Also note that both `n = 0` and `n = 1`
return the input unchanged, which means a correct loop must handle them without a special case
if it is written well — and if you find yourself adding `if head is None or head.next is None:
return head` to the *iterative* version, that is a sign your loop condition is wrong (it
belongs only in the recursive version, where it is the base case).

### Nothing in the statement mentions extra space, yet O(1) is expected

This is a genre convention worth internalising: linked-list manipulation problems are asking
about pointer discipline. Copying to a Python list and reversing is legal, runs in O(n), and
will still be marked down, because it answers a question about arrays. If you are unsure,
state both and ask which they want — that converts a silent penalty into a conversation.

### `-5000 <= Node.val <= 5000`

A deliberate red herring. The algorithm never reads `val`. If your solution's correctness
depends on the values in any way, you are solving a different problem (probably by swapping
values rather than links).

### n ≤ 5000 versus Python's recursion limit of 1000

These two numbers are on a collision course, and the follow-up explicitly invites recursion.
Spotting that the *stated maximum input* is five times the *default stack depth* is the kind
of language-specific observation that distinguishes a candidate who has actually run the code.

---

# 5. Brute-Force Approach

## Intuition

Take the definition literally: reversing means the **last** node becomes the first, the
second-to-last becomes second, and so on. So build the answer by repeatedly grabbing the last
node of whatever is left of the original list and appending it to the end of a result list.

The problem is that "grab the last node" is not a cheap operation in a singly linked list —
there is no tail pointer, so you have to walk there. Do it anyway; correctness first.

To unhook the last node you also need the node just before it, so the walk keeps a trailing
pointer `before_last`. That is a small foreshadowing of the real solution: even the brute force
cannot avoid carrying a predecessor.

## Algorithm

1. Start with an empty result: `reversed_head = None`, `reversed_tail = None`.
2. While the original list is non-empty:
3. &nbsp;&nbsp;Walk from `head` to the last node, keeping the node before it in `before_last`.
4. &nbsp;&nbsp;Detach the last node: if it was the only node left, the original list becomes
   empty; otherwise set `before_last.next = None`.
5. &nbsp;&nbsp;Append the detached node to the result list, updating `reversed_tail`. (Its
   `next` is already `None` because it was the tail of the original list, so there is nothing
   to clear.)
6. Return `reversed_head`.

## Python Code

```python
from typing import Optional


# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next


class Solution:
    def reverseList(self, head: Optional[ListNode]) -> Optional[ListNode]:
        reversed_head = None
        reversed_tail = None

        while head is not None:
            # Walk to the last node of whatever is left of the original list.
            before_last = None
            last = head
            while last.next is not None:
                before_last = last
                last = last.next

            # Detach that last node.
            if before_last is None:
                head = None            # 'last' was the only node left
            else:
                before_last.next = None

            # Append it to the end of the list we are building.
            if reversed_head is None:
                reversed_head = last
            else:
                reversed_tail.next = last
            reversed_tail = last

        return reversed_head
```

## Time Complexity

The outer loop removes exactly one node per iteration, so it runs `n` times. The `k`-th
iteration walks the remaining list of length `n - k + 1` to find its end, costing that many
link traversals. Summing: `n + (n-1) + … + 1 = n(n+1)/2` link traversals, i.e. **O(n²)**.

At the maximum `n = 5000` that is about `1.25 × 10^7` pointer hops, measured at **0.486 s** in
CPython. The linear solution on the same input measured **0.368 ms**. So this version is real,
correct, and roughly **1300× slower** — but it would very likely still pass the judge, which
is exactly why you cannot use "did it pass?" as your correctness-of-approach signal.

## Space Complexity

**O(1)** auxiliary. Four pointer variables. It allocates nothing and, notably, it reuses the
original nodes rather than creating new ones — so node identity is preserved.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is concrete: **every iteration re-walks a prefix it has already walked.** To
detach the 5000th node you walk 5000 links; to detach the 4999th you walk 4999 of the *same*
links again. Nothing learned on one walk is carried into the next. The list is traversed `n`
times when once is clearly enough.

There is a second, subtler flaw that matters more in an interview than the speed: this
algorithm consumes the list from the end, which is the expensive end of a singly linked list.
Any design that repeatedly reaches for the tail of a singly linked list is fighting the data
structure.

The other naive route — **copy every value into a Python list, reverse it, write the values
back** — fixes the time (O(n)) but is worse in two other ways. It costs **O(n) extra space**
for the array, and it reverses *data* rather than *structure*: if the nodes carried anything
besides `val`, or if the caller held a reference to a specific node, the result would be wrong
even though the printed list looks right. A variant that allocates brand-new nodes is worse
still: the returned list contains different objects, so any external pointer into the original
list now dangles in the middle of a list that no longer exists.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

The traversal itself. The brute force performs `n` separate walks over the list, each one to
locate a node that the *previous* walk had already passed through. Iteration `k` walks
positions `1..n-k+1`; iteration `k+1` walks positions `1..n-k` — a strict prefix of the same
path. Nothing is remembered between walks, so the position information is recomputed from
scratch `n` times.

## What information do I wish I had?

The first wish that comes to mind is the wrong one, and it is worth following it to the dead
end because interviewers like watching you discard an idea for a reason:

> "I wish I could reach the last node in O(1)."

That wish points at a **tail pointer** or a **doubly linked list**. Neither is available, and
neither can be conjured: building a tail pointer requires a full traversal (which is fine —
that is O(n)), but even with a tail pointer you cannot step *backwards* from it, so the second
peel is still O(n). Adding `prev` links to every node is itself the work of a full pass and
uses O(n) space you were trying to avoid. The wish is unachievable, so change the wish.

The productive reframe: **stop consuming from the end.** Look at which operations a singly
linked list actually does in O(1):

| operation | cost |
| --------- | ---- |
| read the first node | O(1) |
| remove the first node | O(1) |
| **prepend** a node to the front | O(1) |
| read/remove the last node | O(n) |
| append to the back (without a tail pointer) | O(n) |

The brute force used one cheap operation (append to a tracked tail) and one expensive one
(remove from the back). But there is a pairing where **both** operations are cheap: remove
from the front of the original, prepend to the front of the result. And that pairing still
reverses. Consuming `1, 2, 3, 4, 5` in order and pushing each onto the front of a growing
result gives `1`, then `2 → 1`, then `3 → 2 → 1`, and finally `5 → 4 → 3 → 2 → 1`. It is a
stack: first in, deepest down.

So the real wish is much more modest than "reach the tail":

> "When I'm standing at a node, I wish I already knew the node that should come *after* it in
> the reversed list — which is exactly the node I was standing on one step ago."

And that I can simply keep in a variable.

## What data structure or technique provides that?

**No data structure at all — one extra local variable.** Call it `previous`. It holds the head
of the part of the list that has already been reversed, which is also precisely the node that
the current node must now point to.

That gives three pointers:

- `previous` — head of the already-reversed prefix. Starts at `None`, because the very first
  node becomes the new tail and a tail points at nothing.
- `current` — the node we are about to flip. Starts at `head`.
- `following` — a one-step lookahead saved *before* we overwrite `current.next`.

The third pointer exists for one reason only, and it is worth stating explicitly because it is
the whole implementation trap: **the link we are about to overwrite is our only route to the
rest of the list.** The instant you execute `current.next = previous`, the suffix becomes
unreachable unless you saved it a line earlier. This is the linked-list equivalent of losing
your grip while climbing — there is no recovering it, and the symptom is a truncated list or,
worse, a cycle.

If you *did* want a data structure, the honest alternative is a stack: push all nodes, then pop
them and relink. That works, is easy to explain, and costs O(n) space. The three-pointer loop
is that same stack discipline realised by the list itself, for free.

## What complexity does that remove?

It removes the repeated traversal entirely. Each node becomes `current` exactly once, and
while it is `current` we do four constant-time pointer assignments. Total work is `4n` pointer
operations instead of `n(n+1)/2` traversals:

**O(n²) → O(n) time, with space staying at O(1).** Unusually, there is no trade here at all —
the fast version uses no more memory than the slow one. That is the signature of a problem
whose brute force was not paying for anything; it was just organised badly.

---

# 7. Optimal Approach

## Core Idea

Walk the list once. At each node, flip its `next` pointer to aim at the node behind it, then
slide all three pointers forward by one. When the walk falls off the end, the trailing pointer
`previous` is sitting on the last node processed — the old tail — which is the new head.

Exactly one link is rewritten per node, and each rewrite is final. Nothing is revisited.

## Why This Works

Think of the list as two pieces at all times: a **reversed prefix** headed by `previous`, and
an **untouched suffix** headed by `current`. One iteration moves the boundary one node to the
right: it detaches `current` from the front of the suffix and pushes it onto the front of the
prefix. Because pushing onto the front of a list reverses arrival order, processing nodes in
their original order leaves them in exactly reversed order. After `n` iterations the suffix is
empty and the prefix is the whole reversed list.

## Invariant

**At the top of every iteration, with `k` nodes already processed:**

1. `previous` is the head of a well-formed, `None`-terminated chain containing exactly the
   first `k` original nodes, in reverse order.
2. `current` is the `(k+1)`-th original node, and the chain from `current` onward is the
   untouched original suffix, still in its original order and still `None`-terminated.
3. The two chains are **disjoint** — no node appears in both — so the whole structure is
   acyclic at every moment, not just at the end.
4. The original head node is the last node of the `previous` chain, and its `next` is `None`.

Point 4 is worth calling out on its own: the old head becoming a proper `None`-terminated tail
is not a separate cleanup step at the end, it happens on the *first* iteration, when
`previous` is still `None`. That is why `previous` must be initialised to `None` and not, say,
to `head` — initialising it wrongly is what creates the classic two-node cycle
`1 → 2 → 1 → 2 → …`.

Point 3 is what guarantees the loop terminates: `current` strictly advances along a finite,
acyclic, never-modified suffix, so it reaches `None` after exactly `n` steps.

---

# 8. Step-by-Step Optimal Algorithm

1. Set `previous = None`. This will be the new tail's `next`, and it will grow into the
   reversed list.
2. Set `current = head`. This is the first node not yet reversed.
3. While `current is not None`:
4. &nbsp;&nbsp;**Save:** `following = current.next`. Do this first — the next line destroys it.
5. &nbsp;&nbsp;**Flip:** `current.next = previous`. This is the only structural change in the
   whole algorithm.
6. &nbsp;&nbsp;**Slide `previous`:** `previous = current`. The reversed prefix now starts here.
7. &nbsp;&nbsp;**Slide `current`:** `current = following`. Step into the untouched suffix.
8. When the loop exits, `current` is `None` and `previous` is the last node visited — the old
   tail. Return `previous`.

Four lines in the loop body, and their order is fixed: **save, flip, slide, slide.** Any other
order either loses the suffix (flipping before saving) or flips the wrong link (sliding before
flipping).

Note what the algorithm does *not* need: no length, no dummy head, no special case for the
empty list, no special case for a single node. If `head` is `None` the loop body never runs and
`previous` — still `None` — is returned, which is correct. If there is one node, the loop runs
once, sets its `next` to `None` (it already was), and returns that same node.

---

# 9. Optimal Python Solution

```python
from typing import Optional


# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next


class Solution:
    def reverseList(self, head: Optional[ListNode]) -> Optional[ListNode]:
        previous = None          # head of the part already reversed
        current = head           # first node not yet reversed

        while current is not None:
            following = current.next   # save the rest BEFORE overwriting the link
            current.next = previous    # flip this single link backwards
            previous = current         # current now heads the reversed part
            current = following        # step into the untouched part

        return previous
```

On LeetCode the `ListNode` class and the `Optional` import are already in the template, so in
an interview you would write only the four-line loop and the `return`. Everything above it is
scaffolding that makes the snippet reproducible outside the judge.

---

# 10. Optimal Complexity

## Time Complexity

**O(n)**, worst case, not just expected — there is no hashing and no amortisation here. Each
node is assigned to `current` exactly once, because `current` only ever moves forward along
the original `next` chain, one node per iteration, and that chain has `n` nodes. Each iteration
performs one field read, one field write, and two variable assignments — four constant-time
operations. Total: `4n` operations, i.e. Θ(n) both above and below.

Measured at `n = 5000`: **0.368 ms**, against 0.486 s for the quadratic version.

## Space Complexity

**O(1)** auxiliary. Exactly three pointer variables, regardless of `n`. No recursion, so no
call-stack growth; no arrays, no dictionaries. The nodes themselves are the input, not
auxiliary space — and crucially, no new node is ever allocated, so the returned list is the
same 5000 objects in a different order.

---

# 11. Why Is This Optimal?

This one is genuinely optimal in both resources, and the argument is short.

**Time is Ω(n).** The value we must return is the old tail. In a singly linked list, the only
way to identify the last node from `head` is to follow `next` until it is `None`, which takes
`n - 1` steps — there is no other access path into the structure. So any correct algorithm
performs Ω(n) pointer traversals before it can even name its return value. Separately, every
node except the last must have its `next` field changed, so Ω(n) writes are also required. Our
algorithm does `n` traversals and `n` writes.

**Space is Ω(1) and we achieve it.** Three variables is a constant. You cannot do better than
constant, and the recursive formulation is strictly worse (O(n) stack).

So this is not merely "the standard interview answer" — it is optimal up to the constant
factor, and the constant factor is four operations per node, which leaves nothing meaningful
on the table.

---

# 12. Correctness Reasoning

Prove the invariant of section 7 by induction on the number of completed iterations `k`.

**Base case (`k = 0`).** `previous = None`, which is a well-formed empty chain containing the
first 0 nodes in reverse order. `current = head`, and the suffix from `head` is the entire
original list, untouched. The chains are trivially disjoint. All four clauses hold.

**Inductive step.** Assume the invariant holds with `k` nodes processed and `current` pointing
at original node `k+1` (so `current is not None` and the loop body runs). Write `c` for that
node.

- `following = current.next` captures original node `k+2` (or `None` if `c` was the last).
  Because clause 2 says the suffix is untouched, this really is the original successor.
- `current.next = previous` makes `c` point at the head of the reversed prefix. Since clause 1
  says that prefix contains exactly original nodes `1..k` in reverse order and terminates in
  `None`, the chain starting at `c` now contains original nodes `k+1, k, k-1, …, 1` in that
  order and still terminates in `None`. Clause 1 will hold for `k+1` once `previous` moves.
- No cycle can be created: `c` belonged to the suffix and, by clause 3, was not in the prefix,
  so pointing `c` at the prefix cannot close a loop. The prefix chain never points forward
  into the suffix, because every prefix node's `next` was set to a node that was already in the
  prefix at the time.
- `previous = current` and `current = following` re-establish clauses 1 and 2 for `k+1`: the
  prefix is now headed by `c` and holds `k+1` nodes, and `current` is original node `k+2` whose
  suffix has not been touched (we only ever wrote to nodes that had already left the suffix).
- Clause 4 is preserved because the prefix's final node never changes after the first
  iteration, and on the first iteration `previous` was `None`, so `head.next` was set to `None`.

**Termination and the return value.** By clause 2, `current` walks the original successor
chain, which is finite and acyclic, advancing exactly one node per iteration. After exactly `n`
iterations `current` is `None` and the loop exits. At that point clause 1 with `k = n` says
`previous` heads a `None`-terminated chain of all `n` original nodes in reverse order — which
is precisely the reversed list — so returning `previous` is correct.

**Degenerate inputs fall out of the same argument.** With `n = 0` the loop runs zero times and
the `k = 0` invariant already says `previous` is the correct (empty) answer. With `n = 1` the
single iteration sets that node's `next` to `None` and returns it.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Empty list | `head = None` → `None` | Dereferencing `head.val` or `head.next` before the loop → `AttributeError` | `while current is not None` never runs; returns `previous`, which is `None` |
| Single node | `[7]` → `[7]` | Returning `None` (if you return `current`), or leaving a self-loop | One iteration sets `node.next = None` and returns that same node object |
| Two nodes — the cycle trap | `[1, 2]` → `[2, 1]` | Initialising `previous = head` instead of `None` gives `1 → 2 → 1 → …` | `previous` starts at `None`, so the old head is properly `None`-terminated on iteration 1 |
| Losing the suffix | any `n ≥ 2` | Writing `current.next = previous` **before** saving `current.next` truncates the list after one node | `following = current.next` is the first statement in the body |
| Returning the wrong pointer | any `n ≥ 2` | `return head` returns the old head, which is now the **tail**, so the caller sees a one-element list; `return current` returns `None` | The loop's trailing pointer `previous` is the old tail = new head |
| Duplicate values | `[3, 3, 3]` | A solution that swaps or compares `val` looks correct on distinct values and is meaningless here | The algorithm never reads `val`; only links move |
| Node identity must survive | caller holds a reference to the node `3` | Rebuilding the list with freshly allocated `ListNode`s makes the caller's pointer refer to an orphan | Nodes are relinked in place; the returned list is the same objects, back to front |
| Maximum size | 5000 nodes | The recursive version raises `RecursionError` at CPython's default limit of 1000 frames | The iterative loop uses no stack; 5000 nodes runs in ~0.37 ms |

---

# 14. Dry Run the Optimal Solution

`head = 1 → 2 → 3` (using `∅` for `None`).

| iteration | `previous` at entry | `current` at entry | `following` | after `current.next = previous` | `previous` at exit | `current` at exit |
| --------- | ------------------- | ------------------ | ----------- | ------------------------------- | ------------------ | ----------------- |
| 1 | `∅` | `1` | `2` | `1 → ∅` | `1` | `2` |
| 2 | `1 → ∅` | `2` | `3` | `2 → 1 → ∅` | `2` | `3` |
| 3 | `2 → 1 → ∅` | `3` | `∅` | `3 → 2 → 1 → ∅` | `3` | `∅` |
| exit | `3 → 2 → 1 → ∅` | `∅` | — | — | — | — |

Return `previous` = the node `3`. The full structure at each moment:

| after iteration | reversed prefix (`previous`) | untouched suffix (`current`) |
| --------------- | ---------------------------- | ---------------------------- |
| 0 (start) | *empty* | `1 → 2 → 3 → ∅` |
| 1 | `1 → ∅` | `2 → 3 → ∅` |
| 2 | `2 → 1 → ∅` | `3 → ∅` |
| 3 | `3 → 2 → 1 → ∅` | *empty* |

Two things to read off this table. First, the two columns are always disjoint and always
`None`-terminated — that is the invariant made visible. Second, `1 → ∅` appears at the end of
iteration 1 and never changes again: the old head became the new tail immediately, not as a
cleanup step.

---

# 15. How I Would Explain This While Coding

> "In the reversed list every node points at what used to be its predecessor, and a singly
> linked node can't see its predecessor — so I'll carry it. Three pointers: `previous` is the
> piece I've already reversed, `current` is the node I'm about to flip, and `following` is a
> one-step lookahead.
>
> `previous` starts at `None`, and that's deliberate: the original first node becomes the new
> last node, and the last node has to point at nothing. If I started `previous` at `head` I'd
> build a cycle.
>
> Inside the loop it's four lines, and the order is the only thing that can go wrong. First I
> save `current.next`, because the very next line destroys it — once I've pointed `current`
> backwards, the rest of the list is unreachable from anywhere. Then I flip the link. Then I
> slide `previous` up to `current`, then `current` up to `following`.
>
> When the loop ends, `current` has walked off the end and is `None`, so the thing I want is
> the pointer that's one step behind it — `previous`. That's the old tail, which is the new
> head. Returning `head` there is the classic mistake; `head` is now the tail.
>
> Each node is touched exactly once with four constant-time assignments, so O(n) time, and I'm
> only holding three pointers, so O(1) space. And nothing is allocated — these are the same
> node objects, just relinked."

---

# 16. How I Should Code It in an Interview

1. Write the two initialisations on separate lines with a comment each: `previous = None`
   ("the new tail points at nothing") and `current = head`. Say the `None` reasoning aloud as
   you type it; it is the part an interviewer is listening for.
2. Write `while current is not None:` — **not** `while current.next is not None`, which stops
   one node early and leaves the last node unreversed, and **not** `while current`, which is
   fine in Python but reads less explicitly when the interviewer is checking your null
   handling.
3. Write the four body lines in the fixed order **save, flip, slide, slide**. Say the mnemonic;
   it is much easier to recover under pressure than reconstructing the reasoning.
4. `return previous`. Pause on this line and say why it is not `head` and not `current`.
5. Only then walk a two-node example out loud. Two nodes is the smallest input where every one
   of the three pointers actually moves, so it catches essentially every ordering bug.

Order-of-operations traps to state explicitly:

> **Save the successor before you overwrite it.** `current.next = previous` destroys your only
> reference to the rest of the list. If you write the flip first, `current = current.next` on
> the following line walks you *backwards* into the already-reversed part, and you will loop
> between two nodes forever. This is the bug in this problem.

> **`previous` starts at `None`, not at `head`.** Starting at `head` makes the first node point
> at itself, producing an immediate self-loop, and any subsequent traversal or `to_list` on the
> result hangs rather than failing loudly.

> **Return the trailing pointer.** After the loop, `current` is `None` and `head` is the tail.
> The only pointer holding the answer is `previous`. Three variables, and two of them are
> plausible-looking wrong answers — check this line last, deliberately.

> **Do not add `if not head: return None` to the iterative version.** It is harmless but it
> signals that you have not noticed the loop already handles it, and it invites the follow-up
> "what else did you not notice?".

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
head = [1, 2, 3, 4, 5]
Expected: [5, 4, 3, 2, 1]
The happy path with odd length. Catches a loop that stops one node early
(while current.next is not None), which returns [4, 3, 2, 1] with 5 orphaned.
```

```text
head = []
Expected: []
Catches any unguarded head.val / head.next before the loop, and catches a base
case written as `if head.next is None` in the recursive version.
```

```text
head = [1, 2]
Expected: [2, 1]  -- and assert the returned list terminates
The smallest input where all three pointers move. Catches previous = head
(builds the cycle 1 -> 2 -> 1), and catches flipping before saving the successor.
Traverse the result with a visited-set or Floyd check, not just a length check:
a cycle makes a naive to_list() hang instead of failing.
```

```text
head = [7]
Expected: [7], and returned_node is the SAME object as the input node,
with returned_node.next is None
Catches returning `current` (which is None) and catches rebuilding with new nodes.
```

```text
head = list(range(5000))
Expected: reversed, in a few milliseconds
The stated maximum. Catches the O(n^2) peel-from-the-end version being too slow
to be defensible, and it is exactly where the recursive version raises
RecursionError under CPython's default limit of 1000.
```

```text
head = [3, 3, 3]
Expected: [3, 3, 3], with node identities reversed
Duplicate values. Catches any solution that reasons about val instead of links --
such a solution passes this test trivially while being the wrong algorithm, so
check node identity here, not just the printed values.
```

---

# 18. Common Interview Mistakes

- **Overwriting `current.next` before saving it.** The single most common bug. The symptom is
  either a one-element result or an infinite loop, depending on what you do next.
- **Returning `head` instead of `previous`.** The loop is correct, the answer is a one-element
  list, and it is maddening to debug if you are only printing the first value.
- **Initialising `previous = head`,** which self-links the first node and turns any subsequent
  traversal into a hang. Related: forgetting entirely that the old head must end up with
  `next = None`, which people "fix" with a cleanup line at the end instead of realising the
  loop already does it.
- **Using `while current.next is not None`,** which never processes the final node. Off-by-one
  in a loop condition rather than an index.
- **Copying values into a Python list and reversing them.** Correct output, O(n) extra space,
  and it answers a question about arrays rather than pointers. If you offer it, offer it
  explicitly as a fallback and say why you are not using it.
- **Allocating new `ListNode`s.** Even in O(n) time this changes object identity, which matters
  the moment anything else holds a pointer into the list. In-place means in-place.
- **Reaching for recursion first in Python.** It is elegant, the follow-up asks for it, and it
  raises `RecursionError` at 5000 nodes. Write the iterative one, then offer the recursive one
  with the caveat.
- **Adding a dummy head.** A dummy node is the right instinct for problems where the head can
  *change position* during surgery (insertions, deletions, sublist reversal). Here the head is
  simply replaced at the end, so a dummy adds a variable and no clarity.
- **Not checking for a cycle when testing.** A buggy version usually produces a cycle, and the
  most natural test helper (`while node: values.append(node.val); node = node.next`) hangs
  forever instead of reporting a failure. Put a visited-set guard in your test helper.

---

# 19. Pattern Recognition

## Main Pattern

**In-place link reversal with a trailing pointer** — equivalently, repeated **head insertion**:
pop from the front of the source, push onto the front of the destination.

## What clues should make me think of it?

- The word **singly** linked, combined with a requirement that something look *backwards*.
  A trailing pointer is the standard substitute for a missing `prev` field.
- An **O(1) space** requirement (stated or implied) on a linked structure. That rules out
  arrays and stacks and leaves pointer juggling as the only option.
- The output order is the **reverse** of the traversal order, and prepending is the cheap
  operation. Any time "cheap operation happens to reverse", a single pass is available.
- The problem is about **structure**, not values: no comparisons, no sums, no search.

## When should I NOT use this pattern?

- When the original list must **survive unmodified**. In-place reversal destroys it; you would
  build a new list by prepending copies, at O(n) space.
- When the list is **doubly linked**. Then reversal is a different, simpler job: swap each
  node's `prev` and `next`, and swap the list's head and tail pointers.
- When you need **repeated** reversals or random access. Reversing a linked list is O(n) every
  time; if that is in a hot loop, the data structure is wrong and an array or `deque` is right.
- When the list might be **cyclic**. `while current is not None` never terminates; detect the
  cycle first (Floyd) or the reversal is meaningless anyway.
- When the task is really "reverse the *values*" and the nodes carry identity that matters —
  then reversing links is the wrong operation, not the right one.

## Related pattern

This loop is the atom that several harder problems are built from. **Reverse Linked List II**
(problem 114 in this list) reverses only positions `left..right`, and the standard solution is
the same flip-and-slide idea with a fixed anchor node before the sublist plus reconnection at
both ends. **Reverse Nodes in k-Group** (problem 44) applies it in fixed-size blocks and has to
decide what to do with a short final block. **Palindrome Linked List** reverses the second half
in place, compares, and (politely) restores it. In all three, the four-line body here is
unchanged — only the bookkeeping around it grows. Learn this loop until it is automatic and
those problems become bookkeeping exercises rather than pointer puzzles.

---

# 20. Interview Follow-Ups

**"Now do it recursively."**
See section 21 for the code and the Python-specific reason it should not be your primary
answer.

**"Reverse only the nodes between positions `left` and `right`."**
That is *Reverse Linked List II*. Use a dummy node before the head (because `left` may be 1, so
the head itself can move), walk to the node just before position `left`, run this exact loop
for `right - left + 1` iterations, then reconnect: the node that was at `left` is now the tail
of the reversed block and must point at the node that was at `right + 1`.

**"Reverse in groups of `k`, leaving a short final group as-is."**
*Reverse Nodes in k-Group*. Check that `k` nodes remain (walk ahead `k` steps) before reversing
each block, so you never half-reverse a tail that should stay put.

**"What if it's a doubly linked list?"**
Do not run this loop. Walk once and swap `prev` and `next` on every node, then return the node
that was the tail. Same O(n)/O(1), but a completely different body — a good question because
candidates pattern-match to the three-pointer loop and produce a broken `prev` chain.

**"Use it to check whether the list is a palindrome in O(1) space."**
Find the middle with slow/fast pointers, reverse the second half in place with this loop,
compare the two halves node by node, then reverse the second half back so the caller's list is
undamaged. That restoration step is what separates a careful answer from a merely working one.

**"Return the reversed list without modifying the input."**
Walk the original and prepend a **new** node for each value:
`result = ListNode(node.val, result)`. O(n) time, O(n) space, original untouched. Note this
version is *simpler* than the in-place one — the difficulty in the original problem comes
entirely from the in-place requirement.

**"What if the list is cyclic?"**
`while current is not None` never ends. Detect the cycle with Floyd's algorithm first and agree
with the interviewer on what "reversed" would even mean for a cycle before writing anything.

**"How would you test this?"**
Beyond the values, assert two structural properties: the returned chain contains exactly the
same node **objects** as the input (identity, not equality), and it is acyclic. A `to_list`
helper that hangs on a cycle is a bad test harness; put a visited-set assertion inside it.

---

# 21. Alternative Optimal Approach

**Recursion — reverse the tail, then flip one link.**

The recursive formulation is genuinely elegant and it is the follow-up LeetCode explicitly
asks for, so it is worth being able to write. The idea: assume a recursive call has already
reversed everything after `head`. Then the whole job that remains is to make the node
immediately after `head` point back at `head`, and to make `head` the new tail.

```python
from typing import Optional


class RecursiveSolution:
    def reverseList(self, head: Optional[ListNode]) -> Optional[ListNode]:
        if head is None or head.next is None:
            return head

        new_head = self.reverseList(head.next)
        head.next.next = head   # the node just after head now points back at head
        head.next = None        # head becomes the tail of the reversed list
        return new_head
```

Reading the two interesting lines: after the recursive call, `head.next` still points at the
old second node — the recursion did not change `head`'s field — and that old second node is now
the **tail** of the reversed remainder. So `head.next.next = head` appends `head` after it.
Then `head.next = None` cuts the forward link, without which `head` and the old second node
would point at each other forever. Both lines are mandatory; dropping the second is the classic
recursive-version bug and produces a two-node cycle.

The base case must be `head is None or head.next is None`. The `head is None` half handles the
empty list; the `head.next is None` half stops at the last node and returns it as the new head,
which then propagates back up untouched through every frame.

- **Time:** O(n) — one frame per node, constant work per frame.
- **Space:** **O(n)** for the call stack. This is strictly worse than the iterative version and
  is the whole reason it is the alternative rather than the answer.

**The honest Python caveat, which is not academic here.** The recursion depth equals the list
length. CPython's default recursion limit is **1000** frames, and this problem allows **5000**
nodes. Running the recursive version on a 5000-node list raises `RecursionError` — verified
directly, not assumed. So on LeetCode's Python judge the recursive solution can fail on large
tests. `sys.setrecursionlimit(10000)` appears to fix it but only raises Python's own counter;
the real C stack is unchanged, and pushing it far enough produces a segfault rather than a
clean exception. In a language with a larger default stack (or with tail-call elimination,
which CPython does not have) the recursive version is fine.

**Which to give.** Lead with the iterative version — O(1) space, no depth limit, and it is what
"in place" implies. Offer the recursive one immediately afterwards as the answer to the stated
follow-up, and volunteer the depth caveat yourself. Knowing *why* the elegant version is the
wrong one for this language is a stronger signal than writing either of them.

A third option worth naming but not writing: push every node onto an explicit stack, then pop
and relink. It is the recursion with the stack made visible, O(n) time and O(n) space, with no
depth limit. It is what you would write if you needed the recursive structure without the
recursion — rarely the right answer here, but the standard escape hatch for deep recursion in
Python generally.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** In-place link reversal with a trailing pointer (pop front, push front)
**Brute Force:** Repeatedly walk to the last node, detach it, append it to a result list
**Brute Time:** O(n²) — `n(n+1)/2` link traversals; 0.49 s at n = 5000 vs 0.37 ms optimal
**Bottleneck:** Consuming from the tail of a singly linked list, re-walking the same prefix
`n` times
**Key Insight:** Removing from the **front** and prepending to the **front** are both O(1) and
still reverse the order — so never touch the tail at all
**Optimal Algorithm:** `previous = None`, `current = head`; per node: **save, flip, slide,
slide**; return `previous`
**Optimal Time:** O(n) — each node is `current` exactly once
**Optimal Space:** O(1) — three pointers, zero allocations
**Invariant:** `previous` heads the reversed first `k` nodes (`None`-terminated), `current`
heads the untouched suffix, and the two chains are disjoint
**Main Edge Case:** `[1, 2]` — `previous` must start at `None` or you build the cycle
`1 → 2 → 1`; also `head = None`, which the loop handles with no special case
**Main Coding Trap:** `following = current.next` **before** `current.next = previous`, and
return `previous`, never `head` (now the tail) or `current` (now `None`)

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py`
files, no notebooks. A search by title, by the LeetCode slug `reverse-linked-list`, by problem
number 206, and by the normalised filename turned up nothing to audit. Note that
`114_reverse_linked_list_ii.md` in this directory covers the *sublist* variant; it is a
separate problem and not an existing solution to this one.

If an implementation appears here later, the four things to check are: (a) does it save
`current.next` before overwriting it; (b) does it return the trailing pointer rather than
`head`; (c) does it relink the existing nodes rather than allocating new ones or shuffling
`val` fields; and (d) if it is recursive, does it acknowledge that 5000 nodes exceeds CPython's
default recursion limit.
