# Merge Two Sorted Lists

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/merge-two-sorted-lists
**Topics:** Linked List, Recursion
**Main Pattern:** Two-pointer merge with a dummy head (splice nodes, don't copy values)
**CSV Position:** 50
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We get the heads of two singly-linked lists. Each one is already sorted in non-decreasing
order. We must produce one sorted list containing all the nodes of both, and return its head.

The wording detail that changes the algorithm:

> "The list should be made by **splicing together the nodes** of the first two lists."

That is not decorative. It says the output must be built by **re-pointing the `next` fields of
the existing nodes**, not by reading their values into a new chain of freshly allocated nodes.
A solution that harvests values and rebuilds is still accepted by the judge, but in an
interview it is the wrong answer to the question that was asked, and the follow-up ("do it
without allocating") arrives immediately.

Other details that matter:

- Either list — or both — may be **empty**. `0` is in the node-count range, so the very first
  thing the code touches (`list1.val`) can be a `None` dereference if you are careless.
- Values may be **negative** (`-100 <= val <= 100`) and may **repeat**, both within one list
  and across the two lists.
- "Non-decreasing", not "increasing" — equal adjacent values are legal.
- Both lists are at most 50 nodes, so `n + m <= 100`. Nothing here is a performance problem;
  the difficulty is entirely pointer discipline.

What actually makes it hard: nothing algorithmic. The hard part is writing pointer code that
handles the empty cases, never loses the tail of the longer list, never creates a cycle, and
does not need a special branch for "this is the first node I'm emitting". Interviewers use
this problem to see whether you can write clean pointer code and *say why it is correct*.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, emphasising that both inputs are **already sorted** and that we are asked to
   **splice**, not rebuild.
2. Ask the two questions the statement leaves genuinely open (mutating the inputs, tie order).
3. Walk the smallest interesting example by hand, including one tie.
4. Name the sort-based baseline *and* immediately say why it throws away information, then
   move to the merge.

Something you could actually say:

> "So both lists are already sorted, and I need one sorted list out of them. The statement
> says to splice the existing nodes together, so I want to be rewiring `next` pointers rather
> than allocating a new list. The lazy version is to dump every value into an array, sort it,
> and rebuild — that's O(N log N) and it allocates N new nodes, and it ignores the fact that
> both inputs are already sorted. Since each list is sorted, its head is its own minimum, so
> the smallest remaining value overall is just the smaller of the two heads — one comparison.
> That means I can walk both lists once with two pointers. Let me try `[1,2,4]` and `[1,3,4]`:
> the two heads tie at 1, I take one of them, and so on. I'll use a dummy head node so I don't
> need a special case for the first node I emit."

---

# 3. Clarifying Questions

- Am I allowed to **mutate the input lists**? (Splicing destroys them; if the caller still
  needs them, I have to allocate.) The statement implies yes, but say it out loud.
- When the two heads are **equal**, does it matter which list's node goes first? (For this
  problem, no — but if this merge is the combine step of a merge sort, taking `list1` first
  is what makes the sort *stable*, so I'll use `<=` and mention it.)
- Should the returned list be a fresh list or is returning one of the input heads acceptable?
  (For `list1 = []`, the natural answer is literally `list2`'s own head node.)
- Is the input guaranteed sorted, or should I validate it?

**Which constraints decide the algorithm:** the node counts are tiny (`<= 50` each), so
complexity is *not* the constraint that matters here — even the O(N log N) rebuild would pass.
What decides the approach is the phrase "splicing together the nodes", which is a space and
allocation requirement, plus the `0` lower bound on node count, which forces explicit
`is None` handling. The `-100 <= val <= 100` range matters only in that negative values rule
out any sentinel trick like "use 0 as a floor".

---

# 4. What Should I Notice?

### "Both lists are sorted in non-decreasing order"

This is the single most important word in the statement. A sorted list has a property that a
general list does not: **its first element is its minimum.** So if I have consumed a prefix of
each list, the smallest value I have not yet emitted is guaranteed to be one of the two current
heads. Finding the global minimum of everything remaining costs **one comparison**, not a scan.
Any time an input is pre-sorted and you find yourself sorting again, you are paying for
information you were given for free.

### Two sequences, one output, produced in order

That shape — walk two ordered inputs, repeatedly take from whichever is smaller — is the
**merge** primitive. Once you see it, the pointer count is fixed: one pointer per input, plus
one pointer to the tail of the output.

### "Splicing together the nodes"

A linked list can be reordered by writing `next` fields, with no data movement at all. That is
the structural advantage a linked list has over an array — and it is exactly why this problem
is posed on lists rather than arrays. It tells me the target space complexity is **O(1)
auxiliary**, and that the answer should allocate zero new nodes.

### The node count range starts at 0

`[]` is a legal input for either or both lists. So the algorithm must survive `list1 is None`
before it ever reads `list1.val`, and the "merged" result may legitimately be `None`. This is
the source of most wrong submissions on this problem.

### The output's first node is not known until the first comparison

It could come from either list. Rather than writing `if merged_head is None: merged_head = ...`
inside the loop, allocate a throwaway node **before** the loop and always append after it. The
**dummy head** turns "sometimes I'm setting the head, sometimes I'm setting a `next`" into
"I'm always setting a `next`". That is a technique, not a hack, and it shows up in every
linked-list problem that can produce an empty or reordered prefix.

---

# 5. Brute-Force Approach

## Intuition

Forget that the lists are sorted. Read every value out of both lists into a Python list, sort
it, and build a new linked list from the sorted values. It is obviously correct, because
sorting is obviously correct, and it needs no pointer reasoning at all.

## Algorithm

1. Walk `list1` from head to `None`, appending each `node.val` to `values`.
2. Walk `list2` the same way.
3. Sort `values` ascending.
4. Create a dummy node and a `tail` pointer at it.
5. For each value in `values`, allocate a **new** `ListNode` and append it after `tail`, then
   advance `tail`.
6. Return `dummy.next`.

## Python Code

```python
from typing import List, Optional


# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next


class SolutionBruteForce:
    def mergeTwoLists(
        self, list1: Optional[ListNode], list2: Optional[ListNode]
    ) -> Optional[ListNode]:
        values: List[int] = []

        node = list1
        while node is not None:
            values.append(node.val)
            node = node.next

        node = list2
        while node is not None:
            values.append(node.val)
            node = node.next

        values.sort()

        # Build a brand-new chain of brand-new nodes.
        dummy = ListNode()
        tail = dummy
        for value in values:
            tail.next = ListNode(value)
            tail = tail.next

        return dummy.next
```

## Time Complexity

Let `n = len(list1)` and `m = len(list2)`, and `N = n + m`. The two harvesting walks visit each
node exactly once, so they cost `n + m = N` steps. The rebuild loop runs `N` times, one
allocation each. Both are linear. The sort dominates: Python's `list.sort` is a comparison
sort, so it is `O(N log N)` in the worst case. Total: **O(N log N)**, with the sort being the
only super-linear term.

(Timsort happens to detect the two ascending runs and merge them in O(N) here — but you cannot
lean on that in an interview. Analyse the algorithm you wrote, not the library's best case.)

## Space Complexity

**O(N)**, and it is O(N) twice over: the `values` list holds all `N` integers, and the rebuild
allocates `N` brand-new `ListNode` objects. The original `N` nodes become garbage.

## Why This Approach Is Too Slow / Not Ideal

Two concrete complaints, and the second is the bigger one.

**It re-derives order it was handed.** Sorting `N` arbitrary values requires
`Ω(N log N)` comparisons in the comparison model, and `values.sort()` pays for that generality.
But most of those comparisons are between two elements *from the same input list*, whose
relative order was already fixed by the problem statement. Comparing `list1[3]` against
`list1[7]` is pure waste — the input already told us which comes first. The only comparisons
that carry new information are **cross-list** comparisons, and there are at most `N - 1` of
those.

**It ignores the actual instruction.** The statement asks for a list "made by splicing together
the nodes". This version returns a list whose nodes are all newly allocated and shares no node
with either input. On a 50-node list nobody will notice; on a merge-sort over a million-node
list, allocating a fresh copy on every merge level is the difference between an O(1)-space
sort and an O(N)-space one. If the interviewer's next question is "now do it without extra
space", this approach has nothing to offer.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

The sort treats the `N` values as an unordered bag. Concretely, `values.sort()` will at some
point compare two values that came from `list1` and decide which is smaller — a fact that was
already encoded in `list1`'s `next` pointers before the function was called. Every intra-list
comparison the sort performs is a re-derivation of given information.

Quantify the gap. Sorting a bag of `N` values needs `Ω(N log N)` comparisons. But the number of
*genuinely unknown* facts here is much smaller: the only thing we do not know is how the two
sorted runs interleave, and an interleaving is fully determined by `N - 1` cross-list
comparisons in the worst case. So the sort is doing `Θ(N log N)` work to extract `O(N)` bits of
new information.

The second kind of waste is allocation: `N` new nodes, when the answer could be assembled from
the `N` nodes we were already given.

## What information do I wish I had?

> "At every step, I wish I could ask in O(1): **of everything I have not yet emitted, which
> single node holds the smallest value?**"

If I could answer that in constant time, I could build the output greedily — emit the current
minimum, remove it from consideration, repeat — and the whole merge would be `N` constant-time
steps.

## What data structure or technique provides that?

Here is the pleasant surprise: **no data structure at all.** The property I wished for is
already true, for free, because of sortedness.

The argument: suppose I have consumed a prefix of `list1` and a prefix of `list2`, and `list1`
and `list2` now point at the first unconsumed node of each. Because `list1` is non-decreasing,
every unconsumed node of `list1` has value `>= list1.val`, so `list1.val` is the minimum of
what remains in `list1`. Same for `list2`. The unconsumed nodes are exactly the union of those
two suffixes, so the global minimum of what remains is `min(list1.val, list2.val)` — a single
comparison between two `int`s.

So the technique is a **two-pointer merge**: one cursor per input list, advanced independently,
each moving forward only.

Two supporting techniques make the code clean rather than fiddly:

- **A dummy head node.** The first node of the output can come from either list, so without a
  dummy every iteration needs `if output_head is None: output_head = node else: tail.next = node`.
  Allocating one throwaway node before the loop means the code is always `tail.next = node`,
  and the real head is recovered at the end as `dummy.next`.
- **Attaching the remainder in one move.** When one list runs out, the other's remaining nodes
  are already a sorted chain, and every one of them is `>=` the last node emitted. So they can
  be linked in with a **single pointer write** — `tail.next = remainder` — instead of being
  copied one at a time. This is a linked-list-only trick; the array version of this problem
  (LC 88) has to copy the tail element by element.

## What complexity does that remove?

- **The log factor.** `O(N log N)` → `O(N)`. Every node is examined exactly once, and the
  number of comparisons drops to at most `N - 1`.
- **All of the allocation.** `O(N)` new nodes → **zero**. Auxiliary space goes from `O(N)` to
  `O(1)`: one dummy node and three pointers, regardless of how long the lists are.
- **The `values` array.** No intermediate materialisation of the data at all.

The trade is that the input lists are destroyed — after the call, following `list1`'s old head
walks through the merged list, not through the original `list1`. That is exactly what
"splicing" means, and it is the right trade here. It is also the one thing to flag out loud, in
case the caller needed the originals.

---

# 7. Optimal Approach

## Core Idea

Keep a cursor on each input list and a `tail` pointer on the output. Repeatedly compare the two
cursors' values, splice the smaller node onto `tail`, and advance that list's cursor. When
either list is exhausted, link the entire remainder of the other list on in one write.

Nothing is copied. Every node in the result is a node from an input list; only `next` fields
change.

## Why This Works

The merge emits nodes in non-decreasing order because of the argument in section 6: at the
moment of each splice, the node chosen is the minimum over **all** unconsumed nodes, so it is
`>=` everything already emitted and `<=` everything still to come.

The part that deserves a sentence of its own is why overwriting `tail.next` is safe. When we
write `tail.next = list1`, we destroy whatever `tail.next` pointed at before. What was that?
`tail` is the node we spliced on the previous iteration, so `tail.next` was that node's original
successor in *its own* list — and that successor is precisely the node currently held by the
`list1` or `list2` variable. The pointer we are overwriting is a duplicate of information we
already have in a local variable. Nothing is lost, which is why the merge can be done in place
with no temporary storage.

## Invariant

At the top of every loop iteration:

1. `dummy.next … tail` is a chain of the nodes consumed so far, in non-decreasing order.
2. `list1` and `list2` point at the first **unconsumed** node of their respective lists (or
   `None` if that list is exhausted), and each remaining suffix is still sorted.
3. Every unconsumed value is `>= tail.val` (vacuously true while `tail is dummy`).
4. Every node of the two inputs is in exactly one of three places — the consumed chain, the
   `list1` suffix, or the `list2` suffix. No node is duplicated or dropped.

Invariant 3 is what makes appending legal without re-checking order. Invariant 4 is what
guarantees the output has exactly `n + m` nodes and no cycle: a node enters the consumed chain
only when its list's cursor moves past it, and cursors never move backwards.

When the loop exits, at least one of `list1`/`list2` is `None`, and by invariant 3 the other's
entire suffix belongs after `tail` in sorted order — which is why the one-line remainder attach
is correct.

---

# 8. Step-by-Step Optimal Algorithm

1. Create `dummy = ListNode()`. Its value is never read.
2. Set `tail = dummy`. `tail` always points at the last node of the merged chain so far.
3. While **both** `list1` and `list2` are non-`None`:
   1. If `list1.val <= list2.val`: set `tail.next = list1`, then advance `list1 = list1.next`.
   2. Otherwise: set `tail.next = list2`, then advance `list2 = list2.next`.
   3. Advance `tail = tail.next` so it points at the node just spliced.
4. The loop ended because one list is exhausted. Attach whatever is left:
   `tail.next = list1 if list1 is not None else list2`.
   If both are `None` this writes `None`, which correctly terminates the list.
5. Return `dummy.next` — **not** `dummy`.

Two ordering details worth stating out loud while you write it:

- Inside a branch, `tail.next = list1` must come **before** `list1 = list1.next`, otherwise you
  splice the wrong node and skip one.
- `tail = tail.next` must come **after** the splice, and it must happen on every iteration.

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
    def mergeTwoLists(
        self, list1: Optional[ListNode], list2: Optional[ListNode]
    ) -> Optional[ListNode]:
        dummy = ListNode()  # placeholder so the first real node needs no special case
        tail = dummy        # always the last node of the merged list built so far

        while list1 is not None and list2 is not None:
            if list1.val <= list2.val:
                tail.next = list1
                list1 = list1.next
            else:
                tail.next = list2
                list2 = list2.next
            tail = tail.next

        # At most one list still has nodes, and it is already sorted and already
        # >= everything spliced in so far, so attach the whole remainder at once.
        tail.next = list1 if list1 is not None else list2

        return dummy.next
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n + m)**, where `n` and `m` are the two list lengths.

Derivation: each loop iteration advances exactly one of the two cursors by exactly one node,
and neither cursor ever moves backwards. So the number of iterations is bounded by the total
number of nodes that can be stepped over, `n + m`; in fact the loop stops as soon as the
shorter list is used up, so it runs at most `min(n, m) + max(n, m) - (remainder length)` times.
Each iteration is a fixed amount of work: one integer comparison, two pointer writes, two
pointer reads. The remainder attach is **one** pointer write regardless of how many nodes are
left — this is the specific place where a linked list beats an array. Total comparisons: at
most `n + m - 1`.

## Space Complexity

**O(1) auxiliary.** We allocate exactly one `ListNode` (the dummy) and hold three references
(`dummy`, `tail`, plus the reassigned `list1`/`list2` parameters). None of that grows with the
input. The returned list reuses the input nodes, so no output allocation either — the result
occupies memory that was already occupied before the call.

There is no recursion, so no stack cost. (The recursive variant in section 21 gives up exactly
this property.)

---

# 11. Why Is This Optimal?

**Time: yes, with a defensible lower bound.** The output is a list of `n + m` nodes, so any
correct algorithm must at minimum write `n + m` links — that alone is `Ω(n + m)`. Separately,
an algorithm that never read `nums`-style value `v` at some node could not know where that node
belongs: an adversary could change that value and move the node to a different position in the
correct output without the algorithm noticing. So every value must be read, giving `Ω(n + m)`
reads. We achieve `O(n + m)`. Optimal up to constants.

**Comparisons: yes.** The merge uses at most `n + m - 1` comparisons, and it is a standard
result that merging two sorted runs of lengths `n` and `m` requires `n + m - 1` comparisons in
the worst case in the comparison model (an adversary can force every comparison to be between
the two current heads with the outcome alternating). So the constant is right too, not just the
exponent.

**Space: yes.** `O(1)` auxiliary is the floor for any algorithm, and we hit it. The only way to
use less would be to not allocate the dummy, which is possible but makes the code worse.

The one honest caveat: this destroys the input lists. An algorithm required to preserve them
must allocate `n + m` nodes and therefore cannot be `O(1)` space. Within the problem as stated,
this is the optimum.

---

# 12. Correctness Reasoning

**The output is sorted.** By induction on the number of splices, using invariant 3 of section 7.
Base case: before the first splice, `tail is dummy` and the consumed chain is empty, so the
claim is vacuous. Inductive step: suppose every unconsumed value is `>= tail.val`. The node we
splice is `min(list1.val, list2.val)`, which by sortedness of each suffix is the minimum over
all unconsumed nodes; it is therefore `>= tail.val`, so appending it keeps the chain
non-decreasing. After advancing, the new `tail.val` is that minimum, and everything still
unconsumed is `>=` it. The invariant is restored.

**No node is lost.** Invariant 4: every node lives in exactly one of the consumed chain, the
`list1` suffix, or the `list2` suffix. A splice moves exactly one node from a suffix to the
chain. The final `tail.next = list1 if list1 is not None else list2` moves an entire remaining
suffix into the chain in one step (the other suffix is empty, since the loop only exits when a
cursor is `None`). So at return, all `n + m` nodes are in the chain.

**No node is duplicated and no cycle is created.** A node is appended only when its own cursor
is standing on it, and the cursor then advances past it and never returns. So each node is
written into `tail.next` at most once, and the chain's links strictly follow the order in which
nodes were consumed. Since consumption order is a strict sequence over distinct nodes, the
chain is acyclic.

**Empty inputs are handled without a special case.** If `list1 is None`, the loop condition is
false immediately, `tail is dummy`, and step 4 sets `dummy.next = list2`; we return `list2`'s
own head. If both are `None`, step 4 writes `None` and we return `None`. Nothing ever
dereferences a `None`, because both `.val` accesses sit inside a loop guarded by
`list1 is not None and list2 is not None`.

**It terminates.** Every iteration advances one cursor by one node along a finite acyclic list,
so after at most `n + m` iterations one of them is `None` and the loop exits.

**Stability.** Because the comparison is `list1.val <= list2.val`, a tie sends `list1`'s node
first. The verify script asserts this explicitly by tagging nodes with their source list. It
does not affect correctness here — both orders produce a sorted list — but it is what makes
this merge usable as the combine step of a stable merge sort.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Both lists empty | `[] , []` | Returning `dummy` (a node with value 0) instead of `dummy.next` | Loop never runs; step 4 writes `None`; `dummy.next` is `None` |
| One list empty | `[] , [0]` | `AttributeError` from reading `list1.val` before a `None` check | The `.val` reads are inside a loop guarded on both cursors; the non-empty head is returned by the remainder attach |
| Ties across the two lists | `[5] , [5]` | Emitting only one of the two equal nodes, or an unstable order | `<=` splices `list1`'s node first, then the loop exits and the remainder attach picks up `list2`'s |
| One list entirely before the other | `[1,2,3] , [7,8,9]` | Dropping the whole second list — the classic "forgot the remainder attach" bug, which silently returns `[1,2,3]` | `tail.next = list1 if list1 is not None else list2` links the surviving suffix in one write |
| All values equal | `[2,2,2] , [2,2]` | A `<` comparison combined with a "skip duplicates" reflex loses nodes | Every node is spliced unconditionally; duplicates need no special handling |
| Negative values at the constraint bound | `[-100,-50,0] , [-100,100]` | A `0` or `-1` sentinel used as a "smallest possible" floor | No sentinel is used; only real values are compared |
| Very lopsided lengths | `[0..19] , [100]` | An off-by-one that drops the last node of the longer list | The loop exits as soon as the short list ends and the long remainder attaches whole |
| Maximum size | 50 nodes + 50 nodes | Recursion-depth worries (relevant only for the section-21 variant) | The iterative version uses no stack at all |

---

# 14. Dry Run the Optimal Solution

`list1 = 1a -> 2 -> 4a`, `list2 = 1b -> 3 -> 4b`
(the `a`/`b` suffixes label which list each node came from — they are not values)

| Step | `list1` head | `list2` head | Comparison | Node spliced | `tail` after | Merged chain so far |
| ---- | ------------ | ------------ | ---------- | ------------ | ------------ | ------------------- |
| init | `1a` | `1b` | — | — | `dummy` | *(empty)* |
| 1 | `1a` | `1b` | `1 <= 1` → true | `1a` (from list1) | `1a` | `1a` |
| 2 | `2` | `1b` | `2 <= 1` → false | `1b` (from list2) | `1b` | `1a, 1b` |
| 3 | `2` | `3` | `2 <= 3` → true | `2` | `2` | `1a, 1b, 2` |
| 4 | `4a` | `3` | `4 <= 3` → false | `3` | `3` | `1a, 1b, 2, 3` |
| 5 | `4a` | `4b` | `4 <= 4` → true | `4a` (from list1) | `4a` | `1a, 1b, 2, 3, 4a` |
| — | `None` | `4b` | loop exits (`list1` is `None`) | — | `4a` | — |
| 6 | — | — | remainder attach | `tail.next = list2` → `4b` | `4a` | `1a, 1b, 2, 3, 4a, 4b` |

Return `dummy.next` = node `1a`. Values: `[1, 1, 2, 3, 4, 4]`. Six output nodes, six input
nodes, zero allocations beyond the dummy.

Notice step 6: at loop exit `tail.next` was `None` (node `4a` was the last node of `list1`).
Without step 6 the function would return `[1, 1, 2, 3, 4]` — sorted, plausible-looking, and
missing a node. That is why this bug survives casual testing.

---

# 15. How I Would Explain This While Coding

> "Both inputs are already sorted, so the smallest value I haven't used yet is always one of
> the two current heads — I never have to search. That gives me a two-pointer merge. I'll start
> with a dummy node so I don't need an 'is this the first node' branch, and a `tail` pointer
> that always sits on the last node I've attached.
>
> The loop runs while *both* cursors are alive. I compare the two head values, hang the smaller
> node off `tail`, advance that list's cursor past it, then move `tail` onto the node I just
> attached. I'm using `<=` rather than `<` so that ties take from `list1` first — that keeps the
> merge stable, which matters if I ever reuse this inside a merge sort.
>
> When the loop ends, one list is empty and the other still has nodes. Those nodes are already
> sorted and they're all at least as large as the last thing I attached, so I can link the
> whole tail on with one assignment instead of looping. That line also handles the both-empty
> case, because it just writes `None`.
>
> Then I return `dummy.next`, not `dummy`. Nothing here is copied — every node in the answer is
> one of the original nodes with a rewritten `next` pointer, so it's O(1) extra space and
> O(n + m) time."

---

# 16. How I Should Code It in an Interview

1. Write `dummy = ListNode()` and `tail = dummy` first, before anything else, and say what
   `tail` means: *the last node of the output built so far*. Naming the meaning out loud is
   what stops you from mis-advancing it later.
2. Write the loop condition as `while list1 is not None and list2 is not None:` — **and** not
   **or**. With `or`, the body will dereference a `None` cursor the moment one list runs out.
3. In each branch: **splice first, advance the source cursor second.**
   `tail.next = list1` then `list1 = list1.next`. Reversing these two lines skips a node and
   corrupts the list, and it is a genuinely easy mistake because the two statements look
   symmetric.
4. Put `tail = tail.next` **once, after the if/else**, not inside both branches. Duplicating it
   is how you end up with it in one branch only.
5. Write the remainder attach **immediately after the loop**, before you write the return. If
   you leave it for later you will forget it, and the failure is silent — you get a correctly
   sorted but truncated list.
6. Return `dummy.next`.

Order-of-operations traps to state explicitly:

> **Splice before advancing.** `tail.next = list1; list1 = list1.next` attaches the current node
> and then steps past it. `list1 = list1.next; tail.next = list1` steps first and attaches the
> *next* node — silently dropping one node per iteration.

> **Advance `tail` on every iteration.** If you forget it, `tail` stays on `dummy` forever and
> every splice overwrites `dummy.next`, so the returned list is the last node you touched
> followed by whatever its own original successor was. The output looks like a short suffix of
> one input, which is confusing to debug.

> **The loop exit is not the end of the algorithm.** At exit, `tail.next` is `None`, so the
> merged chain currently stops at the shorter list's last contribution. The remainder attach is
> not an optimisation, it is required for correctness.

A note on `if list1 is not None` versus `if list1`: use the explicit `is not None`. A node with
`val = 0` is truthy in Python because `ListNode` defines no `__bool__`, so both work *here* —
but the habit of truthiness-testing objects breaks the moment a class defines `__len__` or
`__bool__`, and interviewers notice the imprecision on pointer code.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
list1 = [1,2,4], list2 = [1,3,4]
Expected: [1,1,2,3,4,4]
The happy path with an interleave and two ties. Catches a reversed comparison
(which would produce a descending-ish list) and catches losing one node of a tied pair.
```

```text
list1 = [], list2 = []
Expected: [] (i.e. None)
Catches returning `dummy` instead of `dummy.next` — that bug returns a one-node list
containing 0, which no other test on this list detects.
```

```text
list1 = [], list2 = [0]
Expected: [0]
Catches dereferencing .val before checking for None, and catches a loop condition
written with `or` instead of `and`. Also confirms a single-sided empty input returns
the other list's own head untouched.
```

```text
list1 = [1,2,3], list2 = [7,8,9]   (and the mirrored [7,8,9] / [1,2,3])
Expected: [1,2,3,7,8,9] for both
Catches a missing remainder attach. Without that line both orderings return [1,2,3] —
sorted and wrong. Running both directions also catches a remainder attach that only
handles one of the two lists.
```

```text
list1 = [-100,-50,0], list2 = [-100,100]
Expected: [-100,-100,-50,0,100]
Negative values at the constraint boundary plus a duplicate that spans both lists.
Catches any sentinel like `min_seen = 0` and catches deduplicating on equal values.
```

Beyond black-box output, the check that actually verifies the *stated* requirement is an
**identity** test: collect `id(node)` for every input node, run the merge, collect `id(node)`
along the result, and assert the two multisets are equal. That is the only test that
distinguishes splicing from rebuilding, and it is what the verify script does on every random
case.

---

# 18. Common Interview Mistakes

- **Copying values into new nodes.** The output passes the judge but ignores "splicing together
  the nodes", turns O(1) space into O(N), and leaves you with nothing to say when the
  interviewer asks for constant space.
- **Forgetting the remainder attach.** The single most damaging bug here, because the result is
  still sorted — it is just missing the tail of the longer list. It passes `[1,2,4]/[1,3,4]`
  in some traces and fails on disjoint ranges.
- **Returning `dummy` instead of `dummy.next`,** which prepends a spurious `0`.
- **`while list1 or list2`** instead of `and`, then reading `.val` off a `None`.
- **Advancing the source cursor before splicing,** dropping one node per iteration.
- **Forgetting `tail = tail.next`,** so every splice overwrites the same pointer.
- **Skipping the dummy and hand-rolling the head.** It is doable — pick the smaller head first,
  then merge the rest — but it needs its own empty-list handling *and* its own first-comparison
  branch, and under time pressure that is two extra places to be wrong. If you do it, say why.
- **Using `<` and then claiming the merge is stable.** With `<`, ties take from `list2` first.
  Still correct here; not stable. Do not claim a property you did not implement.
- **Building the result by repeatedly calling something like `tail.next = ListNode(min_val)`**
  — that is the brute force wearing the merge's clothes: linear time, but still O(N) allocation.
- **Not saying that the inputs are destroyed.** After the call, `list1`'s original head is a
  node inside the merged list. That is expected, but it is a side effect worth naming.

---

# 19. Pattern Recognition

## Main Pattern

**Two-pointer merge of sorted sequences, with a dummy head and in-place splicing.** This is the
combine step of merge sort, and it is the base case that every k-way merge decomposes into.

## What clues should make me think of it?

- **Two or more inputs that are already sorted**, and an output that must be sorted. The moment
  you see "already sorted", any plan that calls `sort()` is leaving a log factor on the table.
- **The output is produced in order, one element at a time**, and each step's choice depends
  only on the current front of each input. That is a merge, not a search.
- **Linked list plus a request for O(1) space.** Lists can be reordered by writing `next`
  pointers, so "constant space" is achievable in a way it is not for arrays that must shift.
- **A prefix of the output may be empty or may come from either input.** That specific
  awkwardness is what the dummy head exists to remove — it shows up again in "remove nodes",
  "partition list", "reverse in k-groups", and "add two numbers".

## When should I NOT use this pattern?

- **When the inputs are not sorted.** Merging unsorted runs gives nonsense; sort first, or use a
  different structure entirely.
- **When there are many lists.** Merging `k` lists by repeatedly two-way merging costs
  `O(N·k)`. Use a min-heap of the `k` current heads (`O(N log k)`) or pairwise divide-and-conquer
  (also `O(N log k)`) — that is LC 23.
- **When you must not modify the inputs.** Splicing destroys them; preserving them forces
  allocation and O(N) space.
- **When the data is in arrays and you need to merge into a fixed buffer.** The pointer-rewrite
  trick does not exist; you copy. If there is spare room at the end of one array, merge
  **backwards** from the largest element so you never overwrite unread data — that is LC 88
  (problem 40 in this list), and it is the array-shaped sibling of this problem.

## Related pattern

**Merge Sorted Array (LC 88)** solves the same logical task on arrays and is worth holding side
by side with this one: same two-pointer merge, but because arrays cannot splice, it walks
*backwards* to reuse the buffer, and the "attach the remainder" line becomes "copy whatever is
left of `nums2`". **Merge k Sorted Lists (LC 23)** is this problem plus a heap. **Sort List
(LC 148)** is this problem used as a subroutine: split with slow/fast pointers, recurse, then
call exactly this merge.

---

# 20. Interview Follow-Ups

**"Now merge `k` sorted lists."**
Push the head of each non-empty list into a min-heap keyed by value, then repeatedly pop the
smallest, splice it, and push its successor. Each of the `N` nodes enters and leaves the heap
once, and the heap holds at most `k` entries, so it is `O(N log k)` time and `O(k)` space.
Alternative with the same bound and no heap: merge lists pairwise in rounds, halving the count
each round — `log k` rounds, `O(N)` work per round. In Python, push `(node.val, tie_breaker, node)`
because `ListNode` is not orderable and the heap will try to compare nodes on a value tie.

**"Do it recursively."**
See section 21. Same time, but `O(n + m)` stack.

**"Do it without modifying the input lists."**
Then splicing is off the table and you must allocate `n + m` new nodes: same loop, but write
`tail.next = ListNode(list1.val)` instead of `tail.next = list1`. Time stays `O(n + m)`; space
becomes `O(n + m)`, and it is output space, not a wasteful temporary.

**"What if the lists are sorted in non-increasing order?"**
Flip the comparison to `>=`. Everything else, including the remainder attach, is unchanged —
the algorithm only cares that "the head of each list is the extreme of that list", not which
extreme.

**"What if they're doubly linked?"**
Same loop, but every splice must also set `spliced.prev = tail`, and after the remainder attach
you must fix the first remaining node's `prev`. Guard that fix for the `None` remainder case.

**"Detect whether the result has a cycle."**
It cannot, by the argument in section 12 — but if you are handed lists of unknown provenance,
Floyd's tortoise-and-hare gives an `O(N)`, `O(1)`-space check.

**"How does this become a full sort?"**
`Sort List`: find the middle with slow/fast pointers, cut the list in two, recursively sort each
half, then call `mergeTwoLists`. `O(N log N)` time; `O(log N)` stack for the recursion. This is
why the stability question from section 3 is not academic.

---

# 21. Alternative Optimal Approach

**Recursion.** The problem has an obvious recursive structure: the merged list is *the smaller
of the two heads*, followed by *the merge of everything else*.

```python
from typing import Optional


class SolutionRecursive:
    def mergeTwoLists(
        self, list1: Optional[ListNode], list2: Optional[ListNode]
    ) -> Optional[ListNode]:
        if list1 is None:
            return list2
        if list2 is None:
            return list1

        if list1.val <= list2.val:
            list1.next = self.mergeTwoLists(list1.next, list2)
            return list1
        else:
            list2.next = self.mergeTwoLists(list1, list2.next)
            return list2
```

- **Time: O(n + m).** Each call consumes exactly one node before recursing, so there are exactly
  `n + m` calls in the worst case, each doing constant work. Identical to the iterative version.
- **Space: O(n + m) stack.** This is the whole difference. Every pending call holds a frame.
- It still splices — the returned node is an input node, and `next` is rewritten on the way back
  up the call stack.

**When to prefer it:** it is shorter, it reads almost exactly like the specification, and the
base cases *are* the empty-list handling, so there is no separate remainder attach to forget.
With `n + m <= 100` here, the stack depth is trivially safe.

**Why the iterative version is still the better default answer:** the `O(1)` space guarantee is
the point of the problem, and giving it up for terseness is a bad trade when an interviewer is
specifically watching your space claim. It also does not scale — Python's default recursion
limit is 1000, so this version raises `RecursionError` on lists of a few thousand nodes, which
is exactly the regime you land in when you reuse it inside `Sort List`. Know both; lead with the
iterative one; mention the recursive one as the elegant alternative and name its stack cost
before the interviewer does.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Two-pointer merge, dummy head, splice `next` pointers instead of copying values
**Brute Force:** Harvest all values into an array, `sort()`, rebuild a new linked list
**Brute Time:** O(N log N), plus N new node allocations
**Bottleneck:** The sort re-derives intra-list order that the input already guaranteed; only
cross-list comparisons carry information
**Key Insight:** A sorted list's head is its minimum, so the global minimum of everything
unconsumed is `min(list1.val, list2.val)` — one comparison, no search
**Optimal Algorithm:** Dummy + `tail`; while both cursors alive, splice the smaller head and
advance that cursor; then attach the surviving remainder in one write; return `dummy.next`
**Optimal Time:** O(n + m), at most n + m − 1 comparisons
**Optimal Space:** O(1) auxiliary — one dummy node, zero copies
**Invariant:** `dummy.next … tail` is sorted, both cursors sit on their first unconsumed node,
and every unconsumed value is `>= tail.val`
**Main Edge Case:** Disjoint ranges like `[1,2,3]` + `[7,8,9]` — proves the remainder attach
exists; and `[] , []` must return `None`, not the dummy
**Main Coding Trap:** Splice **before** advancing the source cursor, advance `tail` every
iteration, and never skip `tail.next = list1 if list1 is not None else list2`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no Python,
Java or C++ files, no notebooks. Searching by problem title, by the LeetCode slug
(`merge-two-sorted-lists`), and by normalised filename and folder name returned nothing.

If an implementation appears here later, the four things to check it against are: (a) does it
**splice input nodes** rather than allocating new ones — verify by comparing node identities
before and after, not just the printed values; (b) does it have the post-loop
`tail.next = list1 if list1 is not None else list2` line, whose absence silently truncates the
result; (c) does it return `dummy.next` rather than `dummy`; and (d) does it use `<=` rather
than `<`, if the same helper is reused as the combine step of a merge sort that is supposed to
be stable.
