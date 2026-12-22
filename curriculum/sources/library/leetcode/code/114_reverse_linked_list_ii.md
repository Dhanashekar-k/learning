# Reverse Linked List II

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/reverse-linked-list-ii
**Topics:** Linked List
**Main Pattern:** Dummy head + in-place pointer surgery (one-pass head insertion)
**CSV Position:** 114
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given the head of a **singly** linked list and two integers `left` and `right`. Reverse
the run of nodes from position `left` to position `right` **inclusive**, leave everything
outside that run alone, and return the head of the resulting list.

Details that actually drive the algorithm:

- **Positions are 1-indexed.** Position 1 is the head. `left = 2` means "start at the second
  node". Every off-by-one bug in this problem starts here.
- **The range is inclusive on both ends** and `left <= right` is guaranteed, so there is no
  "empty range" and no need to swap the two arguments.
- **`1 <= left <= right <= n` is guaranteed.** No validation, no clamping, no "what if `right`
  runs past the end".
- **The head can change.** If `left == 1`, the node that was first is no longer first. The
  function returns a head for a reason — you cannot assume the old `head` is still correct.
- **"Reverse the nodes"** means relink them. Copying values around is a different operation that
  happens to produce the same printed output on LeetCode; see section 18 for why it is the wrong
  answer to give in an interview.
- Constraints: `1 <= n <= 500`, `-500 <= Node.val <= 500`. Values may repeat, so **a node cannot
  be identified by its value**.
- Follow-up: do it in a single pass.

What makes it hard is not the reversal — reversing a whole linked list is a three-line loop most
people have memorised. It is the **boundaries**. A reversed middle segment has to be stitched
back to the node in front of it and the node behind it, and one of those two neighbours may not
exist. Getting those four links right, in an order that never loses a node and never creates a
cycle, is the entire exercise.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it and immediately pin the indexing: 1-based, inclusive, both bounds valid.
2. Draw the four nodes that matter on the whiteboard before writing any code —
   `left-1`, `left`, `right`, `right+1` — and note that `left-1` may not exist.
3. Say the naive approach (dump the nodes into a list, reverse the slice, relink) and its cost,
   then say what you are going to improve: **space and pass count**, not time.
4. Announce the dummy node and *why*, before you need it.

Something you could actually say:

> "So I reverse a contiguous chunk of the list in place, positions `left` through `right`,
> 1-indexed and inclusive, and both are guaranteed in range. The four links I have to fix are:
> the node before the chunk points at what used to be the chunk's last node; the chunk's old
> first node ends up pointing at whatever came after the chunk; and everything inside flips.
>
> The awkward case is `left = 1`, because then there is no 'node before the chunk' — so I'll put
> a dummy node in front of the head. That gives me a real node at position zero, so the code has
> exactly one path instead of an `if left == 1` branch, and I return `dummy.next` at the end,
> which is correct whether or not the head moved.
>
> The easy version is to walk the list into a Python array, reverse the slice, and relink — O(n)
> time but O(n) space and two passes. Let me do that first to be sure I have the boundaries
> right, and then I'll do the pointer version in one pass with O(1) space."

---

# 3. Clarifying Questions

- Are `left` and `right` 1-indexed, and is the range inclusive? (Yes to both, but *say* it.)
- Are they guaranteed to be within the list? (Yes — so no validation code is needed, and I want
  to say I checked rather than silently writing defensive code.)
- Do you want the nodes **relinked**, or is it acceptable to move the values between existing
  nodes? (Genuinely open. The expected answer is relink, and asking shows you know the
  difference.)
- Am I allowed to allocate a dummy/sentinel node? (Essentially always yes; it is O(1) extra.)
- May I mutate the input list, or must the original be preserved?
- Roughly how long can the list get? This decides whether a recursive solution is acceptable.

**Which constraints actually decide the algorithm:** almost none of them — and that is worth
naming out loud, because it is unusual. With `n <= 500`, even an O(n²) solution runs instantly,
so the constraints do **not** force an optimisation. What forces it is the stated follow-up
("single pass") plus the unstated expectation of **O(1) extra space** — this is a problem about
pointer discipline, not asymptotics. The two constraints that do bite are subtler: values can
repeat within `-500..500`, so you can never find a node by its value; and `n` can reach 500,
which sits uncomfortably close to Python's default recursion limit of 1000 if you decide to
solve it recursively.

---

# 4. What Should I Notice?

### "Return the reversed list" — the function returns a head, so the head can move

If the answer were always the original `head`, the signature would not need a return value at
all. The moment `left == 1`, the first node changes. That single observation is what makes a
**dummy (sentinel) node** the right first line: it manufactures a node at "position 0" so that
"the node before the segment" always exists, and `dummy.next` is always the current head.

### "Singly linked" — you can only move forwards, so reversal must be done by rewriting `next` as you pass

There is no `prev` pointer to exploit. Any reversal has to remember the node behind you in a
local variable. That is why every linked-list reversal has the same shape: a `prev`, a `curr`,
and a saved `next` so you do not lose the rest of the list when you overwrite `curr.next`.

### A *contiguous positional range* — the work is local

Positions `left..right` are a window. Everything before position `left` and everything after
position `right` is untouched. So the algorithm is: walk to the boundary, do local surgery,
stop. There is no reason to materialise the whole list, and no reason to touch anything past
position `right`. That is the clue that the array-based version is doing unnecessary work.

### "Single pass" in the follow-up — reversal and reattachment must happen simultaneously

The obvious two-phase plan is "detach the segment, reverse it with the standard routine,
reattach it". That is still O(n)/O(1), and it is a perfectly good answer — but it requires
holding four boundary pointers and doing a splice at the end, which is where people get lost.
The alternative is **head insertion**: repeatedly take the node just after the segment's fixed
tail and splice it in immediately after the segment's predecessor. The list stays fully
connected and correct after *every single step*, so there is no final splice to forget.

### `-500 <= Node.val <= 500` with duplicates allowed

A red herring for the algorithm — but a real one for testing. Since two different nodes can hold
the same value, a solution that "fixes" the list by shuffling values is indistinguishable from a
correct one if you only compare printed values. Test by node identity.

---

# 5. Brute-Force Approach

## Intuition

The hard part of the pointer version is that a singly linked list gives no random access. So
buy random access: walk the list once, collecting **references to the nodes** into a Python
list. Now `nodes[left-1:right]` is exactly the segment, and reversing it is a slice assignment.
Then relink the whole chain from the reordered array.

The important detail — and the reason this counts as a legitimate baseline rather than a cheat —
is that we reverse the array of **node references**, not the array of values. The nodes that come
out are the original objects, just wired in a new order.

## Algorithm

1. If `head` is `None`, return `None`.
2. Walk from `head`, appending each node object to `nodes`.
3. Reverse the slice `nodes[left-1:right]` in place (`nodes[a:b] = nodes[a:b][::-1]`).
4. Rewrite every link: `nodes[i].next = nodes[i+1]` for all `i`, and `nodes[-1].next = None`.
5. Return `nodes[0]`.

## Python Code

```python
from typing import List, Optional


class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next


class Solution:
    def reverseBetween(self, head: Optional[ListNode], left: int, right: int) -> Optional[ListNode]:
        if head is None:
            return None

        nodes: List[ListNode] = []
        node = head
        while node is not None:
            nodes.append(node)
            node = node.next

        # Reverse the chosen slice of the array of node references.
        nodes[left - 1:right] = nodes[left - 1:right][::-1]

        for i in range(len(nodes) - 1):
            nodes[i].next = nodes[i + 1]
        nodes[-1].next = None
        return nodes[0]
```

## Time Complexity

**O(n).** The collection walk visits each of the `n` nodes once. The slice reversal copies
`right - left + 1` references, which is at most `n`. The relink loop runs `n - 1` times with
O(1) work per iteration. Three linear phases, so `3n` pointer operations up to constants —
linear, and in fact the same asymptotic time as the optimal solution.

## Space Complexity

**O(n).** The `nodes` list holds one reference per node, plus the temporary slice copy of up to
`n` references. This is the part that is genuinely worse.

## Why This Approach Is Too Slow / Not Ideal

Be honest here: it is **not slower**. It is O(n) time, same as the optimal. Three things are
wrong with it as an interview answer:

1. **O(n) auxiliary space to solve a problem whose whole point is that you do not need any.**
   If a list is large enough to matter, or is being streamed, materialising it defeats the
   purpose of the data structure.
2. **It touches every node, including the ones outside `[left, right]`.** The relink loop
   rewrites `nodes[i].next = nodes[i+1]` even for `i` far past `right`, where the link was
   already correct. The optimal version never looks past position `right` at all — for
   `left = right = 1` on a 500-node list it does literally zero work after the guard.
3. **It sidesteps the skill being tested.** The interviewer wants to see whether you can perform
   pointer surgery without losing a node or creating a cycle. "I put it in an array" answers a
   different question.

There is an even more naive baseline worth naming so you can dismiss it: treat it like array
reversal and swap the ends inward, walking from the head each time to find the node at a given
position. That is `O((right - left) · n)` — quadratic — *and* it can only swap values, not
nodes, because a singly linked list cannot be walked backwards. Both flaws in one.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

The array version builds a complete random-access index over the list in order to use exactly
**one** random access: the node at position `left - 1`. Everything after that is sequential and
local. So the repeated/wasted work is:

- **A full traversal to gain random access we barely use.** We pay `n` appends to answer the
  single question "which node sits just before position `left`?", which a plain walk of `left-1`
  steps answers directly.
- **A full relink pass that mostly rewrites links to the values they already had.** For every
  `i < left - 1` and every `i >= right`, `nodes[i].next` is already `nodes[i+1]`. Only the
  `right - left + 2` links at and around the segment actually change.

## What information do I wish I had?

> **Wish 1:** "I wish 'the node before the segment' always existed, so that writing to it needed
> no special case."

This is the real irritant, not the reversal. When `left == 1` there is no predecessor, and the
code has to write to the *variable* `head` instead of to some node's `.next` field. That forces
an `if/else` around every assignment, and the `else` branch is the one people get wrong.

> **Wish 2:** "I wish I could flip the segment without ever needing to know where it ends in
> advance, so I never have to hold four boundary pointers and splice at the end."

The two-phase plan (cut, reverse, splice) needs you to remember the predecessor, the old segment
head, the new segment head, and the successor — four things, one of which (`successor`) you only
learn *after* the reversal loop finishes. That is where cycles get created.

> **Wish 3:** "I wish the list were valid after every individual step, so a half-finished
> algorithm is still a well-formed list."

That property is what makes an algorithm easy to reason about on a whiteboard and easy to debug
in your head.

## What data structure or technique provides that?

**Wish 1 → a dummy (sentinel) head.** Allocate one throwaway node whose `next` is the real head.
Now "position 0" is a real object, `prev = dummy` is a legal starting point, walking `left - 1`
steps from it always lands on the true predecessor, and `dummy.next` is by definition the current
head of the list. Returning `dummy.next` is automatically right whether the head moved or not.
This is the single highest-value trick in linked-list problems and it is exactly why the
`left == 1` case is not a special case here.

**Wishes 2 and 3 → head insertion ("thread the beads").** Fix two pointers before the loop:

- `prev` — the node at position `left - 1` (or the dummy). It never moves.
- `tail` — the node originally at position `left`. It never moves either, and it will end up as
  the **last** node of the reversed segment, which is where its name comes from.

Then repeat `right - left` times: take `moved = tail.next` (the node just behind the part already
reversed), unlink it by pointing `tail.next` past it, and splice it in right after `prev`. Each
iteration pulls one node from the front of the unprocessed part and puts it at the front of the
reversed part — which is precisely what reversal is. Crucially, after each of the three
assignments completes, the list is a single well-formed chain containing all the original nodes.

**Why a stack or recursion is not needed.** Reversal is the canonical "process in LIFO order"
operation, so a stack is a natural thought — and recursion is a stack. But the head-insertion
trick achieves the LIFO effect *with the list's own links*, because inserting each successive
node at the front of a growing chain reverses it for free. That takes the space from O(n)
(explicit stack or call frames) down to O(1).

## What complexity does that remove?

- **Space: O(n) → O(1).** Four references — `dummy`, `prev`, `tail`, `moved` — regardless of `n`.
- **Work: `3n` node touches → `right - 1` node touches.** We walk `left - 1` steps to reach
  `prev` and perform `right - left` splices, so the total is `right - 1` steps, each O(1). Nodes
  after position `right` are never read. Time stays O(n) in the worst case (`right = n`) but the
  constant and the best case both improve substantially.
- **Branches: two code paths → one.** The dummy removes the `left == 1` special case entirely,
  which is worth more in an interview than either of the above.

---

# 7. Optimal Approach

## Core Idea

Put a dummy node in front of the head. Walk `left - 1` steps from the dummy to reach `prev`, the
node immediately before the segment. Let `tail = prev.next` — the segment's original first node,
which will finish as its last. Then, `right - left` times, pull the node sitting just after
`tail` and re-insert it immediately after `prev`. Return `dummy.next`.

The mental picture: `tail` is an anchor that sinks slowly to the back of the segment while every
other node in the segment leapfrogs over it to the front, one at a time, in order — which lands
them in exactly reversed order.

## Why This Works

Each iteration performs one *rotation* of the segment's front: the node currently at segment
position 2 (counting from `prev`) is moved to segment position 1. Doing that `right - left`
times moves the original position-`left+1` node to the front, then the original
position-`left+2` node in front of that, and so on up to the original position-`right` node. The
result reads `right, right-1, …, left`, i.e. the segment reversed.

`tail` is correct as a moving anchor because it is *never* re-pointed except by
`tail.next = moved.next`, which always makes it point at the first node of the still-unprocessed
part. When the loop ends, the unprocessed part starts at position `right + 1` (or is `None`), so
`tail.next` is exactly the correct successor link — no separate splice step is needed, and there
is no way to forget it.

`prev` is correct because it is never re-pointed except by `prev.next = moved`, and by
construction `moved` is the newest front of the reversed segment.

## Invariant

Let `prev` be the node at original position `left - 1` (the dummy when `left == 1`), and let
`tail` be the node at original position `left`. **After `t` iterations of the loop
(`0 <= t <= right - left`):**

1. The structure is one well-formed acyclic list containing exactly the original nodes plus the
   dummy — nothing lost, nothing duplicated.
2. Reading forward from `prev`, the next `t + 1` nodes are the nodes originally at positions
   `left + t, left + t - 1, …, left` — the processed part, already reversed.
3. `tail` is still the node originally at position `left`, it is the last node of that reversed
   run, and `tail.next` is the node originally at position `left + t + 1` (or `None` if there
   is none).
4. Nothing at a position `< left` or `> left + t` has been modified.

At `t = 0` this is trivially true: `prev.next` is `tail`, which is the node at position `left`,
and `tail.next` is the node at position `left + 1`. Each iteration advances `t` by one while
preserving all four clauses. At `t = right - left`, clause 2 says the run from `prev` is the
segment reversed, and clause 3 says it is correctly joined to position `right + 1`. Done.

---

# 8. Step-by-Step Optimal Algorithm

1. If `head` is `None`, or `left == right`, return `head` — there is nothing to reverse.
   (Strictly optional: the code below is already correct in both cases. It is worth writing
   because it documents your thinking, and it makes the no-op case free.)
2. Create `dummy = ListNode(0, head)`. This is the node at conceptual position 0.
3. Set `prev = dummy` and take **`left - 1`** steps: `for _ in range(left - 1): prev = prev.next`.
   After this, `prev` is the node at position `left - 1`, or the dummy when `left == 1`.
4. Set `tail = prev.next`. This is the node at position `left`; it will end up last in the
   segment and must never be reassigned.
5. Repeat **`right - left`** times (not `right - left + 1`):
   1. `moved = tail.next` — the next node to bring to the front.
   2. `tail.next = moved.next` — unlink `moved`; `tail` now skips over it.
   3. `moved.next = prev.next` — `moved` points at the current front of the reversed run.
   4. `prev.next = moved` — `moved` becomes the new front.
6. Return `dummy.next`.

The four assignments in step 5 are **save, detach, point, attach**, and they must happen in that
order. Step 5.3 must precede 5.4: if you write `prev.next = moved` first, then
`moved.next = prev.next` reads the value you just wrote and makes `moved` point at itself — an
instant infinite loop.

---

# 9. Optimal Python Solution

```python
from typing import Optional


class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next


class Solution:
    def reverseBetween(self, head: Optional[ListNode], left: int, right: int) -> Optional[ListNode]:
        if head is None or left == right:
            return head

        dummy = ListNode(0, head)  # so that left == 1 needs no special case

        prev = dummy
        for _ in range(left - 1):
            prev = prev.next

        # `tail` is the first node of the segment. Every node we pull out from
        # behind it gets spliced in right after `prev`, so `tail` slowly sinks
        # to the end of the segment and never moves again.
        tail = prev.next
        for _ in range(right - left):
            moved = tail.next
            tail.next = moved.next
            moved.next = prev.next
            prev.next = moved

        return dummy.next
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n)**, and more precisely `right - 1` pointer steps.

- Reaching `prev` costs exactly `left - 1` iterations, each a single field read.
- The splice loop runs exactly `right - left` times, and each iteration does four constant-time
  reference assignments — no searching, no length computation, no re-traversal.
- Total: `(left - 1) + (right - left) = right - 1` iterations. Since `right <= n`, this is
  **at most `n - 1` steps**, i.e. strictly fewer than one full traversal of the list. It is a
  single pass in the strong sense: every node is visited a constant number of times and nodes
  beyond position `right` are never visited at all.

Compare with the array baseline's `3n`: same big-O, roughly three times fewer touches in the
worst case and arbitrarily fewer in the common case where the segment is short and near the
front.

## Space Complexity

**O(1) auxiliary.** One dummy node plus three references (`prev`, `tail`, `moved`) and a loop
counter. Nothing scales with `n`, and there is no recursion, so no call-stack cost. This is the
real improvement over the baseline.

---

# 11. Why Is This Optimal?

For time: any correct algorithm must at minimum find the node at position `left`, and a singly
linked list offers no way to reach it other than by following `left - 1` links. It must also
change the `next` pointer of every node in `[left, right]` (each one's successor differs after
the reversal, except in the degenerate `left == right` case). So `Ω(right)` node visits are
forced, and this algorithm performs `right - 1` — **optimal up to an additive constant**, not
merely up to a constant factor.

For space: O(1) auxiliary cannot be improved. You need at least a couple of references to walk a
list at all.

So this is optimal in a strong sense. The honest caveat is that the *alternative* in section 21
(cut, reverse, splice) achieves exactly the same bounds; head insertion is not asymptotically
better, it is just harder to get wrong. Choose between them on clarity, not complexity.

---

# 12. Correctness Reasoning

**`prev` lands on the right node.** The dummy sits at conceptual position 0, so after `k`
steps from it we are at position `k`. We take `left - 1` steps, landing at position `left - 1`.
When `left == 1` that is zero steps and `prev` is the dummy itself, whose `.next` is the head —
so `prev.next = ...` writes the head, exactly as needed.

**The loop count is right.** A segment of `right - left + 1` nodes needs `right - left` nodes
moved in front of the anchor; the anchor itself (`tail`) is never moved. So `right - left`
iterations, and when `left == right` the loop body never runs — which is correct, because a
one-node segment is already reversed.

**No node is lost.** In each iteration, `moved` is captured before any link is touched, and
`moved.next` is read (into `tail.next`) before it is overwritten. After the three writes, the
chain is `prev → moved → (old prev.next) → … → tail → (old moved.next) → …`. Every node that
was reachable before is reachable after.

**No cycle is created.** `moved.next` is set to `prev.next` *before* `prev.next` is set to
`moved`, so `moved.next` receives the old front of the reversed run — a node strictly different
from `moved`, since `moved` was behind `tail` and the run's front is at or before `tail`.
Because the loop only ever moves nodes forward past `tail`, and `tail` only ever advances its
own `next` to a node it has not yet passed, no back edge into the reversed run is ever created.

**The tail of the segment is terminated correctly.** By invariant clause 3, `tail.next` always
points at the first unprocessed node. When `right == n`, the last iteration sets
`tail.next = moved.next` where `moved` was the final node, so `tail.next` becomes `None`. There
is no separate "fix the end" step that can be forgotten.

**The returned head is right.** `dummy.next` is written only when `prev is dummy`, i.e. only when
`left == 1`, which is exactly when the head should change. Otherwise `dummy.next` still holds the
original head, which is still correct.

**It terminates.** Both loops are bounded `for` loops with counts fixed before they start.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Segment starts at the head | `[1,2,3,4,5]`, `left=1, right=3` → `[3,2,1,4,5]` | Returning `head` instead of the new first node | `prev` is the dummy; `prev.next = moved` rewrites `dummy.next`, and we return `dummy.next` |
| `left == right` | `[1,2,3]`, `left=2, right=2` → unchanged | Writing the loop as `range(right - left + 1)`, which runs once and corrupts the links | Loop count is `right - left == 0`; the early guard also returns immediately |
| Single-node list | `[5]`, `left=1, right=1` → `[5]` | Dereferencing `prev.next.next` unconditionally, or an empty-list crash | Zero steps to `prev`, zero loop iterations, return `dummy.next == head` |
| Whole list reversed | `[1,2,3,4,5]`, `left=1, right=5` → `[5,4,3,2,1]` | Head not updated *and* old head not terminated → cycle or truncation | Dummy covers the head; `tail.next` ends as `None` on the last iteration |
| Segment ends at the last node | `[1,2,3,4,5]`, `left=4, right=5` → `[1,2,3,5,4]` | Forgetting to terminate the new tail, leaving `4 → 5 → 4` | `tail.next = moved.next` sets it to `None` automatically |
| Two-node list | `[1,2]`, `left=1, right=2` → `[2,1]` | Off-by-one: walking `left` steps instead of `left - 1` walks off the end | `range(left - 1)` is `range(0)`, so `prev` stays on the dummy |
| Duplicate values in the list | `[3,1,4,1,5,9]`, `left=2, right=5` → `[3,5,1,4,1,9]` | A value-shuffling solution passes a value-only test but moves the wrong objects | Only `next` fields are written; `val` is never read, so identity is preserved by construction |
| Maximum size | 500 nodes, `left=1, right=500` | A recursive solution nesting 500 frames — survives here but is fragile, and blows up on any generalisation | Fully iterative; O(1) space, no recursion limit involved |

---

# 14. Dry Run the Optimal Solution

`head = [3, 1, 4, 1, 5, 9]`, `left = 2`, `right = 5`. Expected result: `[3, 5, 1, 4, 1, 9]`.

I will label the two nodes holding `1` as `1a` (position 2) and `1b` (position 4) so identity is
visible.

Setup: `dummy → 3 → 1a → 4 → 1b → 5 → 9`. `prev` takes `left - 1 = 1` step, landing on node `3`.
`tail = prev.next = 1a`. The loop will run `right - left = 3` times.

| t | `moved` | `tail.next =` | `moved.next =` | `prev.next =` | list after the step |
| - | ------- | ------------- | -------------- | ------------- | ------------------- |
| — | — | — | — | — | `3 → 1a → 4 → 1b → 5 → 9` (start) |
| 1 | `4` | `1b` | `1a` | `4` | `3 → 4 → 1a → 1b → 5 → 9` |
| 2 | `1b` | `5` | `4` | `1b` | `3 → 1b → 4 → 1a → 5 → 9` |
| 3 | `5` | `9` | `1b` | `5` | `3 → 5 → 1b → 4 → 1a → 9` |

Final: `3 → 5 → 1b → 4 → 1a → 9`, printed as `[3, 5, 1, 4, 1, 9]`. ✓

Three things to notice in the trace:

- `prev` (node `3`) and `tail` (node `1a`) are the same objects on every row. Only `moved`
  changes.
- `tail.next` walks steadily forward — `1b`, `5`, `9` — always pointing at the first node not yet
  processed. At `t = 3` it is `9`, the node at position `right + 1`, which is exactly the link
  the finished segment needs.
- Position 2 of the output holds node `5`, which was originally at position 5. A value-copying
  solution would produce the same *printed* list while leaving node `1a` at position 2 — which is
  why the tests check identity.

---

# 15. How I Would Explain This While Coding

> "First line is a dummy node in front of the head. That is not a style choice — the head moves
> whenever `left` is 1, and without the dummy I would need a branch to handle 'there is no node
> before the segment'. With it, position 0 always exists.
>
> Then I walk `prev` forward `left - 1` steps, so it lands on the node just before the segment.
> One step from the dummy is position 1, so `left - 1` steps is position `left - 1` — that's the
> arithmetic I want to say out loud, because it's the off-by-one everyone hits.
>
> `tail = prev.next` is the segment's first node. I'm going to leave it exactly where it is and
> let everything else jump over it, so it ends up last. That's the reversal.
>
> The loop runs `right - left` times, not `right - left + 1`, because there are that many nodes
> to move — the anchor doesn't move. Each iteration: grab the node behind the anchor, point the
> anchor past it, point it at the current front, and make it the new front. Save, detach, point,
> attach. The order of the last two matters — if I attach before I point, the node ends up
> pointing at itself and I've built an infinite loop.
>
> No splice at the end: `tail.next` is always the first unprocessed node, so when the loop stops
> it's already the correct successor, `None` included. Return `dummy.next`.
>
> That's `left - 1` steps plus `right - left` splices, so under `n` steps total with three
> pointers of extra space."

---

# 16. How I Should Code It in an Interview

1. **Dummy first, before anything else.** `dummy = ListNode(0, head)`. Say why in the same
   breath: "so that `left == 1` isn't a special case".
2. **`prev = dummy`, then `range(left - 1)`.** Not `prev = head`, not `range(left)`. Say the
   arithmetic aloud: "the dummy is position 0, so `left - 1` steps puts me at position
   `left - 1`".
3. **Capture `tail = prev.next` once**, before the loop, and never touch that variable again.
   If you find yourself writing `tail = tail.next`, you have confused the anchor with a cursor.
4. **`range(right - left)`.** Write the count as an expression, then sanity-check it on the
   degenerate case out loud: "if `left == right` that's zero iterations, which is correct".
5. **The four lines of the body in the order save / detach / point / attach**, and name the
   temporary `moved` rather than `temp` so the narration writes itself.
6. **`return dummy.next`**, never `return head`.

Order-of-operations traps to state explicitly:

> **`moved.next = prev.next` must come *before* `prev.next = moved`.** Reversed, the second line
> reads the value the first just wrote, so `moved.next is moved` and the list contains a
> one-node cycle. Your test harness will hang rather than fail, which makes it a nasty bug to
> find under time pressure.

> **`tail.next = moved.next` must come before `moved.next` is overwritten.** In the ordering
> given, that is automatic. If you prefer to write `moved.next = prev.next` first, you must save
> `moved.next` into a temporary beforehand — otherwise you lose the rest of the list.

> **Loop count is `right - left`, not `right - left + 1`.** The `+1` version belongs to the
> *other* solution (section 21), where you reverse `right - left + 1` nodes with the standard
> three-pointer routine. Mixing the two up is the most common single bug in this problem: it
> pulls one node too many into the segment and detaches the successor.

A last note on discipline: draw the list before you code, mark `prev`, `tail`, `moved` on the
drawing, and update the drawing as you write each assignment. Two minutes of drawing beats ten
minutes of debugging a cycle.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
head = [1,2,3,4,5], left = 2, right = 4
Expected: [1,4,3,2,5]
The official happy path with a strict interior segment. Catches an off-by-one in either the
walk to `prev` or the splice count, and catches a broken reattachment to node 5.
```

```text
head = [1,2,3,4,5], left = 1, right = 5
Expected: [5,4,3,2,1]
Segment covers the whole list. Catches `return head` instead of `return dummy.next`, and
catches a missing termination that would leave 1 pointing back at 2.
```

```text
head = [1,2,3,4,5], left = 3, right = 3
Expected: [1,2,3,4,5]
Single-node segment. Catches a loop written as `range(right - left + 1)`, which runs once,
pulls node 4 into the segment and corrupts the list.
```

```text
head = [1,2,3,4,5], left = 4, right = 5
Expected: [1,2,3,5,4]
Segment ends at the last node. Catches a forgotten `None` termination — the buggy version
builds the cycle 4 → 5 → 4 and any traversal hangs.
```

```text
head = [5], left = 1, right = 1
Expected: [5]
Minimum input. Catches unguarded `head.next` dereferences and any assumption that a
predecessor node exists.
```

```text
head = [3,1,4,1,5,9], left = 2, right = 5
Expected: [3,5,1,4,1,9]  -- and check by node identity, not just values
Duplicate values. Catches a solution that reverses the values instead of the links: it prints
the right answer while leaving every node object exactly where it was.
```

---

# 18. Common Interview Mistakes

- **Reversing the *values* instead of the links.** It passes LeetCode, because the judge only
  compares values. It is still the wrong answer: the problem says reverse the nodes, real list
  nodes carry payloads and are referenced from elsewhere, and doing it in a singly linked list
  requires either an O(n) array or an O(n²) re-walk from the head for each swap. If you do it,
  say up front that you know it is a shortcut and offer the pointer version.
- **Skipping the dummy and special-casing `left == 1` by hand.** It is writable, but you end up
  with two divergent branches and the rarely-tested one is where the bug lives.
- **Walking `left` steps instead of `left - 1`.** Lands `prev` inside the segment, so the first
  node of the segment never moves.
- **Using `right - left + 1` as the splice count** in the head-insertion version. Pulls the
  successor into the segment; on `right == n` it dereferences `None`.
- **Assigning `prev.next = moved` before `moved.next = prev.next`,** creating a self-loop.
  Symptom: the program hangs instead of failing an assertion.
- **In the cut-reverse-splice version, forgetting `segment_tail.next = node`.** The old segment
  head keeps pointing at its old successor, which is now behind it — an instant cycle.
- **Solving it recursively** because "reversal is naturally recursive". It works, but it costs
  O(n) stack, obscures the boundary handling, and quietly caps out near Python's recursion limit
  on longer lists. Mention it as an option; do not lead with it.
- **Returning `head`.** The most common one-character bug in the whole problem.
- **Testing only with distinct values.** Distinct values hide identity bugs. Build a list with
  repeats and check which *objects* moved.

---

# 19. Pattern Recognition

## Main Pattern

**In-place linked-list pointer surgery with a dummy head**, implemented as one-pass head
insertion (repeatedly splice the node after a fixed anchor to the front of a growing reversed
run).

## What clues should make me think of it?

- The function **returns a head** while claiming to modify the list — that means the head can
  move, which means a dummy node.
- The task is described in terms of **positions** (`left`, `right`, "the nth node", "groups of
  k"), so the work is confined to a window and the boundary links are the difficulty.
- The problem says **in place** or asks for **O(1) space** or **one pass** in a follow-up, ruling
  out arrays and recursion.
- The list is **singly** linked, so any operation that conceptually needs a backward step must be
  turned into a forward-only rewrite.

## When should I NOT use this pattern?

- When the list is **doubly** linked: you can walk backwards, and the natural solution swaps the
  `prev`/`next` fields for each node in the range and fixes four boundary links.
- When you need **repeated random access by position** (many queries). Then materialising an
  array, or using a different structure entirely, is the right call — the O(n) space buys real
  time.
- When the transformation is **not local**, e.g. "sort the list" or "reorder by value". Pointer
  splicing does not help; merge sort on lists or a different decomposition does.

## Related pattern

**Reverse Linked List (LC 206)** is the `left = 1, right = n` case and is the routine the
section-21 alternative calls. **Reverse Nodes in k-Group (LC 25)** is this problem applied
repeatedly, with an extra "is there a full group left?" check — the natural next problem to
solve. **Remove Nth Node From End (LC 19)**, **Swap Nodes in Pairs (LC 24)**, **Rotate List
(LC 61)** and **Partition List (LC 86)** all use the same dummy-head discipline; once the dummy
becomes reflexive, that whole family gets much easier.

---

# 20. Interview Follow-Ups

**"Can you do it in one pass?"**
This *is* the one-pass version — `left - 1` steps to the boundary plus `right - left` splices,
with each node touched a constant number of times and nothing past position `right` touched at
all. Say precisely what "one pass" means here: no second traversal, and no intermediate storage
of the list.

**"Now reverse in groups of k."** (LC 25)
Repeat the same segment reversal with `left = 1 + jk`, `right = (j+1)k`, advancing `prev` to the
segment's new last node after each group. The extra work is checking, before each group, that `k`
more nodes actually exist — walk `k` steps ahead and bail out if you hit `None`, since a trailing
partial group must be left as-is.

**"What if the list were doubly linked?"**
Every `next` rewrite needs a matching `prev` rewrite. The tidiest version swaps `next` and `prev`
on each node in the range and then repairs the four boundary links; it is still O(1) space, but
there are twice as many links to get right, so draw it.

**"What if `left` and `right` are not guaranteed valid?"**
Decide the contract first: clamp `right` to `n`, return the list unchanged if `left > n`, and
swap the two if `left > right`. You cannot know `n` without a traversal, so either do a counting
pass first (still O(n)) or walk defensively and treat a `None` as "we ran off the end".

**"Write it recursively."**
Reversing the first `k` nodes recursively is a known exercise: recurse on `k - 1`, then fix the
head's two links and remember the successor in a non-local variable. It is O(n) time and O(n)
stack. Worth knowing as a talking point; it is strictly worse here.

**"How would you test it?"**
Node identity, not values (build lists with duplicate values); a cycle detector on the output so
a wrong link hangs your test rather than your submission; and a brute-force reference that
reverses a slice of an array of node references, cross-checked on every `(n, left, right)` triple
for small `n`.

---

# 21. Alternative Optimal Approach

**Cut, reverse, splice** — same O(n) time and O(1) space, different decomposition.

Walk to `before`, the node at position `left - 1`, exactly as before. Remember
`segment_tail = before.next`, because the segment's first node becomes its last. Then run the
standard three-pointer reversal for exactly `right - left + 1` nodes. When it stops, `prev` holds
the new segment head and `node` holds the first node *after* the segment. Finally, wire both
boundaries.

```python
from typing import Optional


class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next


class Solution:
    def reverseBetween(self, head: Optional[ListNode], left: int, right: int) -> Optional[ListNode]:
        if head is None or left == right:
            return head

        dummy = ListNode(0, head)

        before = dummy
        for _ in range(left - 1):
            before = before.next

        segment_tail = before.next  # will end up last once the segment flips

        # Plain "reverse a linked list", stopped after right - left + 1 nodes.
        prev = None
        node = before.next
        for _ in range(right - left + 1):
            nxt = node.next
            node.next = prev
            prev = node
            node = nxt

        segment_tail.next = node  # `node` is the first node after the segment
        before.next = prev        # `prev` is the new head of the segment
        return dummy.next
```

- Time: **O(n)** — `left - 1` steps plus `right - left + 1` reversal steps plus two assignments.
- Space: **O(1)** — `before`, `segment_tail`, `prev`, `node`, `nxt`.

**Why it is worth knowing.** It reuses LC 206 verbatim, so if you have that routine in muscle
memory you can assemble this under pressure without deriving anything new. The reversal loop is
also the one you need for *Reverse Nodes in k-Group*.

**Why head insertion is the better default.** Here the segment is momentarily *broken* — after
the reversal loop, `segment_tail.next` still points backwards into the reversed run, and the list
is temporarily cyclic until the last two lines execute. Forgetting or reordering those two lines
gives a cycle rather than a wrong value, which is the worst kind of bug. Head insertion keeps the
list well formed after every single assignment, so there is nothing to forget at the end. Note
also the loop-count difference: `right - left + 1` here versus `right - left` in section 9 — pick
one version and memorise its count, do not carry both counts loosely in your head.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Dummy head + in-place pointer surgery; one-pass head insertion
**Brute Force:** Walk the nodes into an array, reverse the slice `[left-1:right]`, relink everything
**Brute Time:** O(n) time but O(n) space and three full passes
**Bottleneck:** Builds random access over the whole list to use one random access, and rewrites links outside the segment that were already correct
**Key Insight:** A dummy node makes "the node before position `left`" always exist, so `left == 1` stops being a special case; then keep the segment's first node as a fixed anchor and splice each following node in front of it
**Optimal Algorithm:** `prev` walks `left - 1` steps from the dummy; `tail = prev.next`; repeat `right - left` times: `moved = tail.next`, `tail.next = moved.next`, `moved.next = prev.next`, `prev.next = moved`; return `dummy.next`
**Optimal Time:** O(n) — exactly `right - 1` constant-time steps, fewer than one full traversal
**Optimal Space:** O(1) — three references plus the dummy, no recursion
**Invariant:** After `t` splices, the `t + 1` nodes after `prev` are original positions `left+t … left` reversed, and `tail.next` is original position `left+t+1`
**Main Edge Case:** `left == 1` (head moves — return `dummy.next`) and `right == n` (new tail must end at `None`)
**Main Coding Trap:** Loop `right - left` times, and write `moved.next = prev.next` **before** `prev.next = moved` or you build a self-loop

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py`, `.java`
or `.cpp` files, no notebooks. Searching by problem title, by LeetCode slug
(`reverse-linked-list-ii`), by normalised filename and by folder name turned up no
implementation to review.

If a solution appears here later, check it against four things: (a) does it use a dummy node, or
does it special-case `left == 1` with a branch — and if the latter, does that branch actually
return the new head; (b) is the splice loop count `right - left` (head insertion) or
`right - left + 1` (cut-reverse-splice), and does it match the body it is wrapped around;
(c) is the successor link restored, so the node originally at position `left` ends up pointing at
position `right + 1` (or `None`); and (d) does it relink nodes or merely shuffle values — run it
on a list with duplicate values and compare node identities, not printed output.
