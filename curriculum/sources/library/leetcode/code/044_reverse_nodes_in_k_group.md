# Reverse Nodes in k-Group

**Difficulty:** HARD
**LeetCode Link:** https://leetcode.com/problems/reverse-nodes-in-k-group
**Topics:** Linked List, Recursion
**Main Pattern:** In-place block reversal of a linked list, with a look-ahead length check and a dummy head for group-boundary relinking
**CSV Position:** 44
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are handed the head of a singly linked list and a positive integer `k`. We must walk the
list from the front, cut it into consecutive blocks of exactly `k` nodes, reverse each of
those blocks in place, and return the head of the resulting list. If the last block is
**short** — fewer than `k` nodes remain — that leftover stays exactly as it is.

The details that actually change the code:

- **Groups are counted from the front, not the back.** `[1,2,3,4,5]` with `k = 3` becomes
  `[3,2,1,4,5]`. The leftover `[4,5]` is at the *end*, untouched. Nobody re-groups from the
  right.
- **"You may not alter the values in the list's nodes, only nodes themselves may be
  changed."** This forbids the shortcut of collecting all values into an array, permuting the
  array, and writing the values back into the existing nodes. We must move `next` pointers.
  In an interview this rule is the entire reason the problem is Hard rather than Easy — with
  value-swapping allowed, the whole thing is ten lines and no pointer surgery.
- **The last group is all-or-nothing.** You cannot partially reverse a trailing block of
  `k - 1` nodes. So before you touch anything you must already *know* whether `k` more nodes
  exist. That look-ahead is the first of the two traps.
- **Groups have to be stitched back together.** After you reverse a block, its old head has
  become its tail and its old tail has become its head. Something upstream must now point at
  the new head, and the new tail must point at whatever comes next. That relink is the second
  trap, and the reason a dummy node earns its place.
- Constraints: `1 <= k <= n <= 5000`, `0 <= Node.val <= 1000`. So `k` is never larger than
  the list, `k = 1` is legal (and means "do nothing"), and values can repeat and can be `0`.
- The stated follow-up: **can you do it in O(1) extra memory?** That is a direct hint that
  the array-of-nodes solution, and by extension the recursive one, is not the target answer.

What makes it hard is not the reversal — reversing a linked list is muscle memory. It is
that you are reversing a *sub*-list whose boundaries you must find first, whose endpoints
must be re-attached to two neighbours that are themselves moving, and you must do this
repeatedly without ever losing the pointer that lets you continue.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the grouping rule and, specifically, confirm what happens to the short tail.
2. Confirm the "don't touch values" rule out loud — it rules out the easy solution, and
   naming it shows you read the constraints.
3. Draw a 5-node list on the whiteboard with `k = 2` and physically point at which pointers
   change. The picture is worth more than any sentence here.
4. Name the O(n)-space baseline (dump nodes into an array, permute the array, relink), say
   it is correct, and say the follow-up explicitly asks for O(1), so you will then convert it
   into a pointer-only pass.

Something you could actually say:

> "So I walk from the head taking `k` nodes at a time, reverse each full block in place, and
> whatever is left over at the end that is shorter than `k` I leave alone. And I can't just
> shuffle the values around — I have to move the actual nodes. Let me draw `1→2→3→4→5` with
> `k = 3`: I want `3→2→1→4→5`, so node 1's `next` has to become node 4, and the head pointer
> has to become node 3. The simplest correct thing I can do is collect every node into a
> Python list, reverse each slice of `k` in that list, and rebuild all the links — that's
> O(n) time but O(n) space. The follow-up asks for O(1), so after that I'll do it with
> pointers only. The part I want to be careful about is that I have to know a full group of
> `k` exists *before* I start reversing, because once I've flipped three pointers I can't
> un-flip them if it turns out there were only two nodes."

That last sentence is the one that tells an interviewer you have actually thought about this
problem rather than recalled it.

---

# 3. Clarifying Questions

- If the remaining tail is shorter than `k`, leave it as is, or reverse it anyway? (Standard:
  leave it. Some variants — "Reverse Nodes in k-Group II" style questions — reverse it, and
  the answer changes one line.)
- Am I allowed to modify the input list in place, or must the input be left intact and a new
  list returned? (Standard: in place, and returning the new head.)
- Is swapping node **values** acceptable? (Standard: no. Worth asking, because if the
  interviewer says yes the problem collapses.)
- Can `k` exceed the list length? (Here the constraints say no, `k <= n`, but code that
  handles it gracefully by returning the list unchanged costs nothing.)
- Is the list guaranteed non-empty? (Constraints say `n >= 1`, but a null guard is one line.)
- Is there a parent/prev pointer, i.e. is it doubly linked? (No — singly linked, which is why
  we must carry `prev` ourselves.)

**Which constraints decide the algorithm:** `n <= 5000` is small enough that an O(n) solution
of any constant factor sails through, so the pressure here is *not* on time — it is entirely
on the space follow-up and on pointer correctness. `n = 5000` combined with `k = 1` is the
number that kills the recursive solution: recursion depth is `n / k = 5000`, well past
CPython's default limit of 1000, so a recursive answer raises `RecursionError` on a legal
input. That single observation is why the iterative version is the primary answer here.
`0 <= Node.val <= 1000` tells you values repeat freely, so you cannot use values to identify
a node — and it means a trace printed as values can look correct while the links are wrong.

---

# 4. What Should I Notice?

### "Reverse the nodes ... k at a time"

Fixed-size blocks, processed left to right, each block's work independent of the others once
its boundaries are known. That shape says **iterate group by group, keeping a handle on the
node just before the current group** — because that node is the only thing that can point at
the group's new head after the flip. Any time a linked-list operation changes what the head
of a segment is, you need a pointer to the segment's predecessor.

### "If the number of nodes is not a multiple of k, leave the last nodes as is"

This is a **precondition on the whole block**, not something you discover mid-way. Reversal
is destructive: after two pointer flips you no longer have the original order lying around to
restore. So the algorithm must be *look before you leap* — count `k` nodes ahead first, and
only then reverse. Whenever a transformation is destructive and conditional, the check has to
happen before the first mutation.

### "You may not alter the values in the list's nodes"

This is the constraint that forces pointer manipulation, and it is also the reason the
brute force is only *space*-suboptimal rather than illegal: collecting **node references**
into an array and relinking them is fine — you are still moving nodes, not values. Collecting
*values* and writing them back is not.

### The head itself changes

The first group's reversal moves the head from node 1 to node k. Any linked-list problem
where the head can move is a candidate for a **dummy/sentinel node** in front of the list.
The dummy converts "the first group is a special case because nothing precedes it" into "the
first group is exactly like every other group, its predecessor is the dummy". That is a
recurring linked-list trick and it is worth naming out loud.

### The follow-up says O(1) memory

An explicit follow-up in the statement is the interviewer telling you what the real target
is. O(1) rules out the node array *and* rules out recursion (the call stack is O(n/k)). So
the intended shape is a single pass with a constant number of pointer variables.

### Constraints are tiny (n ≤ 5000)

Nothing here is about asymptotics — you cannot beat O(n), because every node's position may
change. The problem is entirely an **implementation-correctness** problem. That reframes
what "doing well" means: the interviewer is watching whether your pointers survive the
boundaries, not whether you found a clever trick.

---

# 5. Brute-Force Approach

## Intuition

The rule is stated in terms of positions: "the first `k` nodes reversed, then the next `k`
reversed, ...". Random access by position is exactly what a linked list does not give you and
what a Python list does. So: walk the list once, put every **node object** into an array, do
the permutation on the array where indexing is free, then rebuild every `next` pointer from
the permuted array in one final pass.

This respects the "only nodes may be changed" rule — we never read or write `.val`, we only
shuffle references and rewrite links.

## Algorithm

1. Walk from `head`, appending each node object to a list `nodes`. Let `n = len(nodes)`.
2. If `n == 0`, return `None`.
3. The number of nodes covered by complete groups is `n - n % k`. For each `start` in
   `0, k, 2k, ...` below that bound, reverse the slice `nodes[start:start+k]` in place.
   The trailing `n % k` entries are left where they are.
4. Relink: for `i` in `0 .. n-2`, set `nodes[i].next = nodes[i+1]`.
5. Set `nodes[n-1].next = None` — without this the old last node keeps a stale pointer and
   you get a cycle.
6. Return `nodes[0]`.

## Python Code

```python
from typing import List, Optional


# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next


class SolutionBruteForce:
    def reverseKGroup(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:
        nodes = []
        node = head
        while node is not None:
            nodes.append(node)
            node = node.next

        n = len(nodes)
        if n == 0:
            return None

        # Reverse the node references inside each complete block of k.
        for start in range(0, n - n % k, k):
            nodes[start:start + k] = nodes[start:start + k][::-1]

        # Re-link the whole list from scratch in the new order.
        for i in range(n - 1):
            nodes[i].next = nodes[i + 1]
        nodes[n - 1].next = None
        return nodes[0]
```

## Time Complexity

**O(n).** The collection walk touches each node once. The reversal loop runs `n // k` times
and each iteration reverses a slice of length `k`, so the slice work totals
`(n // k) * k <= n` element moves. The relink loop is another `n - 1` assignments. Three
linear passes: `3n` operations up to constants, i.e. **O(n)**. So this baseline is *not*
slow — it is already time-optimal.

## Space Complexity

**O(n).** The `nodes` array holds one reference per node — 5000 pointers at the maximum
constraint. Each slice reversal also allocates a temporary list of size `k`, which is
O(k) ⊆ O(n) and transient.

## Why This Approach Is Too Slow / Not Ideal

It is not too slow — it is too *fat*, and the problem tells you so: "Can you solve the
problem in O(1) extra memory space?" The concrete waste is that we materialise an entire
parallel copy of the list's structure (an array of `n` pointers) purely to gain random
access, use that random access for one trivial thing — reversing fixed-size runs — and then
throw it away. A linked list already lets you traverse forward; the only thing the array
bought us is the ability to say "the node at index `start + k - 1`", which we can find by
just walking `k` steps.

There is also a subtler practical objection: rebuilding *every* link in step 4 rewrites
`n - 1` pointers even though most of them (the ones strictly inside an untouched tail, and
`k - 1` of every `k` inside a group) could have been left alone or set once. It is correct,
but it treats the list as an array and forgets it is a list.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Not "repeated" in the usual sense — there is no quadratic blow-up to remove here. What is
*duplicated* is **state**: the array `nodes` is a second, redundant representation of
information the list already encodes. Every entry `nodes[i]` is reachable by following
`next` from the head, so the array stores nothing new. We built it only because the grouping
rule was phrased in terms of indices, and we translated "index" into "array subscript"
instead of into "walk forward that many steps".

The second piece of duplicated work is in the relinking pass. After reversing group `g` in
the array, the links *inside* that group and the link *out of* it are fully determined right
then. Deferring all of them to a final global pass means we re-derive, for every node, a
`next` pointer that in many cases is identical to what it already was.

## What information do I wish I had?

Three specific wishes, and they map one-to-one onto the three pointers the optimal solution
carries:

> **Wish 1:** "Before I start flipping pointers, I want to know whether `k` more nodes
> actually exist."

Because reversal is destructive and the rule is all-or-nothing, this must be answered *first*.
And it can be: from the node before the group, take `k` single steps forward. If you fall off
the end (`None`) mid-count, the group is incomplete and you are done — return immediately,
having changed nothing. If you survive all `k` steps you are standing on the group's last
node, `kth`, which is exactly the node you will need as the group's **new head**. One cheap
walk answers the question *and* hands you a pointer you need anyway. That is the crux of the
whole problem.

> **Wish 2:** "When the group's head becomes its tail, I want something that can point at the
> new head."

The predecessor. For groups 2, 3, ... it is the previous group's new tail. For group 1 there
is no predecessor at all — the *head variable* plays that role, and that asymmetry is where
half of all buggy submissions live. Introduce a **dummy node** in front of the list and the
asymmetry disappears: group 1's predecessor is the dummy, and at the end the answer is
`dummy.next` regardless of how many groups were reversed.

> **Wish 3:** "When I reverse the group, I want its last node to already point at the rest of
> the list, not at `None`."

The textbook `prev = None; while curr: ...` reversal terminates every reversed run with
`None`, which would sever the tail. But that loop's real contract is "each node ends up
pointing at the previous `prev`", so if you *seed* `prev` with the node **after** the group
instead of `None`, the group's old head ends up pointing at the rest of the list for free.
No fix-up step, no second pass. That is why the optimal version captures `group_next = kth.next`
before reversing.

## What data structure or technique provides that?

No data structure at all — that is the point. The three wishes are granted by:

- a **look-ahead count** (`k` forward steps, worst case `n` such steps summed over all
  groups, so still O(n) total),
- a **sentinel/dummy head**, one node, O(1),
- the **standard three-pointer reversal loop** (`prev`, `curr`, `nxt`) with two changes: it is
  seeded with `group_next` rather than `None`, and it is bounded by `curr is not group_next`
  rather than `curr is not None`.

Everything the array was doing is replaced by "walk forward and remember four node handles":
`group_prev`, `kth`, `group_next`, plus the reversal's own `prev`/`curr`/`nxt`.

## What complexity does that remove?

Time stays **O(n)** — it was already optimal, and the look-ahead does not change that: each
node is visited exactly twice, once by the counting walk of its own group and once by the
reversal walk of its own group. `2n` pointer moves, still linear.

Space drops from **O(n) to O(1)**: from an `n`-entry array plus `k`-entry slice temporaries
down to a fixed handful of pointer variables, independent of `n` and `k`. That is precisely
the follow-up the problem asks for, and it is the whole reason to prefer this version.

There is a third, unmeasured gain: the optimal version writes exactly `k + 1` pointers per
group (`k` inside the reversal, one from `group_prev`) and **zero** pointers in the untouched
tail. The brute force rewrites all `n - 1`. Same asymptotics, but the optimal version is the
one that actually honours "leave the last nodes as is".

---

# 7. Optimal Approach

## Core Idea

Put a dummy node in front of the list so every group has a predecessor. Then loop: from the
current predecessor `group_prev`, take `k` steps forward. If you hit `None`, the remaining
tail is short — stop and return `dummy.next` with the tail untouched. Otherwise you are
standing on `kth`, the group's last node; remember `group_next = kth.next`. Reverse the `k`
nodes with `prev` seeded to `group_next`, which leaves the group's old head pointing at the
rest of the list. Finally point `group_prev.next` at `kth` (the new head) and advance
`group_prev` to the group's old head, which is now the group's tail and therefore the next
group's predecessor.

## Why This Works

Each iteration handles exactly one group and re-establishes the same situation one group
further along: everything strictly before `group_prev` is final, `group_prev.next` is the
first unprocessed node, and the unprocessed part is still a well-formed list. Because the
count happens before any mutation, we never begin a reversal we cannot finish, so the
"leave the short tail alone" rule is enforced structurally rather than by patching afterwards.

Because `prev` is seeded with `group_next` rather than `None`, the group's outgoing link is
correct the instant the reversal loop ends — there is no window in which the list is broken
into two pieces. And because `group_prev.next` is only overwritten *after* we have saved it
into `new_group_prev`, the handle on the group's old head (its new tail) is never lost.

## Invariant

At the top of every iteration of the outer `while True`:

1. **`group_prev` is the last node of the finished prefix.** Every node from `dummy` up to
   and including `group_prev` has its final `next` value, and following `dummy.next` from
   the start reaches `group_prev` through nodes that are all final.
2. **`group_prev.next` is the first node of the unprocessed suffix**, and that suffix is an
   intact, correctly linked, null-terminated list containing exactly the nodes that have not
   yet been grouped — in their **original relative order**.
3. **The number of nodes already processed is a multiple of `k`.**

Inside the reversal loop the invariant is the standard one for list reversal, adapted:
`prev` is the head of the already-reversed portion of this group (initially `group_next`,
i.e. "the rest of the list" counts as already-final), `curr` is the next node to flip, and
every node from `group_prev.next` up to but excluding `curr` now points backwards. The loop
ends when `curr is group_next`, at which point `prev == kth` and all `k` nodes have flipped.

On exit — either by the `return` inside the counting loop or by the final group — invariant
(1) plus (2) say the whole list is final, so `dummy.next` is the answer.

---

# 8. Step-by-Step Optimal Algorithm

1. If `head` is `None`, return `head`. If `k == 1`, return `head` — reversing groups of one
   is the identity, so there is nothing to do. (This second guard is an optimisation, not a
   correctness requirement; the general loop handles `k = 1` correctly, it just spends O(n)
   doing nothing.)
2. Create `dummy = ListNode(0, head)` and set `group_prev = dummy`.
3. Loop forever:
4. &nbsp;&nbsp;**Look ahead.** Set `kth = group_prev`. Repeat `k` times: `kth = kth.next`; if
   `kth` is now `None`, fewer than `k` nodes remain — return `dummy.next` immediately, leaving
   the tail exactly as it is.
5. &nbsp;&nbsp;Set `group_next = kth.next` — the first node after this group (possibly `None`).
6. &nbsp;&nbsp;**Reverse the group.** Set `prev = group_next` and `curr = group_prev.next`.
   While `curr is not group_next`: save `nxt = curr.next`; set `curr.next = prev`; set
   `prev = curr`; set `curr = nxt`.
7. &nbsp;&nbsp;**Relink the boundary.** Save `new_group_prev = group_prev.next` — this is the
   group's old head, which is now its tail. Then set `group_prev.next = kth`, attaching the
   finished prefix to the group's new head. Finally set `group_prev = new_group_prev` so the
   next iteration starts from this group's tail.
8. The only exits are the `return dummy.next` in step 4 (short tail) and, when `n` is an exact
   multiple of `k`, the same `return` on the following iteration when `kth` walks off the end
   with `group_prev` sitting on the very last node.

Two ordering rules to say out loud while coding: **count all `k` nodes before flipping any
pointer**, and **save `group_prev.next` before overwriting it**.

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
    def reverseKGroup(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:
        if head is None or k == 1:
            return head

        dummy = ListNode(0, head)
        group_prev = dummy          # last node of the part that is already final

        while True:
            # Look k nodes ahead BEFORE touching anything.
            kth = group_prev
            for _ in range(k):
                kth = kth.next
                if kth is None:
                    return dummy.next   # fewer than k nodes left: leave the tail alone

            group_next = kth.next       # first node after the group we are about to reverse

            # Reverse the k nodes, seeding prev with group_next so the old head
            # ends up pointing at the rest of the list.
            prev, curr = group_next, group_prev.next
            while curr is not group_next:
                nxt = curr.next
                curr.next = prev
                prev = curr
                curr = nxt

            # group_prev.next is still the group's OLD head, which is now its tail.
            new_group_prev = group_prev.next
            group_prev.next = kth       # kth is the group's new head
            group_prev = new_group_prev
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n).** Count the pointer moves per node. For each complete group of `k` nodes, the
look-ahead loop takes `k` steps and the reversal loop takes `k` iterations, so a node is
touched exactly twice — once being counted, once being flipped. There are `⌊n/k⌋` complete
groups, contributing `2 * k * ⌊n/k⌋ <= 2n` steps. The final, failed look-ahead walks at most
`k - 1 <= n` more nodes before hitting `None`, and the short tail is never touched again.
Total work is bounded by `3n` pointer dereferences, i.e. **O(n)**, with a small constant and
no allocation inside the loop.

The bound is independent of `k`: a large `k` means few groups with long walks, a small `k`
means many groups with short walks, and the product is `n` either way. `k = 1` is the case
that runs the outer loop the most times (`n` of them), which is exactly why the early return
for `k == 1` is worth having.

## Space Complexity

**O(1).** One dummy node plus six pointer variables — `group_prev`, `kth`, `group_next`,
`prev`, `curr`, `nxt` — regardless of `n` and `k`. There is no recursion, so no call stack
cost, and nothing is allocated per group. This is the O(1)-memory answer the follow-up asks
for. The `ListNode` dummy is a single object, not `n` of them, so it does not change the
class.

---

# 11. Why Is This Optimal?

**Time: optimal, with a defensible lower bound.** Any correct algorithm must read every node
at least once. Suppose an algorithm never visited node `v`; an adversary can change what `v`
points at (or how many nodes follow it) without the algorithm noticing, which changes both
where the group boundaries fall and the output. So Ω(n) reads are necessary, and this
algorithm is O(n). Up to constant factors it cannot be beaten.

**Space: optimal.** O(1) auxiliary is a hard floor for any algorithm that returns something,
and we achieve it. The problem's own follow-up confirms this is the intended target.

The honest caveat is about constants rather than asymptotics: this version reads each grouped
node twice (once counted, once reversed). You can get to one pass per node by computing
`n` up front with a single traversal and then reversing `⌊n/k⌋` groups blindly — but that is
also two passes over the list overall, so it buys nothing real. It is a fine thing to mention
and a bad thing to spend interview minutes implementing.

---

# 12. Correctness Reasoning

**The short tail is never damaged.** The only mutations are inside a group whose `k`-node
existence was confirmed by the look-ahead in the same iteration. When the look-ahead fails,
it does so *before* any assignment in that iteration, and returns immediately. So a tail of
fewer than `k` nodes has zero pointer writes performed on it and comes back byte-for-byte as
it arrived. This is why the count must precede the flip and not be interleaved with it.

**Each group ends up correctly reversed.** The inner loop is the standard reversal with a
different sentinel. Entering it, `prev = group_next` and `curr` is the group's first node.
Each pass makes `curr` point at the previous `prev` and advances both. After `i` passes, the
first `i` nodes of the group point backwards and `prev` is the `i`-th node. The loop stops
when `curr is group_next`, which happens after exactly `k` passes because the group's `k`
nodes were in a contiguous run ending at `kth` whose `next` is `group_next`. At that moment
`prev == kth` and all `k` nodes have been flipped, with the group's original first node
pointing at `group_next`.

**Boundaries are stitched correctly.** During the inner loop nothing writes `group_prev.next`,
so it still holds the group's original head — now the group's tail. We save it as
`new_group_prev`, then set `group_prev.next = kth`, so the finished prefix now points at the
group's new head. The chain reads: prefix → `kth` → ... → old head → `group_next` → rest.
Setting `group_prev = new_group_prev` re-establishes invariant (1): the finished prefix now
extends through this entire group, and `group_prev.next` (which the reversal set to
`group_next`) is the first unprocessed node.

**No cycles and no lost nodes.** Every pointer write either points a node at its predecessor
within the same group (inner loop), or points the prefix's last node at `kth` (boundary
relink). Each such write targets a node strictly later in the *original* order than the
group's start, or strictly earlier within the group, and the group's outgoing edge always
leads to `group_next`, which is strictly beyond the group. Following the result from `dummy`
therefore always makes forward progress in terms of "groups completed", so no cycle can form,
and every node keeps exactly one incoming link.

**It terminates.** Every iteration that does not return advances `group_prev` past `k` nodes
of the original list. Since `n` is finite, after at most `⌊n/k⌋` iterations the look-ahead
must hit `None` and return.

**Values are never read or written.** The only field touched is `.next`, satisfying "you may
not alter the values in the list's nodes".

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| `k = 1` | `[1,2,3,4,5], k=1` | Reversing "groups of one" and producing a self-loop, or an off-by-one that reverses pairs | Early `return head`; even without the guard, the reversal loop runs zero net changes per group |
| Single node | `[7], k=1` | Null-pointer walk off the end, or returning `dummy` instead of `dummy.next` | `k == 1` guard returns `head` unchanged |
| `k = n`, whole list is one group | `[1,2,3,4], k=4` | Losing the head because `group_prev` was the real head instead of a dummy | Dummy owns the new head; returns `dummy.next = 4` |
| `n` is an exact multiple of `k` | `[1,2,3,4,5,6], k=3` | Reversing a nonexistent extra group, or falling into `None.next` on the final look-ahead | After the last group, `kth = kth.next` hits `None` on the first step and returns |
| Short tail of exactly `k-1` | `[1,2,3,4,5,6,7], k=4` | Partially reversing the tail, or reversing it entirely | Look-ahead fails before any write, so `[5,6,7]` is untouched |
| Two adjacent full groups | `[1,2,3,4], k=2` | Group 1's tail left pointing at group 2's *old* head, giving `[2,1,3,4]` or a cycle | `prev` is seeded with `group_next`, so node 1 points at node 3 *before* group 2 is reversed, and `group_prev` then moves onto node 1 |
| Duplicate values / value `0` | `[2,2,2,2,2], k=2`, `[0,0,1], k=2` | "Verifying" by printing values, which looks right even when links are wrong; treating `0` as falsy in a `while node.val:` style check | Only `.next` and `is None` are ever tested; the verify script asserts node **identity**, not values |
| Maximum length with `k = 1` | `n = 5000, k = 1` | A recursive solution raising `RecursionError` at depth 5000 | The iterative version uses no stack at all; this is the case that decides iterative over recursive |

---

# 14. Dry Run the Optimal Solution

`head = 1 → 2 → 3 → 4 → 5`, `k = 3`. Write `D` for the dummy.

**Iteration 1** — look-ahead from `group_prev = D`:

| step | `kth` after step | `None`? |
| ---- | ---------------- | ------- |
| 1 | node 1 | no |
| 2 | node 2 | no |
| 3 | node 3 | no → full group confirmed |

`group_next = kth.next =` node 4. Reversal with `prev = 4`, `curr = 1`:

| pass | `curr` | `nxt` | write | `prev` after | `curr` after | list state |
| ---- | ------ | ----- | ----- | ------------ | ------------ | ---------- |
| 1 | 1 | 2 | `1.next = 4` | 1 | 2 | `D→1→4→5`, and `2→3→4→5` dangling |
| 2 | 2 | 3 | `2.next = 1` | 2 | 3 | `2→1→4→5` |
| 3 | 3 | 4 | `3.next = 2` | 3 | 4 | `3→2→1→4→5` |
| — | 4 | — | loop stops: `curr is group_next` | 3 (`== kth`) | 4 | — |

Boundary relink: `new_group_prev = D.next =` node 1; `D.next = kth =` node 3; `group_prev` =
node 1. Full list is now `D → 3 → 2 → 1 → 4 → 5`.

**Iteration 2** — look-ahead from `group_prev = ` node 1:

| step | `kth` after step | `None`? |
| ---- | ---------------- | ------- |
| 1 | node 4 | no |
| 2 | node 5 | no |
| 3 | — | **yes** → return `dummy.next` |

Returned list: `3 → 2 → 1 → 4 → 5`. The tail `4 → 5` was never written to.

---

# 15. How I Would Explain This While Coding

> "I'll put a dummy in front so the first group isn't a special case — its predecessor is the
> dummy, and at the end I just return `dummy.next`. Then I loop one group at a time.
>
> First thing in each iteration, before I touch a single pointer, I walk `k` steps forward
> from `group_prev`. If I hit `None` during that walk, there aren't `k` nodes left, so the
> tail stays as it is and I return right there — that's the 'leave the last nodes as is' rule,
> and it has to be checked first because once I start flipping I can't undo it. If the walk
> succeeds I'm standing on `kth`, which is the last node of this group and therefore the node
> that's about to become its head. So the counting walk pays for itself twice.
>
> I grab `group_next = kth.next` before reversing, and then I run the normal three-pointer
> reversal — but I seed `prev` with `group_next` instead of `None`, and I stop when `curr`
> reaches `group_next` instead of when it reaches `None`. That way the group's old head ends
> up pointing at the rest of the list automatically; I don't need a fix-up pass.
>
> Last bit is the stitching. `group_prev.next` is still the group's old head, which is now the
> group's tail, so I save that into `new_group_prev` first, then point `group_prev.next` at
> `kth`, then move `group_prev` onto the saved node. If I did those in the other order I'd
> overwrite the only handle I have on the group's tail and lose the rest of the list.
>
> That's O(n) time — each node is walked once for counting and once for reversing — and O(1)
> space, which is what the follow-up asks for."

---

# 16. How I Should Code It in an Interview

1. Guard: `if head is None or k == 1: return head`. Say why `k == 1` is there — correctness
   does not need it, but it turns the worst case (`n` groups of one) into an O(1) return.
2. `dummy = ListNode(0, head)` and `group_prev = dummy`. Name what `group_prev` means the
   moment you write it: *the last node of the part that is already final*.
3. `while True:` with the look-ahead as the very first thing inside. Write the `return
   dummy.next` inside the counting loop — that is the loop's exit as well as the algorithm's.
4. `group_next = kth.next` on its own line, before any reversal.
5. The reversal, seeded with `group_next` and bounded by `curr is not group_next`.
6. The three boundary lines, in this order: save, relink, advance.

The order-of-operations traps that actually break submissions here:

> **Count all `k` nodes before flipping any pointer.** The tempting version reverses as it
> walks and then tries to "undo" if it runs out. Undoing a partial reversal requires either a
> second reversal pass or having kept the old head — both are strictly more code than counting
> first, and both are where people run out of time.

> **Save `group_prev.next` before you overwrite it.** `group_prev.next = kth` destroys your
> only pointer to the group's tail. Write `new_group_prev = group_prev.next` first. Doing
> these two in the wrong order truncates the list at the end of the first group — the classic
> symptom is `[3,2,1]` instead of `[3,2,1,4,5]`.

> **Seed `prev` with `group_next`, not `None`.** With `None` the group's old head terminates
> the list and everything after the first group vanishes. If you insist on the `None`-seeded
> textbook reversal, you must add `group_prev.next.next = group_next` afterwards — an extra
> line and an extra chance to get it wrong.

> **Stop the reversal at `group_next`, not at `None`.** Using `while curr is not None` reverses
> the entire remaining list instead of just this group.

> **Return `dummy.next`, not `head`.** After the first group, `head` is no longer the head —
> it is the first group's tail. Returning it gives a suffix of the correct answer.

> **Compare nodes with `is` / `is not`, not `==`.** For a plain `ListNode` these coincide
> (no `__eq__` is defined), but `is` states the intent — identity, not value — and if the
> interviewer's `ListNode` ever defines `__eq__` by value, `==` silently breaks on duplicate
> values, which the constraints allow.

Finally: **draw it**. Three boxes and four arrows on the whiteboard, with the pointer names
written on the arrows, prevents more bugs in this problem than any amount of careful typing.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
head = [1,2,3,4,5], k = 2
Expected: [2,1,4,3,5]
Two full groups plus a leftover of one. Catches the boundary relink: if group 1's tail
is not re-pointed correctly you get [2,1,3,4,5] or a truncated [2,1]. Also catches
reversing the trailing [5].
```

```text
head = [1,2,3,4,5], k = 3
Expected: [3,2,1,4,5]
One full group and a short tail of 2. Catches a look-ahead that reverses whatever is left,
which would give [3,2,1,5,4].
```

```text
head = [1,2,3,4], k = 4
Expected: [4,3,2,1]
k equals n exactly. Catches losing the head (no dummy → returns [1] or the old head), and
catches a final look-ahead that dereferences None after the last group.
```

```text
head = [1,2,3,4,5], k = 1
Expected: [1,2,3,4,5]
Identity case. Catches an off-by-one in the group size and any code that self-links a
single node into a cycle. Verify by walking the list with a step counter, not by trusting
that it printed something.
```

```text
head = [2,2,2,2,2], k = 2
Expected: [2,2,2,2,2] — but check node IDENTITY, not values
Duplicate values make a value-based check useless: a solution that swapped values instead
of nodes, or that dropped a node, prints the same string. Assert the returned list has
exactly the same set of node objects as the input and no cycle.
```

```text
head = list(range(5000)), k = 1
Expected: unchanged, and no RecursionError
Maximum constraints on the recursion-depth axis. This is the test that fails the naive
recursive solution (depth 5000 > CPython's default limit of 1000) and passes the iterative one.
```

---

# 18. Common Interview Mistakes

- **Reversing first and checking length afterwards.** The single most common structural error.
  Once you have flipped pointers you have destroyed the information you would need to put the
  tail back. Check, then flip.
- **Forgetting the dummy** and special-casing the first group with `if group_prev is None`.
  It is writable, but it doubles the boundary logic and is the usual source of "the head is
  wrong but the rest is right".
- **Overwriting `group_prev.next` before saving it**, which drops the tail of the list from
  the first group onward.
- **Seeding the reversal with `None`**, severing everything after the current group.
- **Bounding the reversal with `curr is not None`**, which reverses the whole remaining list
  and produces a fully reversed list rather than a k-grouped one.
- **Returning `head`** at the end instead of `dummy.next`.
- **Swapping values instead of nodes.** Explicitly forbidden by the statement, and easy to do
  by accident if you "verify" your reasoning on paper with values rather than boxes.
- **Recursing.** It is elegant and it is the answer many people memorise, but at `n = 5000,
  k = 1` it raises `RecursionError` on a perfectly legal input, and it uses O(n/k) stack —
  directly contradicting the stated follow-up. Mention it, then write the iterative one.
- **Testing only with distinct values.** With `[1,2,3,4,5]` a value-based comparison catches
  most bugs; with duplicates it catches almost none. The interviewer's hidden tests include
  duplicates because the constraints allow them.
- **Not noticing the second exit.** When `n` is an exact multiple of `k`, the loop must
  survive one extra look-ahead that immediately hits `None`. Code that assumes it always has
  at least one node to walk to will raise `AttributeError: 'NoneType' object has no attribute
  'next'` here.

---

# 19. Pattern Recognition

## Main Pattern

**In-place linked-list block reversal**: a dummy head, a `group_prev` handle on the finished
prefix, a look-ahead to validate a fixed-size block, and the three-pointer reversal loop
re-seeded so the block's outgoing edge is correct by construction.

## What clues should make me think of it?

- The problem says **"reverse"** and **"in place" / "only nodes may be changed"** in the same
  breath. That combination always means pointer surgery, never value shuffling.
- The transformation **moves the head**, or moves the head of any segment. That is the
  standing signal for a **dummy/sentinel node**.
- The operation is **conditional on a length you must discover** (`k` nodes must exist) and is
  **destructive**. That is the signal for a **look-ahead / validate-then-mutate** structure.
- A follow-up asking for **O(1) memory** on a linked list means: no array of nodes, no
  recursion, just pointers.
- The same skeleton covers *Reverse Linked List II* (reverse positions `left..right` — one
  group instead of many), *Swap Nodes in Pairs* (this problem with `k = 2`), and *Rotate
  List* (find the split point by counting, then relink).

## When should I NOT use this pattern?

- When **values may be modified**. Then collect values, permute, write back — far less code,
  same complexity, and no pointer bugs. Always ask.
- When the list is **doubly linked**. You get `prev` for free, so the three-pointer dance
  becomes a simpler swap of `next`/`prev` per node — but remember you now have twice as many
  pointers to keep consistent at the boundaries.
- When the required reordering is **not a block reversal** — e.g. *Reorder List*
  (`L0→Ln→L1→Ln-1→…`) needs find-middle plus reverse-half plus merge, and *Sort List* needs
  merge sort. Trying to force those into a k-group loop is worse than using the right shape.
- When you need **random access repeatedly** (many queries, not one pass). Then materialising
  the array is the right call and O(n) space is the correct trade.

## Related pattern

**Reverse a linked list** (LeetCode 206) is the atom this is built from, and *Swap Nodes in
Pairs* (24) is literally this problem with `k` hard-coded to 2 — a good sanity check when you
are unsure of your boundary logic, because you can write the `k = 2` version by hand and see
whether your general code produces the same links. On the array side, the same
"validate-then-transform in fixed blocks" idea shows up in chunked/batched processing, but
without the pointer hazards.

---

# 20. Interview Follow-Ups

**"Can you do it in O(1) extra memory?"**
That is the solution above: a dummy plus six pointers, no recursion, no array. Say explicitly
that recursion does *not* count as O(1) because the call stack grows as `n/k`.

**"What if the leftover tail should also be reversed?"**
Change the look-ahead so that running out of nodes is not fatal: count how many nodes actually
remain (`m < k`), and if `m > 0` reverse that block of `m` with the same loop, seeding `prev`
with `None` this time since there is nothing after it. Alternatively, do the count first and
reverse blocks of `min(k, remaining)`.

**"What if you should group from the end instead of the front?"**
Reverse the entire list, run this algorithm with the same `k`, and reverse it again — three
O(n) passes and no new logic. Or compute `n` first and skip the initial `n % k` nodes before
starting, which is one pass cheaper.

**"Do it recursively."**
See section 21. Then immediately name the cost: O(n/k) stack, and a hard failure at
`n = 5000, k = 1` under CPython's default recursion limit.

**"What if `k` is larger than the list?"**
Return the list unchanged. The current code already does this — the very first look-ahead
walks off the end and returns `dummy.next`, which is the original head. Worth pointing out
that no special case is needed.

**"Reverse every second group only."**
Keep a group counter. On a group you want to skip you still need the look-ahead (to know a
full group exists, if the rule requires it), but instead of reversing you just walk
`group_prev` forward `k` nodes. The skeleton does not change.

**"How would you test this without a debugger?"**
Assert three things after every run: the multiset of **node identities** is unchanged, the
list is acyclic (walk with a bounded counter, or Floyd's cycle detection), and the value
sequence matches an independently computed reference. Values alone are not enough when
duplicates are allowed.

---

# 21. Alternative Optimal Approach

**Recursive block reversal.**

The recursion is genuinely clean: check that `k` nodes exist; if not, return `head` unchanged.
Otherwise solve the rest of the list first, then reverse this block with the recursive result
as the initial `prev` — which is exactly the "seed `prev` with what comes after" trick, only
the seeding happens through the return value.

```python
from typing import Optional


class SolutionRecursive:
    def reverseKGroup(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:
        # Check that a full group of k exists before committing to reverse it.
        node = head
        for _ in range(k):
            if node is None:
                return head
            node = node.next

        # node is the (k+1)-th node; solve the rest first.
        prev = self.reverseKGroup(node, k)

        curr = head
        for _ in range(k):
            nxt = curr.next
            curr.next = prev
            prev = curr
            curr = nxt

        return prev     # the old k-th node is the new head of this group
```

- Time: **O(n)** — same two touches per node as the iterative version.
- Space: **O(n / k)** call frames. For `k = 1` and `n = 5000` that is 5000 frames, which
  exceeds CPython's default recursion limit of 1000 and raises `RecursionError`. The verify
  script for this problem asserts that failure deliberately, so the tradeoff is documented
  rather than assumed.

Why the iterative version is the primary answer: the problem's own follow-up asks for O(1)
memory, and the recursive version cannot provide it. Why the recursive version is still worth
knowing: it is much easier to *derive* under pressure — no dummy node, no `group_prev`
bookkeeping, and the boundary relink is handled by the return value. If you are stuck, write
this one, get it correct, state the stack cost yourself, and then convert it. Converting a
working recursion into a loop is a much better use of the remaining time than staring at
pointer diagrams.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** In-place k-block linked-list reversal — dummy head, look-ahead check, three-pointer
reversal seeded with the node after the group
**Brute Force:** Push every node object into an array, reverse each complete slice of `k`,
rebuild all `next` pointers
**Brute Time:** O(n) — but O(n) space, which the stated follow-up forbids
**Bottleneck:** The array is a redundant copy of structure the list already has; it exists only
to turn "index" into "subscript"
**Key Insight:** Walking `k` steps forward both **proves** a full group exists and **lands you
on `kth`**, the group's future head — one cheap walk answers the precondition and hands you the
pointer you need
**Optimal Algorithm:** `dummy → group_prev`; count `k` ahead (return `dummy.next` on `None`);
`group_next = kth.next`; reverse with `prev = group_next`, stopping at `group_next`; save
`group_prev.next`, set `group_prev.next = kth`, advance `group_prev` to the saved node
**Optimal Time:** O(n) — each node counted once and flipped once
**Optimal Space:** O(1) — one dummy plus six pointers, no recursion
**Invariant:** At the top of each iteration, everything up to `group_prev` is final,
`group_prev.next` starts an intact suffix in original order, and a multiple of `k` nodes are done
**Main Edge Case:** Short tail (`n % k != 0`) must come back completely untouched — and
`n` an exact multiple of `k` must survive one extra look-ahead that hits `None`
**Main Coding Trap:** Count before you flip; save `group_prev.next` before you overwrite it

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py`
files, no notebooks. Searching by problem title, by LeetCode slug (`reverse-nodes-in-k-group`),
by the normalised filename `044_reverse_nodes_in_k_group`, and by the method name
`reverseKGroup` turned up nothing to audit.

If an implementation shows up here later, the five things to check it against are: (a) does it
verify that `k` nodes remain **before** mutating any pointer, (b) does it use a dummy head (or
otherwise get the returned head right when the first group is reversed), (c) is the reversal
loop seeded and bounded by `group_next` rather than `None`, (d) does it save `group_prev.next`
before overwriting it, and (e) is it iterative — a recursive version is correct but uses
O(n/k) stack and will raise `RecursionError` at `n = 5000, k = 1`, so it fails the stated
O(1)-memory follow-up.
