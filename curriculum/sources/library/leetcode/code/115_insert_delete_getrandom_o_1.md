# Insert Delete GetRandom O(1)

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/insert-delete-getrandom-o1
**Topics:** Array, Hash Table, Math, Design, Randomized
**Main Pattern:** Indexable set — dense array + value→index hash map, with swap-with-last deletion
**CSV Position:** 115
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

Design a class `RandomizedSet` supporting three operations, each in **average O(1)** time:

- `insert(val) -> bool` — add `val` if it is not already present; return `True` if the set
  changed, `False` if it did not.
- `remove(val) -> bool` — delete `val` if present; return `True` if the set changed, `False`
  otherwise.
- `getRandom() -> int` — return an element chosen **uniformly at random** from the current
  contents. Every element must have the same probability of being returned.

Details that actually drive the design:

- **It is a set, not a multiset.** Inserting a value already present is a no-op that returns
  `False`. (The multiset version is a separate, harder problem — LC 381.)
- **The return values are part of the contract.** LeetCode compares them, and they encode "did
  the set change", not "is the value present afterwards".
- **`getRandom` is sampling *with replacement*.** It does not remove anything and may return the
  same value twice in a row.
- **`getRandom` is only ever called on a non-empty set** — guaranteed, so no empty-case policy is
  needed.
- **Nothing in the API observes order.** There is no iterator, no "get the k-th element", no
  "return them in insertion order". This sounds like a triviality and is in fact the single
  observation the whole solution rests on.
- Constraints: `-2^31 <= val <= 2^31 - 1`, at most `2 * 10^5` calls in total across all three
  methods.

**This is a design problem, so "brute force vs optimal" means "naive data-structure choice vs
the right one", not "slow algorithm vs fast algorithm".** There is no slower algorithm to
present; there is a slower *design*, and section 5 presents it.

What makes it hard is that the three requirements pull toward two different structures. O(1)
lookup and deletion **by value** is what hash tables are for. O(1) **uniform random selection**
needs a dense integer index space — you draw a random index and go straight to it — which is
what arrays are for. Hash tables are full of empty slots, so you cannot index into one; arrays
have no notion of "where is the value 7", so you cannot delete from one in O(1). Neither
structure alone can do all three.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the three operations and their return semantics.
2. Say the conflict out loud: hashing gives O(1) by value, arrays give O(1) by index, and
   `getRandom` needs an index while `insert`/`remove` need a value.
3. Show why each single structure fails, concretely — a list fails on `remove`, a set fails on
   `getRandom`.
4. Ask the question that unlocks it: **does anything about the order of elements matter?**

Something you could actually say:

> "Three operations, all average O(1). Two of them are keyed by value, so my instinct is a hash
> set. But `getRandom` has to be uniform in O(1), and I can't sample a Python `set` in constant
> time — I'd have to copy it into a list first, which is O(n) per call.
>
> The other direction: a plain list gives me `random.choice` in O(1), but `insert` has to check
> for duplicates, which is an O(n) scan, and `remove` is an O(n) scan plus an O(n) shift.
>
> So each structure solves two of the three. The question I want to ask is whether the order of
> elements is observable anywhere in this API — and it isn't, there's no iterator and no indexing.
> That means when I delete from the middle of the array, I don't have to shift anything to close
> the gap: I can plug the hole with whatever element is cheapest to move, which is the last one.
> That single freedom is what makes O(1) deletion possible.
>
> So: keep the elements in a dense array for sampling, and a dict from value to its index in that
> array for lookup and deletion. Let me write the list-only version first to make the cost
> concrete, then fix it."

---

# 3. Clarifying Questions

- Are duplicates allowed — is this a set or a multiset? (Set. Worth confirming, because the
  multiset variant changes the map's value type from an index to a *collection* of indices.)
- What exactly do `insert` and `remove` return: whether the set changed, or whether the value is
  present? (Whether it changed.)
- Is `getRandom` guaranteed to be called only on a non-empty set, or should it raise / return a
  sentinel when empty?
- Does `getRandom` need to be uniform, or merely "random"? (Uniform — say it, because
  "grab the last element" is technically random-ish and completely wrong.)
- Does anything need to preserve **insertion order**, or provide iteration? (No — and this is the
  question that unlocks the solution, so ask it deliberately rather than assuming.)
- "Average O(1)" — is expected/amortised acceptable, or do you want worst-case guarantees?
  (Average, as stated. Worst-case O(1) would require perfect or cuckoo hashing.)
- Is there a memory budget? The standard answer stores each element twice.

**Which constraints actually decide the design:** up to `2 * 10^5` operations means an O(n)
`remove` degrades to roughly `2 * 10^5 × 2 * 10^5 = 4 × 10^10` element touches in the worst case
— hopelessly slow, so linear scans are ruled out by the operation count, not by any single call.
Values span the entire signed 32-bit range, which rules out a direct-address table (`2^32`
slots ≈ 4 billion entries) and forces hashing. And "average O(1)" is exactly the phrasing that
licenses a hash table, whose bounds are expected rather than worst-case.

---

# 4. What Should I Notice?

### "Uniformly random element in O(1)" forces a dense array

Uniform sampling in constant time has essentially one implementation: draw an integer uniformly
from `[0, size)` and index straight into a container. That requires the elements to occupy
positions `0, 1, …, size - 1` with **no gaps** — every index the random draw can produce must
hold a live element. Any structure with holes (a hash table's empty slots, an array with
tombstones) breaks this, because you would then have to re-draw or scan, and the cost becomes a
function of how sparse the structure is.

So: *an array, kept dense, is not a choice — it is forced by `getRandom`.*

### "Insert if absent" and "remove if present" force a hash table

Both operations are membership queries by value, and the value range is `2^32` wide, so a direct
array indexed by value is out. Hashing is the only O(1) answer.

### Deleting from the middle of an array is O(n) *only because of order*

`list.remove` and `del lst[i]` are O(n) because Python must shift every later element one slot
left to keep the array contiguous. That shifting exists purely to preserve the relative order of
the survivors. **Nothing in this API can observe that order** — `getRandom` is uniform over the
*set*, so every permutation of the array is equally correct. Therefore we are free to close the
hole by moving *any* element into it, and the cheapest element to move is the last one, because
deleting the last element of a dynamic array is O(1).

This is the key observation, and it is worth saying in exactly this shape in an interview:
*"the O(n) in array deletion is the price of order; I'm not being asked to pay for order."*

### The map must store the *index*, not just presence

If the dict were a set (`{val}`), we would know that `val` exists but not *where* it is, and
finding it would mean an O(n) scan — reintroducing exactly the cost we removed. Storing
`value → index` is the same move as *Two Sum*: the map holds the position, so the answer to
"where is it?" is O(1) rather than "does it exist?" plus a search.

### "Average O(1)" rather than "O(1)"

Two things in the implementation are not worst-case constant: dict operations (expected O(1),
degradable under adversarial collisions) and `list.append` (amortised O(1) — CPython
over-allocates geometrically, so occasional reallocations are absorbed across many appends).
The problem's wording accommodates both, and saying which of your operations are expected versus
amortised is a mark of precision.

---

# 5. Brute-Force Approach

## Intuition

There is no slower *algorithm* here, so the baseline is the naive *design*: keep everything in a
plain Python list and answer every question with a linear scan. It is obviously correct and it
gets `getRandom` right for free, which makes the failure mode easy to isolate.

## Algorithm

- **State:** one list, `values`, holding the elements with no duplicates.
- **`insert(val)`:** scan the list; if `val` is found, return `False`. Otherwise append and
  return `True`.
- **`remove(val)`:** scan the list; if `val` is absent, return `False`. Otherwise call
  `list.remove`, which scans again to find it and then shifts every later element one slot left.
- **`getRandom()`:** `random.choice(values)` — one random draw and one index.

## Python Code

```python
import random
from typing import List


class RandomizedSet:

    def __init__(self):
        self.values: List[int] = []

    def insert(self, val: int) -> bool:
        if val in self.values:       # linear scan
            return False
        self.values.append(val)
        return True

    def remove(self, val: int) -> bool:
        if val not in self.values:   # linear scan
            return False
        self.values.remove(val)      # another scan, then shifts every later element
        return True

    def getRandom(self) -> int:
        return random.choice(self.values)
```

## Time Complexity

Let `n` be the current number of elements.

- `insert`: `val in self.values` compares `val` against elements until it finds a match or
  exhausts the list — `O(n)` comparisons. The `append` itself is amortised O(1). So **O(n)**.
- `remove`: the membership test is O(n), and `list.remove` then performs its own O(n) search
  followed by an O(n) memmove of the tail. So **O(n)**, with a constant factor of roughly three
  passes.
- `getRandom`: `random.choice` reads `len`, draws one bounded random integer and indexes once —
  **O(1)**, already correct and already uniform.

Across a sequence of `m` operations where the set grows to size `n`, the total is `O(m · n)`.
With `m = n = 2 × 10^5`, that is `4 × 10^10` element comparisons — minutes to hours in Python,
against a limit measured in seconds.

## Space Complexity

**O(n)** — one Python list holding `n` integers, plus CPython's geometric over-allocation slack.
This is the one thing the baseline does better than the final design, which stores each element
twice.

## Why This Approach Is Too Slow / Not Ideal

Two concrete pieces of wasted work, and they are different in character:

1. **The membership scan has no memory across calls.** Every `insert` re-derives, from scratch,
   knowledge that previous calls already established — which values are in the set. Nothing is
   retained between operations; the list is asked to answer a question it is structurally bad at.
   This is the same waste as *Two Sum*'s inner loop, spread across method calls instead of loop
   iterations.
2. **`list.remove` shifts the tail purely to preserve order.** Removing element `i` from a list
   of size `n` memmoves `n - i - 1` elements one slot left. Those writes accomplish nothing that
   this API can observe — the only reason they happen is that Python lists are ordered sequences
   and `remove` must keep them that way. We are paying for a guarantee we were never asked for.

A second naive design fails in the mirror-image way and is worth naming so you can dismiss it:
use a plain Python `set`. `insert` and `remove` become O(1), but `getRandom` has no O(1)
implementation — `random.choice` requires a sequence, so you would write
`random.choice(tuple(self.elements))`, which copies all `n` elements on **every single call**.
Each design nails two of the three operations. The optimal design is precisely the one that
stops choosing.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

**(a) The membership search.** Both `insert` and `remove` begin by asking "is `val` in here?" and
answer it by walking the array. The array is the same array as last call, mostly unchanged, and
the answer to "which values are present" is fully determined by the operations already performed
— yet nothing carries that knowledge forward.

**(b) The search for the *position* of `val` inside `remove`.** Even granting that we know `val`
is present, `list.remove` still has to find it. That is a second linear scan answering "where?",
a strictly harder question than "whether?".

**(c) The tail shift.** `n - i - 1` element moves whose only purpose is to keep the survivors in
their original relative order. Unlike (a) and (b), this is not a *search* — it is real memory
traffic done for a property no caller can see.

## What information do I wish I had?

> **Wish 1:** "Given a value, tell me in O(1) not just *whether* it is in the set, but **at which
> array index it currently lives**."

Note the phrasing carefully. "Whether" alone would fix `insert` and leave `remove` doing a scan.
Asking for the index is what collapses both (a) and (b) into a single lookup — the same upgrade
from set to map that *Two Sum* needs, for the same reason.

> **Wish 2:** "Let me delete an element from the middle of the array without touching anything
> except that slot."

This one is not a data-structure wish at all — it is a wish to be *released from a constraint*.
And the release is already available: the API never exposes order, so the survivors do not have
to stay in their original relative positions. The moment you notice that, "delete from the
middle" stops being an operation the array is bad at.

> **Wish 3 (the one that rules out the tempting shortcut):** "Keep the array dense, so that
> `getRandom` remains one draw and one index forever."

The obvious alternative to shifting is a **tombstone**: mark the slot dead and leave it. That
makes deletion O(1) but breaks `getRandom` — a random index might land on a dead slot, so you
must re-draw, and the expected number of draws is `size / live_count`, which grows without bound
as deletions accumulate. You would then need periodic compaction to restore the bound. Density
is worth protecting.

## What data structure or technique provides that?

**Wish 1 → a dict mapping value → index.** One hash lookup answers both "is it here?" and
"where?". Expected O(1). The dict's *keys* are the set's contents; its *values* are positions in
the array.

**Wish 2 → swap-with-last.** To delete the element at index `hole`:

1. Take the element currently at the end of the array, `last`.
2. Write it into `values[hole]`, overwriting the doomed element.
3. Tell the map about the move: `index_of[last] = hole`.
4. `values.pop()` — removing the *last* slot of a dynamic array is O(1), no shifting, and the
   array stays dense because the only hole we created was immediately filled.
5. `del index_of[val]` — forget the deleted value.

Five constant-time steps. The array's order is scrambled by this, which is exactly the freedom we
just established we have.

**Wish 3 → the same trick, for free.** Because the hole is filled in the same operation that
creates it, the array is dense at every observable moment. `getRandom` therefore never has to
re-draw or skip.

**Why the two structures must be updated in lockstep.** Everything rests on the invariant
`values[index_of[v]] == v` for every `v`. Every mutation touches both containers, and the *order*
of those touches is where the one genuine bug in this problem lives — see section 12 and 16.

## What complexity does that remove?

- `insert`: **O(n) → O(1) expected** — one dict membership test, one dict write, one amortised
  O(1) append.
- `remove`: **O(n) → O(1) expected** — one dict lookup, one array read, one array write, one dict
  write, one O(1) pop, one dict delete. No scan, no shift, no reallocation of the tail.
- `getRandom`: **O(1) → O(1)**, unchanged in cost but now *preserved*: the swap-with-last rule is
  what keeps it O(1) instead of degrading as elements are deleted.
- Space: **O(n) → O(n)**, with the constant roughly doubled — every element is now stored once in
  the array and once as a dict key. That is the trade, and it is the honest thing to name when
  you present the design.

---

# 7. Optimal Approach

## Core Idea

Two containers, kept in perfect sync:

- `values` — a Python list holding every element exactly once, in **no meaningful order**,
  occupying slots `0 … n-1` with no gaps.
- `index_of` — a dict mapping each element to its current position in `values`.

`insert` appends to the array and records the new position. `remove` looks up the position,
plugs the resulting hole with the array's last element (fixing that element's recorded position),
shrinks the array, and forgets the deleted value. `getRandom` draws one uniform index into the
dense array.

## Why This Works

**`getRandom` is uniform** because `values` has exactly one slot per element and no dead slots,
so a uniform draw over `[0, n)` is a uniform draw over the set. `random.choice` on a list is
implemented as `seq[self._randbelow(len(seq))]`, where `_randbelow` produces a uniform integer in
`[0, n)` by rejection sampling on random bits — so it is genuinely uniform, not
modulo-biased, and it is O(1) because indexing a list is O(1).

**`remove` is correct in both of its cases**, and it is worth separating them:

- *The deleted element is not the last one.* Then `last` is a different element. Writing it into
  `values[hole]` temporarily duplicates it (it now appears at `hole` and at the end);
  `index_of[last] = hole` re-points it at the earlier copy; `values.pop()` discards the stale
  copy at the end; `del index_of[val]` removes the deleted element's key. Both containers end up
  consistent, with size `n - 1`.
- *The deleted element **is** the last one.* Then `last` **is** `val`. `values[hole] = last` is a
  self-assignment, and `index_of[last] = hole` re-writes the key we are about to delete with the
  value it already had — both no-ops. `values.pop()` removes it from the array, and
  `del index_of[val]` removes it from the map. Correct — **but only because the delete happens
  last.** Reverse those two lines and the assignment resurrects the key you just deleted, leaving
  a phantom entry whose index points one past the end of the array.

**`insert` cannot corrupt the invariant** because it checks membership first and, on the
insert path, records `len(values)` — the index the appended element is *about to* occupy —
before appending.

## Invariant

**At every moment between operations:**

1. `values` contains each element of the set exactly once, in slots `0 … len(values) - 1`, with
   no empty or dead slots.
2. `index_of` has exactly one key per element, so `len(index_of) == len(values)`.
3. For every element `v`: `0 <= index_of[v] < len(values)` **and** `values[index_of[v]] == v`.

Clauses 1 and 3 together say the array and the map are two views of the same set, one keyed by
position and one keyed by value. Clause 1 is what makes `getRandom` both correct and O(1);
clause 3 is what makes `remove` O(1); clause 2 is the cheapest thing to assert in a test, and it
is violated by exactly the ordering bug described above — which is why it is worth asserting.

---

# 8. Step-by-Step Optimal Algorithm

**`__init__`**

1. `self.values = []` — the dense array of elements.
2. `self.index_of = {}` — value → its position in `self.values`.

**`insert(val)`**

1. If `val` is a key of `index_of`, return `False` without touching anything.
2. Record `index_of[val] = len(self.values)` — the index the element is about to occupy. Do this
   **before** the append, or use `len(self.values) - 1` after it; mixing the two is an
   off-by-one.
3. `self.values.append(val)`.
4. Return `True`.

**`remove(val)`**

1. If `val` is not a key of `index_of`, return `False`.
2. `hole = self.index_of[val]` — where the doomed element lives.
3. `last = self.values[-1]` — the element that will fill the hole. Read it **now**, before any
   mutation.
4. `self.values[hole] = last` — fill the hole.
5. `self.index_of[last] = hole` — record the move.
6. `self.values.pop()` — drop the now-duplicated final slot; O(1) for a dynamic array.
7. `del self.index_of[val]` — **last**. When `val` was the final element, `last is val`, and this
   line is the one that actually removes it.
8. Return `True`.

**`getRandom()`**

1. Return `random.choice(self.values)` — one uniform draw over `[0, len)` and one index.

---

# 9. Optimal Python Solution

```python
import random
from typing import Dict, List


class RandomizedSet:

    def __init__(self):
        self.values: List[int] = []         # the elements, in no meaningful order
        self.index_of: Dict[int, int] = {}  # value -> its position in self.values

    def insert(self, val: int) -> bool:
        if val in self.index_of:
            return False
        self.index_of[val] = len(self.values)
        self.values.append(val)
        return True

    def remove(self, val: int) -> bool:
        if val not in self.index_of:
            return False

        hole = self.index_of[val]
        last = self.values[-1]

        # Fill the hole with the last element, shrink the array, and only THEN
        # forget `val`. Deleting last is what keeps the val-is-last case right:
        # there `last is val`, so the line above re-points `val` at itself and
        # the delete below is the thing that actually removes it.
        self.values[hole] = last
        self.index_of[last] = hole
        self.values.pop()
        del self.index_of[val]
        return True

    def getRandom(self) -> int:
        return random.choice(self.values)
```

---

# 10. Optimal Complexity

## Time Complexity

**Average O(1) per operation**, derived one operation at a time.

- **`insert`** does a dict membership test (hash the key once, probe the table — expected O(1)),
  a `len()` (CPython stores the length, O(1)), a dict insert (expected O(1)), and a
  `list.append`. The append is **amortised** O(1): CPython over-allocates the backing buffer
  geometrically, so `n` appends trigger O(log n) reallocations copying `n`, `n/2`, `n/4`, …
  elements in total — a geometric series summing to O(n), i.e. O(1) per append averaged over the
  sequence. So `insert` is expected-and-amortised O(1).
- **`remove`** does one dict membership test, one dict read, one list index read, one list index
  write, one dict write, one `list.pop()` from the end (O(1) — no shifting, and CPython does not
  shrink the buffer on every pop), and one dict delete. Seven constant-time steps, all expected
  O(1). Crucially there is **no scan and no memmove**, which is the entire point.
- **`getRandom`** reads `len`, calls `_randbelow` (a bounded number of expected random-bit draws
  — rejection sampling, expected constant), and performs one list index. O(1).

Over `m = 2 × 10^5` operations the total is O(m) expected, versus the baseline's O(m · n).

The honest caveat: dict operations are **expected**, not worst-case, O(1). An adversary who can
predict the hash table's layout can force collisions and degrade a single operation to O(n) —
Python integers hash to themselves for small magnitudes, so this is constructible in principle.
The problem asks for *average* O(1), which is exactly what this provides; say "expected" out
loud rather than "guaranteed".

## Space Complexity

**O(n)**, with a constant factor of roughly 2–3× a bare list.

Each element is stored twice: once as a value in `values` and once as a key in `index_of`
(alongside its integer index). CPython dicts resize when they pass roughly two-thirds load, so
the table holds about `1.5n` slots' worth of capacity, and the list's geometric over-allocation
leaves up to ~12% slack. None of this changes the asymptotics, but "I'm storing every element
twice, and that's the price of the O(1) removal" is the right sentence to say when presenting the
design.

---

# 11. Why Is This Optimal?

Each operation is O(1) expected, and no operation can be faster than constant time, so per-call
time cannot be improved asymptotically. The interesting questions are about space and about
whether two structures are really necessary.

**Space is Ω(n) and forced.** The class must be able to answer membership for any of the `n`
stored values and must be able to reproduce any of them from `getRandom`, so it has to retain
them all. Ω(n) space is unavoidable. The design uses roughly `2n` slots, and that constant factor
is a genuine tradeoff, not an asymptotic loss.

**Could one structure do it?** Not with Python's built-ins. Any structure giving O(1) membership
by value must be hash-based, and Python's `set` and `dict` do not expose their internal slot
array, so you cannot sample a slot and check whether it is occupied. In a language where you
*can* reach into an open-addressing table, rejection-sampling slots gives expected O(1) uniform
selection with a single structure — provided the load factor is bounded below, which requires
shrinking the table after deletions. That is a real alternative in C++ or Rust, and it is worth
mentioning as the answer to "do you really need two containers?", but it is not available here.

So: **this is the standard interview-optimal design.** The named tradeoff is the 2× space and the
scrambled element order.

---

# 12. Correctness Reasoning

Take the invariant of section 7 and check each operation preserves it.

**Initial state.** `values == []` and `index_of == {}` satisfy all three clauses vacuously.

**`insert` when `val` is present.** No container is touched and `False` is returned. The
invariant is trivially preserved, and the return value is correct because the set did not change.

**`insert` when `val` is absent.** Let `n = len(values)` before the call. We write
`index_of[val] = n` and then append, making `len(values) == n + 1` with `values[n] == val`. Clause
3 holds for `val` because `values[n] == val`; it holds for every other element because their
slots were not touched and the array only grew. Clause 1 holds because slot `n` is now occupied
and no slot was vacated. Clause 2 holds because both containers grew by exactly one. `True` is
correct because the set gained `val`.

**`remove` when `val` is absent.** Nothing is touched, `False` returned.

**`remove` when `val` is present — the general case (`val` is not the last element).**
Before the call, `values[hole] == val` and `values[n-1] == last` with `last != val` and
`hole != n-1`. After `values[hole] = last`, slot `hole` holds `last` and slot `n-1` still holds a
stale copy of it. `index_of[last] = hole` makes clause 3 true for `last` again. `values.pop()`
discards the stale slot, restoring "each element exactly once" and leaving the array dense over
`0 … n-2`. `del index_of[val]` removes the only remaining reference to the deleted element. All
other elements were untouched and their indices are all `< n-1`, so they are still in range.
Clause 2 holds: both containers shrank by one.

**`remove` when `val` *is* the last element.** Then `hole == n-1` and `last is val`.
`values[hole] = last` writes `val` over itself — a no-op. `index_of[last] = hole` writes
`index_of[val] = n-1`, the value it already held — also a no-op. `values.pop()` removes it from
the array, and `del index_of[val]` removes it from the map. Both containers shrink by one and all
three clauses hold.

**Why the order in that last case is load-bearing.** Suppose `del index_of[val]` ran *before*
`index_of[last] = hole`. In the general case nothing changes — `last` and `val` are different
keys. But when `last is val`, the delete removes the key and the assignment immediately puts it
back, mapped to `hole == n-1`. After `values.pop()`, `len(values) == n-1`, so `index_of[val]`
points **one past the end**. The set now believes it contains a value it does not: a later
`insert(val)` returns `False` (wrong), and a later `remove(val)` reads `values[n-1]` and raises
`IndexError` or silently corrupts a different element. Clause 2 (`len(index_of) == len(values)`)
is violated the instant the bug occurs, which is why asserting it after every operation is the
cheapest possible test.

**`getRandom` is correct.** By clause 1 the array is dense over `0 … n-1` and holds each element
once, so a uniform index maps to a uniform element. It mutates nothing, so the invariant survives
trivially.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Removing the element that sits **last** in the array | `insert(1); insert(2); remove(2); insert(2)` → last call must be `True` | Deleting from the map before re-pointing the moved element resurrects `val` with an out-of-range index | `del self.index_of[val]` is the final statement, so the self-assignment on the previous line is undone, not preserved |
| Removing the only element | `insert(7); remove(7)` | `self.values[-1]` on an already-emptied list, or a stale key left behind | `hole = 0`, `last = 7`; the write and index update are no-ops, then pop and delete leave both containers empty |
| Removing a value that was never inserted | `remove(2)` on an empty set | `KeyError` from `index_of[val]`, or `IndexError` from `values[-1]` | The membership test is the first statement and returns `False` before anything is read |
| Inserting a duplicate | `insert(4)` five times | The array grows while the map does not, so `len` values diverge and `getRandom` becomes non-uniform (4 over-represented) | The membership test returns `False` with no mutation |
| Remove then re-insert the same value | `insert(1); remove(1); insert(1)` | A stale `index_of[1]` surviving the removal makes the re-insert return `False` | The delete removes the key, so the re-insert takes the append path and records a fresh index |
| Uniformity must survive removals | insert 0…19, remove 5 of them, sample 150 000 times | Tombstones or "skip the dead slots" make some elements more likely, or make `getRandom` non-constant | Swap-with-last keeps the array dense, so one draw over `[0, n)` is still uniform over the set |
| Full 32-bit values, negatives and zero | `-2**31`, `0`, `2**31 - 1` | Assuming non-negative values so you can index an array directly by value | Values are only ever used as dict keys; hashing is sign-agnostic and Python ints are unbounded |
| Maximum operation count | 2 × 10⁵ mixed insert/remove calls | A hidden `val in self.values` or `list.remove` making the run quadratic | Every operation is a fixed number of expected-O(1) dict and list steps |

---

# 14. Dry Run the Optimal Solution

The official sequence:

```text
["RandomizedSet","insert","remove","insert","getRandom","remove","insert","getRandom"]
[[],          [1],     [2],     [2],     [],         [1],     [2],     []]
```

| # | Call | Return | `values` after | `index_of` after |
| - | ---- | ------ | -------------- | ---------------- |
| 1 | `RandomizedSet()` | `null` | `[]` | `{}` |
| 2 | `insert(1)` | `True` | `[1]` | `{1: 0}` |
| 3 | `remove(2)` | `False` | `[1]` | `{1: 0}` |
| 4 | `insert(2)` | `True` | `[1, 2]` | `{1: 0, 2: 1}` |
| 5 | `getRandom()` | `1` or `2` | `[1, 2]` | `{1: 0, 2: 1}` |
| 6 | `remove(1)` | `True` | `[2]` | `{2: 0}` |
| 7 | `insert(2)` | `False` | `[2]` | `{2: 0}` |
| 8 | `getRandom()` | `2` | `[2]` | `{2: 0}` |

Step 6 is the interesting one — the general case of `remove`, expanded statement by statement:

| statement | `values` | `index_of` |
| --------- | -------- | ---------- |
| entry: `hole = index_of[1] = 0`, `last = values[-1] = 2` | `[1, 2]` | `{1: 0, 2: 1}` |
| `values[hole] = last` | `[2, 2]` | `{1: 0, 2: 1}` |
| `index_of[last] = hole` | `[2, 2]` | `{1: 0, 2: 0}` |
| `values.pop()` | `[2]` | `{1: 0, 2: 0}` |
| `del index_of[val]` | `[2]` | `{2: 0}` |

Notice the transient state in the middle two rows: the array briefly holds `2` twice and the map
briefly disagrees with it. Both are repaired before the method returns — that is what makes the
statement ordering worth reading carefully rather than shuffling to taste.

Now the case the official sequence never exercises — **removing the element that happens to be
last** — starting from `values = [1, 2]`, `index_of = {1: 0, 2: 1}`, calling `remove(2)`:

| statement | `values` | `index_of` | note |
| --------- | -------- | ---------- | ---- |
| entry: `hole = 1`, `last = values[-1] = 2` | `[1, 2]` | `{1: 0, 2: 1}` | `last is val` |
| `values[hole] = last` | `[1, 2]` | `{1: 0, 2: 1}` | self-assignment, no-op |
| `index_of[last] = hole` | `[1, 2]` | `{1: 0, 2: 1}` | rewrites `2 → 1`, the value it already had |
| `values.pop()` | `[1]` | `{1: 0, 2: 1}` | array is now correct, map is stale |
| `del index_of[val]` | `[1]` | `{1: 0}` | **this line does the real work** |

Run the same trace with the delete moved up two lines and the last two rows become
`values = [1]`, `index_of = {1: 0, 2: 1}` — a phantom `2` pointing at an index that no longer
exists.

---

# 15. How I Would Explain This While Coding

> "I'll keep two things: a list of the elements, and a dict from each element to its index in that
> list. The list exists so `getRandom` can be one draw and one index, which needs the elements
> packed into `0` through `n-1` with no gaps. The dict exists so `insert` and `remove` never scan.
>
> `insert` is easy — if the value is a key, return `False`; otherwise record the index it's about
> to get, which is the current length, then append. I take the length *before* the append,
> because afterwards it's one too big.
>
> `remove` is the whole problem. I look up the index — call it the hole — and I need to delete
> that slot without shifting anything, because shifting is the O(n) I'm trying to avoid. I'm
> allowed to, because nothing in this API can see the order of the array: `getRandom` is uniform
> over the set, so any permutation is equally correct. So I take the last element, write it into
> the hole, update *its* index in the dict, pop the array — popping the end is O(1) — and then
> delete the removed value's key.
>
> The order of those last two matters. If the value I'm removing happens to *be* the last one,
> then 'the last element' is the same value, so `index_of[last] = hole` writes the key I'm about
> to delete. Doing the delete afterwards cleans it up. Doing the delete first means the write puts
> it straight back, pointing one past the end of a list I've just shrunk — and then a future
> `insert` of that value wrongly returns `False`.
>
> `getRandom` is `random.choice` on the list, which is a uniform index and a lookup, so O(1).
>
> Every operation is a constant number of dict and list steps, so average O(1) across the board,
> at the cost of storing each element twice."

---

# 16. How I Should Code It in an Interview

1. **Name the two fields so the relationship is self-documenting** — `values` and `index_of`, not
   `arr` and `d`. State the contract in a comment: `index_of[v]` is the position of `v` in
   `values`.
2. **`insert`: membership test first, then `index_of[val] = len(self.values)`, then append.**
   Take the length *before* appending; the alternative is `len(self.values) - 1` afterwards, and
   people who half-remember which one they chose write the off-by-one.
3. **`remove`: membership test first, then read both `hole` and `last` before mutating anything.**
   Reading state up front keeps the four mutations independent of each other.
4. **Write the four mutations in the order fill → re-index → pop → delete**, and say why the
   delete is last as you write it.
5. **`getRandom` is one line.** `random.choice(self.values)`. If you would rather be explicit,
   `self.values[random.randrange(len(self.values))]` is the same thing.
6. **Return real booleans.** `return True` / `return False`, not truthy values, not `None` on the
   failure path.

Order-of-operations traps to state explicitly:

> **`del self.index_of[val]` must be the last statement of `remove`.** When `val` is the last
> element of the array, `last is val`, so `self.index_of[last] = hole` rewrites the very key you
> are removing. Deleting afterwards removes it; deleting first lets the rewrite resurrect it with
> an index that is out of range after the pop. This is *the* bug in this problem, and it only
> shows up on the "remove the last element" path — which the official example never exercises.

> **Never write `self.values[hole] = self.values.pop()`.** It looks tidy and it is wrong: Python
> evaluates the right-hand side first, so the list shrinks and then the assignment to `hole`
> raises `IndexError` whenever `hole` was the final index. Read `last = self.values[-1]` into a
> variable and pop later.

> **In `insert`, `len(self.values)` must be read before the append.** After appending, the length
> is the new size, so `index_of[val]` would point one slot past the element and the invariant
> `values[index_of[v]] == v` breaks immediately.

And one non-ordering trap: do not reach for `self.values.remove(val)` or `val in self.values`
anywhere. Both are O(n) list operations, and using either one silently restores the baseline's
complexity while the code still looks like the optimal design.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
["RandomizedSet","insert","remove","insert","getRandom","remove","insert","getRandom"]
[[],[1],[2],[2],[],[1],[2],[]]
Expected: [null,true,false,true,(1 or 2),true,false,2]
The official sequence. Catches wrong return values (returning presence instead of "did it
change") and a remove of a non-last element that fails to re-index the moved element.
```

```text
insert(1) -> true; insert(2) -> true; remove(2) -> true; insert(2) -> true
Also assert len(values) == len(index_of) after every call.
This is the "remove the last element" path the official sequence never touches. With the
delete-before-reindex ordering, the final insert returns false and the two containers'
lengths diverge.
```

```text
insert(7) -> true; remove(7) -> true; remove(7) -> false; insert(7) -> true; getRandom() -> 7
Drains the set to empty and refills it. Catches a stale index surviving the removal, and
catches any code path that reads values[-1] before the membership test.
```

```text
insert(-2**31), insert(0), insert(2**31 - 1), then remove the two extremes
Catches an implementation that tries to index an array by value, or that assumes
non-negative input.
```

```text
Insert 0..19, remove 5 of them, then call getRandom() 150,000 times.
Assert every survivor appears, and that each frequency is within ~5% of trials/15
(equivalently, a chi-square statistic under the 99.9th percentile for 14 dof).
Catches non-uniform sampling: tombstoned slots, a getRandom that samples the dict's
iteration order, or one that always returns the last element.
```

```text
200,000 mixed insert/remove operations, timed.
Should finish in well under a second. Catches an accidental `val in self.values` or
`self.values.remove(val)` — those turn the run quadratic and it will not finish.
```

---

# 18. Common Interview Mistakes

- **Deleting the value from the map before re-pointing the moved element.** The single most
  common bug here, and it only fires when the removed value happens to be the last one in the
  array. This is what it looks like:

```python
    def remove(self, val: int) -> bool:          # BROKEN
        if val not in self.index_of:
            return False
        hole = self.index_of[val]
        last = self.values[-1]
        del self.index_of[val]        # too early
        self.index_of[last] = hole    # when last IS val, this puts val straight back
        self.values[hole] = last
        self.values.pop()
        return True
```

  Run `insert(1); insert(2); remove(2); insert(2)` against it: the final `insert` returns `False`
  because a phantom key for `2` survives, and `index_of` is now longer than `values`.

- **Writing `self.values[hole] = self.values.pop()`.** `IndexError` whenever `hole` is the last
  index, because the right-hand side is evaluated first and shrinks the list.
- **Computing the new index *after* appending** in `insert`, so every element's recorded index is
  one too large and the first `remove` corrupts an unrelated element.
- **Shifting instead of swapping** — calling `self.values.remove(val)` or `del self.values[hole]`
  to "keep it tidy". Both are O(n), and both also invalidate every recorded index after `hole`,
  which is a second, worse bug hiding behind the first.
- **Using a `set` plus `random.choice(list(self.elements))`.** Looks O(1); the `list(...)` copies
  every element on every call, so `getRandom` is O(n).
- **Tombstoning deleted slots** and re-drawing in `getRandom`. Deletion becomes O(1) but sampling
  becomes unbounded as the array fills with dead slots — and the uniformity argument now depends
  on the deletion history, which is a much harder thing to defend.
- **`random.randint(0, len(self.values))`.** `randint` is inclusive on both ends, so this can
  produce `len` and raise `IndexError`. Use `randrange(len(...))` or `random.choice`.
- **Returning `None` or a truthy non-boolean** from `insert`/`remove`. The judge compares against
  `true`/`false`.
- **Preserving insertion order out of tidiness.** It is precisely the property you must give up to
  reach O(1); say out loud that you are giving it up and that the API cannot observe it.
- **Claiming worst-case O(1).** It is expected O(1) for the hash operations and amortised O(1)
  for the append. Saying "average, as the problem asks" is both accurate and a signal.

---

# 19. Pattern Recognition

## Main Pattern

**Indexable set: a dense array for positional access plus a hash map from value to position,
with swap-with-last deletion.** More generally: *two structures kept in lockstep, each covering
the other's blind spot.*

## What clues should make me think of it?

- The API demands O(1) for operations keyed **by value** *and* for an operation keyed **by
  position or randomness**. One structure never does both.
- **Nothing in the API observes order.** No iteration, no "k-th element", no insertion-order
  guarantee. That is the licence to reorder the array freely, which is what makes O(1) deletion
  possible. If you find yourself wondering "am I allowed to move that element?", this is the
  question to ask the interviewer.
- Deletion is from the **middle** of a contiguous container, and you need it in O(1).
- The phrase **"average O(1)"** rather than "O(1)" — a hint that hashing is the intended tool.

## When should I NOT use this pattern?

- **When order matters.** If the API exposes insertion order, sorted order or ranks, swap-with-last
  is illegal. You need a linked structure with a hash index (as in LRU Cache) or an
  order-statistics tree / Fenwick tree, and O(1) is off the table for at least one operation.
- **When duplicates are allowed.** The map's value must become a *collection* of indices, and the
  bookkeeping in `remove` gets genuinely fiddly (LC 381).
- **When the sampling must be weighted.** Uniform-by-index only gives uniform-by-element; weights
  need prefix sums with binary search (O(log n)) or the alias method (O(1) queries but O(n)
  rebuild, so it fits static data, not this API).
- **When memory is very tight.** Storing every element twice is a real cost; a language-level hash
  set with slot sampling avoids it, at the price of needing access to the table internals.

## Related pattern

**RandomizedCollection (LC 381)** is this exact design generalised to a multiset — solve it right
after this one, because the swap-with-last step is where it gets interesting. **Random Pick with
Weight (LC 528)** is the weighted counterpart and uses prefix sums instead. **LRU Cache (LC 146)**
is the other canonical "two structures in sync" design — a hash map plus a doubly linked list —
and pairs well with this one because the lesson is identical: pick the structure that makes each
operation O(1) and pay for the synchronisation. And the "map stores the *position*, not just
presence" move is the same one that turns *Two Sum* from O(n²) into O(n).

---

# 20. Interview Follow-Ups

**"Now allow duplicates."** (LC 381, *Insert Delete GetRandom O(1) — Duplicates allowed*)
`index_of` becomes `value → set of indices`. `insert` appends and adds the new index to that set,
returning whether the value was previously absent. `remove` pops an arbitrary index from the set,
swaps in the last element and updates *its* index set — remove the old index and add the hole.
The nasty case is when the removed element and the last element are the same value: the two set
updates then interfere, so you must order them carefully (or special-case `hole == len - 1`).
`getRandom` is unchanged, and it is now automatically weighted by multiplicity, which is usually
what is wanted.

**"Make `getRandom` weighted by an integer weight per element."**
Uniform-by-index no longer works. Keep a Fenwick tree (or prefix-sum array) of weights and binary
search for a random point in `[0, total)` — O(log n) per query and per update. The alias method
gives O(1) queries but needs an O(n) rebuild after any weight change, so it suits static
distributions, not a mutable set.

**"Return `k` distinct random elements."**
Run `k` steps of a Fisher–Yates shuffle over `values`, swapping the chosen elements toward the
front and fixing `index_of` for each swap — O(k), and it leaves the structure valid because
swapping is exactly the operation the design already tolerates. Do **not** call `getRandom` `k`
times and deduplicate; that is the coupon-collector problem and its cost blows up as `k`
approaches `n`.

**"How would you make it thread-safe?"**
A single lock around all three methods is the honest answer, because an operation that mutates
both containers is only correct if no one observes the transient state in the middle of `remove`.
Lock-free is hard here for exactly that reason: the array and the map must appear to change
atomically.

**"Can you avoid storing every element twice?"**
Not in Python with these building blocks. In a language where you control the hash table, you can
store only the table and sample its slots by rejection, provided you shrink the table after
deletions so the load factor stays bounded below. That trades the 2× memory for a dependency on
the table's internals.

**"What if you also needed to iterate in insertion order?"**
Then swap-with-last is illegal. Use a doubly linked list of nodes plus a hash map from value to
node — O(1) insert and remove, order preserved — but you lose O(1) uniform sampling, because a
linked list has no index. If you need both, you are looking at a much heavier structure such as
an order-statistics tree, and `getRandom` becomes O(log n).

---

# 21. Alternative Optimal Approach

**Same design, but branch explicitly on "was it the last element?" instead of relying on
statement order.**

Same containers, same complexity — the difference is entirely in how `remove` avoids the
resurrection bug. Here the map delete happens *first*, and the re-index is guarded by a
comparison that is true exactly when the removed element was not at the end.

```python
import random
from typing import Dict, List


class RandomizedSet:

    def __init__(self):
        self.values: List[int] = []
        self.index_of: Dict[int, int] = {}

    def insert(self, val: int) -> bool:
        if val in self.index_of:
            return False
        self.index_of[val] = len(self.values)
        self.values.append(val)
        return True

    def remove(self, val: int) -> bool:
        if val not in self.index_of:
            return False

        hole = self.index_of[val]
        del self.index_of[val]
        last = self.values.pop()

        # After the pop, `hole` is a valid index only if `val` was NOT the last
        # element. That single comparison replaces the ordering subtlety.
        if hole < len(self.values):
            self.values[hole] = last
            self.index_of[last] = hole
        return True

    def getRandom(self) -> int:
        return random.choice(self.values)
```

- Time: identical — expected O(1) per operation; the branch is one integer comparison.
- Space: identical — O(n) with each element stored twice.

**Why it is worth knowing.** The correctness argument is local rather than order-dependent: you
can point at the `if` and say "this is the case split, and here is what each branch does",
instead of asking the interviewer to trust that four statements are in the right sequence. It is
also the version to reach for if you have been burned by the ordering bug before, or if you are
writing this in a language where `pop`-then-index is more natural.

**Why the section-9 version is the more common answer.** It is straight-line code with no
branch — often described as "the swap trick" precisely because it treats both cases uniformly —
and it reads better once you have internalised why the delete goes last. Pick one, and be able to
explain the case that the other one makes explicit.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Indexable set — dense array + `value → index` hash map, delete by swapping with the last element
**Brute Force:** A single Python list; `in` for membership, `list.remove` for deletion, `random.choice` for sampling
**Brute Time:** O(n) per insert and per remove (scan + tail shift); O(m·n) over `m` operations, ≈ 4 × 10¹⁰ at the limits
**Bottleneck:** Membership and position are re-searched from scratch on every call, and `list.remove` shifts the tail purely to preserve an order nothing can observe
**Key Insight:** The API exposes no ordering, so the hole left by a deletion can be filled with *any* element — pick the last one, because popping the end of a dynamic array is O(1) and keeps the array dense for `getRandom`
**Optimal Algorithm:** `insert`: check the map, record `len(values)`, append. `remove`: look up `hole`, read `last = values[-1]`, write it into the hole, re-index it, `pop()`, then `del index_of[val]`. `getRandom`: `random.choice(values)`
**Optimal Time:** Average O(1) per operation — expected O(1) hashing, amortised O(1) append
**Optimal Space:** O(n), with every element stored twice (array slot + dict key)
**Invariant:** `len(values) == len(index_of)`, the array is dense over `0…n-1`, and `values[index_of[v]] == v` for every element `v`
**Main Edge Case:** Removing the element that is currently *last* in the array — the case the official example never tests
**Main Coding Trap:** `del self.index_of[val]` must come **after** `self.index_of[last] = hole`, and never write `self.values[hole] = self.values.pop()`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py`,
`.java` or `.cpp` files, no notebooks. Searching by problem title, by LeetCode slug
(`insert-delete-getrandom-o1`), by class name (`RandomizedSet`), by normalised filename and by
folder name found no implementation to compare against.

If a solution shows up here later, check it against four things: (a) in `remove`, does the map
delete happen **after** the moved element is re-indexed — or is there an explicit
`if hole < len(values)` branch that makes the case split safe; (b) does `insert` record
`len(values)` *before* the append; (c) is `getRandom` a single index into a dense list, rather
than `random.choice(list(some_set))` or a rejection loop over tombstones; and (d) does any method
contain a hidden linear operation — `val in self.values`, `self.values.remove(...)`,
`self.values.index(...)` or `del self.values[i]` — which would quietly restore O(n) behaviour
while the code still looks like the right design. Finally, run it through a statistical
uniformity check *after* a batch of removals, not just on a freshly filled set.
