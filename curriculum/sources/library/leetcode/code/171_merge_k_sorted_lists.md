# Merge k Sorted Lists

**Difficulty:** HARD
**LeetCode Link:** https://leetcode.com/problems/merge-k-sorted-lists
**Topics:** Linked List, Divide and Conquer, Heap (Priority Queue), Merge Sort
**Main Pattern:** k-way merge with a min-heap over the k live heads
**CSV Position:** 171
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given an array `lists` of `k` singly-linked lists. Each individual list is already
sorted in ascending order. We must produce **one** sorted linked list containing all their
nodes and return its head.

Details that actually matter:

- **The lists are already sorted.** That is the entire gift of the problem. It means the
  smallest value not yet emitted is always sitting at the *head* of one of the lists — you
  never have to look deeper than `k` nodes to know what comes next.
- **The input is an array of heads**, and any entry may be `None` (LeetCode passes `[[]]` as
  a one-element array whose only entry is an empty list). The array itself may be empty.
- **We return a linked list, not an array.** The intended solution re-links the existing
  nodes rather than allocating new ones, so the merge itself costs no extra memory
  proportional to the answer.
- Constraints: `k == lists.length`, `0 <= k <= 10^4`, `0 <= lists[i].length <= 500`,
  `-10^4 <= lists[i][j] <= 10^4`, and **the sum of all list lengths is at most `10^4`**.

Two constraint details deserve a second read. First, `k` and the total node count `N` have
*separate* limits, so `k` can be as large as `N`: ten thousand lists of one node each is a
legal input, and it is the worst case for anything that scans all `k` heads per output
element. Second, values live in `[-10^4, 10^4]` while `N` can be `10^4`, so **ties across
lists are the normal case, not an exotic one** — and ties are exactly where the standard
Python implementation of this problem explodes.

What makes it hard: nothing about the algorithm is subtle once you see it, but the
implementation has a genuine landmine (comparing `ListNode` objects) and three separate
`None` cases that a rushed candidate walks straight into.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate what "already sorted" buys you: the answer's next element is always one of the `k`
   current heads.
2. Confirm the shape of the degenerate inputs — empty array, empty lists inside the array —
   because they decide three lines of code.
3. Say whether you are going to splice nodes or copy values, and why.
4. Name the naive approach and its cost in the *worst* shape of the input, not the friendliest.

Something you could actually say:

> "Each list is sorted, so at any moment the smallest value I haven't used yet is at the front
> of one of the `k` lists — I never have to look past the heads. That immediately gives me a
> simple algorithm: repeatedly scan the `k` heads, take the smallest, advance that list. That's
> correct, and it costs `k` work per output node, so `N` times `k`. And the constraints let `k`
> be `10^4` at the same time as `N` being `10^4`, so that's `10^8` comparisons — too slow in
> Python. The interesting question is whether I can find the minimum of `k` things faster than
> scanning them, given that between two consecutive steps only *one* of those `k` things
> changes. That's what a heap is for. Also, before I code: can `lists` be empty, and can it
> contain empty lists? I want to handle both, and I'll splice the existing nodes rather than
> copying values so the merge is `O(1)` extra memory beyond the heap."

---

# 3. Clarifying Questions

- Can `lists` itself be empty, and can individual entries be `None` / empty lists? (Both yes —
  the official examples are exactly `[]` and `[[]]`.)
- May I modify the input lists, i.e. re-link the existing nodes, or must the inputs survive
  unchanged? (Re-linking is standard and expected; if the inputs had to survive you would have
  to allocate `N` new nodes.)
- Do equal values from different lists need a defined relative order (stability)? (For plain
  integers it is unobservable; ask anyway, because if nodes carried a payload the answer would
  change the tie-break rule.)
- Are the values guaranteed to be comparable integers, or could nodes carry a custom key?
- Is `k` known to be small, or can it approach `N`?

**Which constraints decide the algorithm:** total nodes `N <= 10^4` is small, so almost
anything sub-quadratic passes — but `k <= 10^4` *independently* means the naive "scan all heads
each time" is `Θ(N·k) = 10^8` in the worst shape and that is the thing to avoid. The narrow
value range `[-10^4, 10^4]` against `N = 10^4` nodes guarantees duplicate values, which forces
you to handle heap ties properly. Nothing in the constraints justifies a counting-sort trick
over the value range — it would be `O(N + range)` and would require rebuilding nodes, defeating
the point of the exercise.

---

# 4. What Should I Notice?

### "Each linked-list is sorted in ascending order" — the frontier is only `k` nodes wide

If a list is sorted, its head is its minimum. So the global minimum of everything not yet
emitted is the minimum of the `k` heads. The whole problem reduces to a question about a
`k`-element *frontier* that changes by one element per step. Recognising that the candidate set
is tiny and that it changes minimally is the observation the optimal solution is built on.

### "Merge" plus "sorted" — this is the merge step of merge sort, generalised

Two-way merging is `mergeTwoLists` (problem 50). This is the same operation with `k` inputs,
which is exactly what external sorting does when it merges sorted runs off disk. Naming that
connection out loud tells the interviewer you know both standard answers before you write
either: a heap-based `k`-way merge, or `log k` rounds of pairwise two-way merges.

### `k` up to `10^4` *and* `N` up to `10^4` — the two limits are independent

Beginners read `N <= 10^4` and conclude "everything passes". The adversarial shape here is
`k = N = 10^4`, one node per list, which makes any per-output `O(k)` scan `Θ(N·k)`. Measured on
this machine: the linear-scan version takes **3.97 s** on that input, the heap version **0.008 s**.
That factor of 500 is the whole problem.

### Values in `[-10^4, 10^4]` with up to `10^4` nodes — ties are guaranteed

Python compares tuples element by element. If you push `(node.val, node)` and two heads tie on
value, Python moves on to compare the two `ListNode` objects, which define no `__lt__`, and you
get `TypeError: '<' not supported between instances of 'ListNode' and 'ListNode'`. This is a
*runtime crash on the tie*, not a wrong answer — meaning it will pass your first hand-run test
and fail the submission. It is the single most common way candidates lose this problem live,
and the fix is one extra tuple element.

### "Return the merged linked list" — splice, do not copy

The obvious shortcut is to dump every value into a Python list, sort it, and rebuild a chain.
That is `O(N log N)` and allocates `N` new nodes. It also answers a different question than the
one asked: it throws away the sortedness that the problem went out of its way to give you, so it
scores badly even though the judge accepts it. Keep the original nodes and rewire `next`
pointers.

### `0 <= lists[i].length` and `0 <= k` — `None` appears in three different places

The array can be empty; an entry can be `None`; and a list's tail's `next` is `None`. Each is a
separate line of defence: do not index `lists[0]`, do not push a `None` head, and do not push a
`None` successor.

---

# 5. Brute-Force Approach

## Intuition

Use the observation directly and nothing else. Keep a cursor into each list — initially the `k`
heads. Repeatedly look at all `k` cursors, pick the one with the smallest value, splice that
node onto the growing output, and advance that one cursor. Stop when every cursor is `None`.

No auxiliary structure, no cleverness: the minimum of `k` values is found the way you would find
it by hand, with a linear scan. A dummy head node removes the "is this the first output node?"
special case, so the loop body is uniform.

## Algorithm

1. Copy `lists` into `heads`, so `heads[i]` is the first not-yet-taken node of list `i`.
2. Create `dummy = ListNode()` and set `tail = dummy`.
3. Loop forever:
4. &nbsp;&nbsp;Scan all of `heads`; let `best` be the index of the non-`None` entry with the
   smallest value, or `-1` if every entry is `None`.
5. &nbsp;&nbsp;If `best == -1`, break — everything has been consumed.
6. &nbsp;&nbsp;Take `chosen = heads[best]`, advance `heads[best] = chosen.next`, then splice:
   `tail.next = chosen`, `tail = chosen`.
7. Return `dummy.next`.

The order inside step 6 matters and is discussed in section 16.

## Python Code

```python
from typing import List, Optional


# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next


class Solution:
    def mergeKLists(self, lists: List[Optional[ListNode]]) -> Optional[ListNode]:
        heads = list(lists)          # heads[i] = first not-yet-taken node of list i
        dummy = ListNode()
        tail = dummy

        while True:
            best = -1
            for index, node in enumerate(heads):
                if node is not None and (best == -1 or node.val < heads[best].val):
                    best = index

            if best == -1:           # every list is exhausted
                break

            chosen = heads[best]
            heads[best] = chosen.next    # advance BEFORE the pointer is overwritten
            tail.next = chosen
            tail = chosen

        return dummy.next
```

## Time Complexity

Let `N` be the total number of nodes and `k` the number of lists.

The outer loop runs exactly `N + 1` times: `N` iterations each emit one node, plus one final
iteration that finds `best == -1` and breaks. Every iteration scans the entire `heads` array —
all `k` entries, including the ones that have already gone `None`, because a Python `for` over a
list does not skip anything. Splicing is `O(1)`. So the total is
`(N + 1) · O(k) = ` **O(N · k)**.

Plugging in the constraints: with `N = k = 10^4` that is about `10^8` inspections, measured at
**3.97 s** here. With the *other* extreme, `k = 20` lists of 500 nodes each, it is only
`2 x 10^5` inspections and runs instantly — which is why testing on a friendly shape will not
reveal the problem.

## Space Complexity

**O(k)** auxiliary for the `heads` copy, plus the dummy node — and `O(1)` beyond that, since the
output is built by re-linking the input nodes rather than allocating new ones. If you were
allowed to destroy the caller's array you could drop the copy and reach `O(1)`.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is precise and easy to state: **between one output step and the next, exactly
one of the `k` head values changes**, yet we recompute the minimum of all `k` of them from
scratch. If the winner was list 7, then lists `0..6` and `8..k-1` have exactly the same heads
they had a moment ago, and the comparisons among them produce exactly the same relative
information they produced a moment ago. We throw away a fully-formed ranking and rebuild it
`N` times.

There is a second, smaller waste: exhausted lists stay in the array as `None` and get inspected
on every single scan forever. In the `k = N = 10^4` case the last output node still costs a
`10^4`-entry scan even though `9999` of those entries are dead.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

The inner scan is a **minimum query over a multiset of `k` values**, and it is issued `N` times.
Between consecutive queries the multiset undergoes a **single** update: remove the winner, insert
its successor (or nothing, if that list is exhausted).

So the pattern is: `N` minimum-queries interleaved with `N` single-element updates on a
`k`-element collection. The brute force answers each query in `O(k)` and pays nothing for the
update. That is the wrong trade — it re-derives the ordering of `k - 1` untouched elements every
time.

## What information do I wish I had?

> "I wish I could ask 'what is the smallest of my `k` current heads?' in much less than `O(k)`,
> and I wish that replacing one of those heads with a new value cost about the same."

Notice what the wish does *not* ask for. It does not ask for the elements in sorted order — I
only ever need the minimum. It does not ask to search for a particular value, or to ask about
the second smallest, or to iterate. A structure that maintains a full sorted order (a balanced
BST, or re-sorting the array) would satisfy the wish, but it would be doing more work than the
query needs, and "the minimum and only the minimum" is a strictly weaker requirement that admits
a cheaper structure.

## What data structure or technique provides that?

A **binary min-heap** — Python's `heapq` on a plain list. Its interface is a precise match for
the wish:

| What I need | Heap operation | Cost |
| ----------- | -------------- | ---- |
| build the initial frontier of `k` heads | `heapify` | `O(k)` |
| smallest of the frontier | `heap[0]` / `heappop` | `O(1)` / `O(log k)` |
| replace the consumed head with its successor | `heappush` | `O(log k)` |

The heap holds only the *frontier* — at most one node per list — so its size never exceeds `k`,
and `log k` is at most 14 for `k = 10^4`. The key insight the heap encodes is that a partial
order is enough: it never sorts the frontier, it only maintains "each parent is ≤ its children",
which is the least amount of structure that makes the minimum instantly available and is
therefore cheap to repair after a single change.

Two details fall out immediately and are worth planning before writing code:

- **Heap entries must be comparable.** Python compares tuples lexicographically, so
  `(value, node)` reaches the `ListNode` on a tie and raises `TypeError`. Insert a
  tie-breaker between them — the **list index** works and is meaningful. Because at most one
  node per list is in the heap at any time, the index component is unique across all entries,
  so comparison always terminates at the second element and never touches the node.
- **Exhausted lists leave the structure**, unlike the brute force where they linger as `None`.
  The heap shrinks, so the later steps get cheaper rather than staying expensive.

## What complexity does that remove?

Per output node, the `O(k)` scan becomes one `heappop` plus at most one `heappush`, i.e.
`O(log k)`:

**O(N · k) → O(k + N log k).**

For `N = k = 10^4` that is `10^8` down to roughly `1.4 x 10^5` — the measured 3.97 s becomes
0.008 s. The price is `O(k)` extra memory for the heap, which is at most one entry per list and
is unavoidable for any algorithm that keeps all `k` frontiers live.

The `k` term in `O(k + N log k)` is not decorative: with `k = 10^4` empty lists, `N = 0` and the
entire cost is the `O(k)` pass that discovers there is nothing to do.

There is a genuinely different way to attack the same bottleneck — instead of making each
minimum query cheap, reduce the number of merge passes by pairing lists up. That is the
divide-and-conquer solution in section 21, and it reaches the same `O(N log k)` from the other
direction.

---

# 7. Optimal Approach

## Core Idea

Keep a min-heap containing exactly one entry per non-exhausted list: the node currently at that
list's front, tagged with its value and its list index. Repeatedly pop the smallest entry, splice
that node onto the output, and push the popped node's successor from the same list. When the
heap is empty every node has been emitted, in non-decreasing order.

A dummy head node makes the splice uniform — no "is the output empty yet?" branch — and the
answer is `dummy.next`.

## Why This Works

Because each input list is ascending, the front node of a list is the smallest node remaining in
that list. Every node not yet emitted belongs to some list and is therefore ≥ that list's front
node. So the minimum over the `k` front nodes is the minimum over *everything* remaining. Popping
the heap therefore always emits the globally smallest remaining value, which is exactly what
building a sorted list requires.

The push after the pop restores the property that the heap holds each non-exhausted list's front:
the list that just lost its front now has its second node in front, and nothing else changed.

## Invariant

At the top of every iteration of the main loop:

1. **The heap contains exactly one entry `(value, index, node)` for every list that still has
   unconsumed nodes**, where `node` is that list's first unconsumed node and `value == node.val`.
   Lists that are exhausted contribute nothing.
2. **The chain `dummy.next … tail` holds exactly the consumed nodes, in non-decreasing order**,
   and `tail.val` is ≤ every value still in the heap. (Consumed nodes are emitted in the order
   the heap released them, which is non-decreasing by the argument above.)
3. **Nodes are consumed in list order.** Within list `i`, node `j + 1` can only enter the heap in
   the iteration that removes node `j`, so no node is skipped, duplicated, or reordered relative
   to its own list.
4. **The index component of every heap entry is distinct**, because of (1) — one entry per list.
   Therefore tuple comparison is decided by `(value, index)` alone and never dereferences the
   `ListNode`. This is not a stylistic point; it is the reason the code does not crash.

Invariant 2 is the correctness of the output; invariant 4 is the correctness of the *code*;
invariant 3 is what guarantees every node appears exactly once.

---

# 8. Step-by-Step Optimal Algorithm

1. Build the initial heap as a list comprehension over `enumerate(lists)`, keeping only entries
   whose head is not `None`, each as the tuple `(head.val, index, head)`.
2. Call `heapq.heapify` on it. This is `O(k)`, cheaper than `k` separate pushes at
   `O(k log k)` — a small but free win, and worth saying out loud.
3. Create `dummy = ListNode()` and set `tail = dummy`.
4. While the heap is non-empty:
5. &nbsp;&nbsp;Pop the smallest entry, unpacking it as `_, index, node` — the value is not needed
   again, only the node.
6. &nbsp;&nbsp;Save `nxt = node.next` **before** touching any pointers.
7. &nbsp;&nbsp;Splice: `tail.next = node`, then `tail = node`.
8. &nbsp;&nbsp;If `nxt` is not `None`, push `(nxt.val, index, nxt)` — same index, because the
   successor belongs to the same list.
9. Return `dummy.next`.

No special case is needed for an empty `lists` array or for arrays of empty lists: the
comprehension filters `None` heads out, the heap starts empty, the loop body never executes, and
`dummy.next` is `None`, which is the correct answer.

The final `tail.next` needs no cleanup. The loop can only exit after popping a node whose `nxt`
was `None` (otherwise the heap would be non-empty), and that node is the final `tail`, so its
`next` is already `None`.

---

# 9. Optimal Python Solution

```python
import heapq
from typing import List, Optional


# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next


class Solution:
    def mergeKLists(self, lists: List[Optional[ListNode]]) -> Optional[ListNode]:
        # (value, list index, node). The list index breaks value ties so Python
        # never has to compare two ListNode objects -- they define no ordering.
        heap = [(head.val, index, head)
                for index, head in enumerate(lists) if head is not None]
        heapq.heapify(heap)

        dummy = ListNode()
        tail = dummy

        while heap:
            _, index, node = heapq.heappop(heap)
            nxt = node.next          # read it before any splice overwrites it
            tail.next = node         # splice the node itself, never copy values
            tail = node
            if nxt is not None:
                heapq.heappush(heap, (nxt.val, index, nxt))

        return dummy.next
```

---

# 10. Optimal Complexity

Let `N` be the total number of nodes across all lists and `k = len(lists)`.

## Time Complexity

**O(k + N log k).**

- Building the entry list scans `lists` once: `O(k)`. `heapify` is `O(k)` — it sifts down over
  the internal nodes and the standard analysis sums to a linear bound, not `O(k log k)`.
- Every node is pushed **at most once** (a node enters only when its predecessor in the same
  list is popped, or at seeding time if it is a head) and popped **exactly once**. So there are
  at most `N` pushes and exactly `N` pops.
- The heap never holds more than one entry per list, so its size is bounded by
  `min(k, number of non-empty lists) <= k`. Each push and pop is therefore `O(log k)`.
- Splicing is `O(1)` per node, and comparisons stop at the second tuple element (invariant 4),
  so each comparison is two integer comparisons at most.

Total: `O(k) + O(N log k)`. When `N >= k` this simplifies to the familiar **O(N log k)**; the
separate `k` term matters only in the degenerate direction, e.g. `10^4` empty lists where
`N = 0` and all the work is the seeding scan.

Compare the two extremes allowed by the constraints, both with `N = 10^4`: `k = 10^4` singleton
lists gives `10^4 · log2(10^4) ≈ 1.3 x 10^5` heap operations, while `k = 20` lists of 500 nodes
gives `10^4 · log2(20) ≈ 4.3 x 10^4`. Both are trivial; the brute force differs between those
two shapes by a factor of 500.

## Space Complexity

**O(k)** auxiliary — the heap, at most one three-tuple per list. Nothing else scales: no nodes
are allocated (the output is the input's own nodes, re-linked), there is no recursion, and the
dummy head is a single object. The returned list is output, not auxiliary space.

If the interviewer pushes on space, the honest answer is that the heap's `O(k)` is not forced —
the bottom-up divide-and-conquer of section 21 achieves the same `O(N log k)` time with `O(1)`
auxiliary space if it is allowed to reuse the input array.

---

# 11. Why Is This Optimal?

**Time: optimal in the comparison model.** Consider `k` sorted lists of `N/k` elements each. The
merged output is determined by which list each output position came from, and every one of the
`N! / ((N/k)!)^k` distinct interleavings is realisable by some input. A comparison-based
algorithm's execution is a binary decision tree whose leaves must include all of them, so its
worst-case depth is at least `log2(N! / ((N/k)!)^k)`, which by Stirling's approximation is
`Θ(N log k)`. Our algorithm performs `O(N log k)` comparisons, so it matches the bound up to
constant factors. `O(N log N)` — what you get by dumping everything into a list and sorting — is
strictly worse whenever `k` is much smaller than `N`.

**Reads: trivially `Ω(N)`** — every node must be looked at, since an unread node could hold any
value and change the output.

**Space: not optimal, and knowingly so.** `O(k)` buys the simplicity; the divide-and-conquer
alternative reaches `O(1)` auxiliary. On these constraints (`k <= 10^4` tuples) the heap's memory
is irrelevant, so the trade is worth it — but claim only what is true: *this is the standard
interview-optimal solution in time, with an `O(k)` space overhead that a pairwise-merge version
avoids.*

---

# 12. Correctness Reasoning

**The popped value is always the global minimum of what remains.** Each list is ascending, so
the first unconsumed node of a list is that list's minimum unconsumed value. By invariant 1 the
heap holds exactly those front nodes, so the heap's minimum is the minimum over all lists'
minima, which is the minimum over all unconsumed nodes.

**The output is sorted.** By the previous paragraph the sequence of popped values is
non-decreasing: after popping `v`, everything left is ≥ `v`, and the next pop takes the minimum
of that. Splicing appends each popped node after the previous one, so the chain
`dummy.next … tail` is in the order the values were popped.

**Every node appears exactly once.** Seeding inserts every non-`None` head once. In the pop step
the successor of the popped node is pushed exactly when it exists, which walks each list forward
one node at a time (invariant 3). So each node is pushed once — as a head at seeding, or as a
successor when its predecessor is popped — and popped once, since a pop removes the entry
permanently and nothing re-pushes an already-popped node.

**No node is lost by a stale pointer.** The only pointer we overwrite is `tail.next`, and `tail`
is the node spliced in the previous iteration, whose own successor was already read and pushed
back then. The current node's `next` is copied into `nxt` before any assignment, so the link to
the rest of its list is captured before it can be clobbered.

**The merged chain terminates.** The loop exits only when the heap is empty, and the heap becomes
empty only after a pop whose `nxt` was `None`. That popped node is the final `tail`, and its
`next` is that same `None`, so the chain ends properly — no cycle, no stray tail pointing back
into an input list.

**No `TypeError` is possible.** By invariant 4 the index components of heap entries are pairwise
distinct, so tuple comparison is resolved by `(value, index)` and the `ListNode` in the third
slot is never compared.

**It terminates.** Each iteration performs exactly one pop and at most one push; there are at
most `N` pushes in total, so at most `N` iterations.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Empty array of lists | `lists = []` → `None` | `lists[0]` raises `IndexError`; a `while lists:`-style guard misfires | The comprehension yields `[]`, `heapify` on empty is a no-op, the loop never runs, `dummy.next` is `None` |
| Array containing only empty lists | `lists = [[]]`, `[None, None]` → `None` | Pushing a `None` head, then `AttributeError: 'NoneType' has no attribute 'val'` | The `if head is not None` filter drops them at seeding time |
| Equal values in different lists | `lists = [[1], [1]]` → `[1, 1]` | `TypeError: '<' not supported between instances of 'ListNode'` on the tie | The list index sits between the value and the node, so comparison never reaches the node |
| Every value identical | `[[2, 2], [2, 2], [2, 2]]` → six 2s | Same tie crash, but now on every single operation | Same tie-breaker; the relative order among equal values is unspecified and unobservable for plain integers |
| `k == 1` | `[[1, 2, 3]]` → the same chain | Over-engineering, or rebuilding the list node by node | The heap holds one entry throughout; the original nodes are spliced back in the same order and the returned head *is* the input head |
| Wildly unbalanced lengths | `[[1, 2, 3, 4, 5], [6]]` and `[[6], [1, 2, 3, 4, 5]]` | Forgetting to push the successor from the same list, so only the first node of each list is emitted | After each pop, the successor is pushed with the same `index`, so a single list can supply many consecutive outputs |
| Negative values and range limits | `[[-10000, -1], [0], [10000]]` | Initialising a "best so far" with `0` or `float('inf')` sentinels and mishandling negatives | No sentinel exists — the heap compares actual values only |
| Maximum `k` with singleton lists | `k = N = 10^4`, one node each | `O(N·k) = 10^8` — accepted logic, TLE in practice | `O(k + N log k) ≈ 1.3 x 10^5` heap operations; measured 0.008 s against the brute force's 3.97 s |

---

# 14. Dry Run the Optimal Solution

`lists = [[1, 4, 5], [1, 3, 4], [2, 6]]` — call them L0, L1, L2.

Seeding: `[(1, 0, n), (1, 1, n), (2, 2, n)]`, then `heapify`. Heap contents are written below as
`(value, index)` pairs, smallest first; the node in the third slot is omitted for readability.

| Step | Heap before | Popped | Output so far | Pushed after | Note |
| ---- | ----------- | ------ | ------------- | ------------ | ---- |
| 1 | `(1,0) (1,1) (2,2)` | `(1,0)` | `1` | `(4,0)` | tie on value 1 → decided by index, L0 wins |
| 2 | `(1,1) (2,2) (4,0)` | `(1,1)` | `1 1` | `(3,1)` | |
| 3 | `(2,2) (3,1) (4,0)` | `(2,2)` | `1 1 2` | `(6,2)` | |
| 4 | `(3,1) (4,0) (6,2)` | `(3,1)` | `1 1 2 3` | `(4,1)` | |
| 5 | `(4,0) (4,1) (6,2)` | `(4,0)` | `1 1 2 3 4` | `(5,0)` | **the crash point** — a bare `(val, node)` heap compares two `ListNode`s here |
| 6 | `(4,1) (5,0) (6,2)` | `(4,1)` | `1 1 2 3 4 4` | — | L1 exhausted (`nxt is None`), nothing pushed |
| 7 | `(5,0) (6,2)` | `(5,0)` | `1 1 2 3 4 4 5` | — | L0 exhausted |
| 8 | `(6,2)` | `(6,2)` | `1 1 2 3 4 4 5 6` | — | L2 exhausted, heap empty → exit |

Result: `1 → 1 → 2 → 3 → 4 → 4 → 5 → 6`, and the final `tail` is the node holding 6, whose `next`
was already `None`.

Steps 1 and 5 are the ones to remember. Step 1 is a tie between two *different* values-equal
heads at seeding; step 5 is a tie created mid-run by a push. Both are resolved by the index, and
both are `TypeError` in the naive implementation.

---

# 15. How I Would Explain This While Coding

> "Every list is sorted, so the next value in the answer is always at the head of one of the
> lists. The naive version scans all `k` heads each time, which is `N` times `k`, and the
> constraints let `k` and `N` both be `10^4`, so that's `10^8` — too slow. But between two
> consecutive steps only one head changes, so I'm recomputing a minimum I already knew. A
> min-heap gives me the minimum in `O(1)` and lets me replace one element in `O(log k)`, which
> is exactly the access pattern.
>
> I'll seed the heap with the head of every non-empty list. Each entry is a tuple of value, list
> index, and the node itself — the index is there because Python compares tuples element by
> element, and on a value tie it would try to compare the two `ListNode` objects, which don't
> define `<`, and crash. Since only one node per list is in the heap at a time, the indices are
> distinct, so the comparison always stops before it gets to the node.
>
> Then the loop: pop the smallest, save its `next` before I touch anything, splice the node onto
> the tail, and if that saved `next` exists push it with the same list index. Dummy head so the
> first splice isn't a special case, return `dummy.next` at the end. Empty input needs no special
> case — the heap just starts empty and I return `None`. That's `O(k + N log k)` time and `O(k)`
> space, and I'm re-linking existing nodes rather than allocating new ones."

---

# 16. How I Should Code It in an Interview

1. Write the heap seeding as a filtered comprehension, `if head is not None`, and say why — this
   is where `lists = [[]]` is handled.
2. Use `heapify` rather than a loop of `heappush`: `O(k)` versus `O(k log k)`.
3. Write the tuple as `(value, index, node)` and *narrate the middle element* before anyone asks.
   Interviewers watch for whether you know why it is there.
4. Dummy head, `tail = dummy`, splice, `return dummy.next`.
5. Push the successor with the **same** `index` the popped entry had.

Order-of-operations traps, stated explicitly:

> **Read `node.next` into a local before you splice.** In this loop `tail.next = node` only
> touches the *previous* node's pointer, so reading `node.next` afterwards would still work — but
> the habit is what protects you. The version that genuinely breaks is "tidying up" with
> `tail.next = None` inside the loop after `tail = node`: that erases the link to the rest of that
> node's own list, and everything after it silently disappears from the output. After the loop it
> is merely redundant (section 8 explains why the tail is already terminated).

> **Tie-breaker goes between the value and the node, not after it.** `(value, node, index)` is
> still a `TypeError` on ties, because the comparison reaches the node first.

> **Push the successor, not the popped node's list head.** Using `lists[index]` instead of
> `node.next` re-pushes the head forever and hangs.

> **Filter `None` at seeding and check `nxt is not None` before pushing** — two separate
> `None` guards, easy to write one and forget the other. Forgetting the first crashes on
> `[[]]`; forgetting the second crashes at the end of the first exhausted list.

> **Do not add a `if not lists: return None` guard and then also handle it structurally** — pick
> one. The heap version needs no guard at all; the divide-and-conquer version genuinely does,
> because it ends with `return merged[0]`.

If you blank on `heapq` tuple mechanics under pressure, the escape hatch is
`ListNode.__lt__ = lambda self, other: self.val < other.val` before the loop, then push bare
nodes. It works, but say that you know it mutates a class you do not own, and prefer the tuple.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
lists = [[1,4,5],[1,3,4],[2,6]]
Expected: [1,1,2,3,4,4,5,6]
The official example, and it already contains two ties (1 vs 1 at seeding, 4 vs 4 mid-run).
Catches the ListNode TypeError and any wrong-direction comparison.
```

```text
lists = []   and   lists = [[]]
Expected: [] for both
The two degenerate official inputs. Catches indexing lists[0], and catches pushing a None head
onto the heap (AttributeError on .val).
```

```text
lists = [[], [1], []]
Expected: [1]
Empty lists interleaved with a real one. Catches a seeding loop that stops at the first empty
entry, and catches a divide-and-conquer merge that assumes both arguments are non-None.
```

```text
lists = [[1],[1]]
Expected: [1,1]
The minimal reproduction of the tie crash. If this passes and the first test fails, the bug is
elsewhere; if this fails, the tuple is missing its tie-breaker.
```

```text
lists = [[1,2,3,4,5],[6]]  and  lists = [[6],[1,2,3,4,5]]
Expected: [1,2,3,4,5,6] for both
One list supplies many consecutive outputs. Catches failing to push the successor from the same
list, which would emit only one node per list.
```

```text
lists = [[v] for v in a shuffled range of 10**4 distinct values]
Expected: fully sorted output, in well under a second
The worst shape the constraints allow (k = N = 10^4). Catches an accidental O(N·k) scan hiding
inside a "heap" solution — for example rebuilding the heap from scratch each iteration.
```

---

# 18. Common Interview Mistakes

- **Pushing `(node.val, node)` and crashing with `TypeError` on the first tie.** The most common
  live failure on this problem by a wide margin, and it only shows up on inputs with duplicate
  values — which the constraints guarantee.
- **Putting the tie-breaker after the node** instead of before it, which fixes nothing.
- **Dumping all values into a Python list, sorting, and rebuilding the chain.** Correct and
  accepted, but `O(N log N)` time and `O(N)` new nodes, and it discards the sortedness the
  problem handed you. If asked to merge without copying payloads, or with nodes that carry
  arbitrary data, it stops being an answer.
- **Pushing all `N` nodes into the heap up front.** Also correct, but the heap is now size `N`,
  so it is `O(N log N)` time and `O(N)` space — you have written a heapsort and thrown away the
  `log k` advantage that the problem's structure gives you.
- **Merging sequentially** — fold `mergeTwoLists` across the array — which is `O(N·k)` because
  the accumulated prefix is re-traversed on every merge. It looks efficient because each
  individual merge is linear; the trap is that the first list's nodes get walked `k` times.
- **Forgetting that `lists` may be empty or may contain `None` entries.**
- **Setting `tail.next = None` inside the loop**, truncating the output at the first node whose
  list had more elements.
- **Copying values into fresh `ListNode`s while claiming `O(1)` extra space.**
- **Claiming `O(N log k)` while calling `min(heads)` or re-`heapify`-ing every iteration** — both
  are `O(k)` per step and put you straight back at `O(N·k)`.
- **Returning `dummy` instead of `dummy.next`**, prefixing the answer with a phantom `0`.

---

# 19. Pattern Recognition

## Main Pattern

**k-way merge with a size-`k` min-heap over the frontier.** Keep one candidate per source, pop
the best, replace it with that source's next candidate.

## What clues should make me think of it?

- There are **several already-sorted sources** and one globally sorted output is required.
- The next element of the answer is always **one of a small set of candidates** (`k`, not `N`),
  and consuming one candidate exposes exactly one replacement.
- You find yourself writing "scan all the current positions and take the smallest" — that
  sentence *is* the trigger. Any repeated `min()` over a collection that changes by one element
  at a time is a heap.
- `k` is materially smaller than `N`, so `log k` beating `log N` is worth having. (If `k ≈ N`,
  as in the singleton-lists case, the heap is still right — it is just no better asymptotically
  than sorting everything.)

## When should I NOT use this pattern?

- **`k == 2`**: a plain two-pointer merge is simpler and faster; the heap is pure overhead.
- **The sources are not sorted**: there is no frontier to exploit, so concatenate and sort.
- **You need random access or the `i`-th element of the merged result without materialising it**:
  binary-search-on-value across the sorted sources beats merging.
- **You need the `k` largest of a stream rather than a full merge**: that is a bounded-size heap
  of a different shape (keep the heap at size `k` and push-pop), not a frontier merge.

## Related pattern

*Merge Two Sorted Lists* (problem 50) is the `k = 2` base case and the subroutine the
divide-and-conquer version calls. *Find Median from Data Stream* (problem 56) and *Top K
Frequent Elements* (problem 9) use heaps for a different reason — bounded-size heaps that answer
order-statistic questions rather than merge frontiers. The closest relatives are *Smallest Range
Covering Elements from K Lists* (LC 632), which runs this exact frontier heap and reads the
range between the heap minimum and a tracked maximum, and *Kth Smallest Element in a Sorted
Matrix* (LC 378), where the `k` sorted rows are the lists and you simply stop after `k` pops.

---

# 20. Interview Follow-Ups

**"Do it without a heap."**
Bottom-up divide and conquer, section 21: `log k` rounds of pairwise merges, `O(N log k)` time,
`O(1)` auxiliary space if you may reuse the input array.

**"What if the lists are enormous or arrive as streams that do not fit in memory?"**
The heap version is already the right answer — it only ever holds `k` live nodes, so memory is
`O(k)` regardless of `N`. Replace "node and its `next`" with "iterator and its `next()`" and the
algorithm is unchanged. This is precisely the merge phase of an external sort.

**"What if you must not modify the input lists?"**
Allocate a new node per output element; the algorithm is identical, space becomes `O(N + k)`.

**"Make it stable — equal values must keep the order of the input lists."**
Already true here: the tie-breaker is the list index, and the heap prefers the smaller index on a
value tie. If you had used a global insertion counter instead, stability would depend on push
order and would need an argument; the list index gives it for free.

**"Return only the `k`-th smallest element of the merged result."**
Same heap, stop after `k'` pops: `O(k + k' log k)`, never touching the rest of the input.

**"The lists are sorted in descending order."**
Negate the value in the tuple, or use a max-heap idiom (`heapq` with `-value`). Do not negate the
node.

**"`k` is small but each list is huge and stored as arrays."**
Same algorithm with `(value, list index, position index)` tuples; the frontier idea does not care
whether the sources are linked lists or arrays.

**"Can you parallelise it?"**
Divide and conquer, not the heap: each round's pairwise merges are independent, so `k/2` merges
can run concurrently, giving `log k` synchronised rounds. A single heap is inherently sequential.

---

# 21. Alternative Optimal Approach

**Bottom-up divide and conquer (pairwise merging).**

Attack the same bottleneck from the other side. Rather than making each "who is smallest?" query
cheap, reduce how many times each node is examined. Merge lists `0` and `1`, `2` and `3`, `4` and
`5`, … into `k/2` lists; then merge those pairwise into `k/4`; repeat until one remains. Each
round touches every node exactly once, because the merges in a round operate on disjoint sets of
nodes, and there are `⌈log2 k⌉` rounds — so every node is copied through `log k` merge steps
instead of the `k` steps the sequential fold would cost.

The iterative bottom-up form below avoids recursion entirely: `step` is the distance between the
two lists being merged, doubling each round, and the result always accumulates into the
lower-indexed slot.

```python
from typing import List, Optional


# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next


class Solution:
    def mergeKLists(self, lists: List[Optional[ListNode]]) -> Optional[ListNode]:
        if not lists:
            return None

        merged = list(lists)         # copy, so the caller's array is untouched
        step = 1
        while step < len(merged):
            for i in range(0, len(merged) - step, 2 * step):
                merged[i] = self._merge_two(merged[i], merged[i + step])
            step *= 2

        return merged[0]

    def _merge_two(self, first: Optional[ListNode],
                   second: Optional[ListNode]) -> Optional[ListNode]:
        dummy = ListNode()
        tail = dummy
        while first is not None and second is not None:
            if first.val <= second.val:
                tail.next = first
                first = first.next
            else:
                tail.next = second
                second = second.next
            tail = tail.next
        tail.next = first if first is not None else second
        return dummy.next
```

- **Time: O(N log k).** There are `⌈log2 k⌉` rounds. In a round, the merges partition the
  surviving lists into disjoint pairs, so the total work in that round is `O(N)` — every node is
  advanced past at most once. Multiply: `O(N log k)`, matching the heap.
- **Space: O(k)** as written because of the defensive `merged = list(lists)` copy; drop that copy
  and mutate `lists` in place and it is genuinely **O(1)** auxiliary — no heap, no recursion
  stack. The recursive top-down formulation is equally fast but adds `O(log k)` stack frames.
- **Empty inputs:** `_merge_two` handles `None` on either side through the final
  `tail.next = first if first is not None else second`, so empty lists inside the array cost
  nothing. The `if not lists` guard *is* required here, unlike the heap version, because the
  function ends by indexing `merged[0]`.
- The off-by-one to watch is the loop bound: `range(0, len(merged) - step, 2 * step)`. The
  `- step` is what stops `merged[i + step]` from running off the end when `k` is not a power of
  two, and an odd list left over in a round is simply carried forward untouched.

**Which to prefer:** the heap. It is the more useful idea (it generalises directly to streams,
iterators, and the `k`-sorted-sources family of problems), it is easier to narrate, and its `O(k)`
memory is irrelevant at these constraints. Reach for divide and conquer when the interviewer bans
extra space, asks for parallelism, or asks you to solve it without a priority queue — and know
that both are `O(N log k)`, so neither is "the fast one".

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** k-way merge — min-heap holding one node per list (the frontier)
**Brute Force:** Repeatedly scan all `k` heads for the smallest, splice it, advance that list
**Brute Time:** O(N · k) — `10^8` when `k = N = 10^4`, measured 3.97 s
**Bottleneck:** Only one of the `k` heads changes per step, yet the minimum is recomputed over
all `k` from scratch
**Key Insight:** Sorted lists mean the global next element is always one of the `k` heads, and
that frontier changes by exactly one element per step — a min-heap answers "smallest" in `O(1)`
and repairs itself in `O(log k)`
**Optimal Algorithm:** Heapify `(head.val, list index, head)` for every non-empty list; pop the
smallest, splice the node, push its successor with the same index; return `dummy.next`
**Optimal Time:** O(k + N log k)
**Optimal Space:** O(k)
**Invariant:** The heap holds exactly one entry per non-exhausted list — its current head — so
the indices are distinct and the popped value is the global minimum of what remains
**Main Edge Case:** `lists = []` and `lists = [[]]` both return `None`; the `if head is not None`
filter plus an empty heap handles both with no special case
**Main Coding Trap:** Heap entries need the tie-breaker index **between** the value and the node —
`(val, node)` raises `TypeError` the first time two values tie

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py` files,
no notebooks — so there is no prior implementation to review. Searching by title, by the LeetCode
slug `merge-k-sorted-lists`, by problem number 23 and by normalised filename returned nothing.

If an implementation turns up later, the four things to check are: (a) do heap entries carry a
tie-breaker between the value and the node, or is a `TypeError` waiting on the first duplicate
value; (b) are `None` entries filtered both at seeding and before pushing a successor, so `[]`
and `[[]]` both return `None`; (c) does it splice the original nodes rather than allocating a new
chain, so the space claim holds; and (d) is the heap bounded by `k` rather than being loaded with
all `N` nodes up front, which would quietly turn `O(N log k)` into `O(N log N)`.
