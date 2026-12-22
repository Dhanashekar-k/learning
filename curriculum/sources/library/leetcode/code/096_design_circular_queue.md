# Design Circular Queue

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/design-circular-queue
**Topics:** Array, Linked List, Design, Queue
**Main Pattern:** Ring buffer — fixed array + modular index arithmetic + an explicit occupancy count
**CSV Position:** 96
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We must implement a FIFO queue with a **capacity fixed at construction time**, backed by
storage that we never grow, where the storage is treated as a circle: the slot after the last
one is the first one again.

The API, with its exact return contract:

| Method | Returns | Contract |
| ------ | ------- | -------- |
| `MyCircularQueue(k)` | — | Create an empty queue that can hold at most `k` values. |
| `enQueue(value)` | `bool` | Append at the back. `False` if the queue is already full — do **not** overwrite, do **not** raise. |
| `deQueue()` | `bool` | Remove from the front. `False` if the queue is empty. |
| `Front()` | `int` | The value at the front, or `-1` if empty. |
| `Rear()` | `int` | The value at the back, or `-1` if empty. |
| `isEmpty()` | `bool` | — |
| `isFull()` | `bool` | — |

Details that actually change the implementation:

- **"The last position is connected back to the first."** The queue occupies a *contiguous
  window in a ring*, not a prefix of an array. That window can straddle the physical end of the
  buffer, so "the element after slot `i`" is `(i + 1) % capacity`, not `i + 1`.
- **"We can make use of the spaces in front of the queue."** This sentence is the problem's
  entire motivation, and it is a prohibition in disguise: after a `deQueue`, the slot that was
  freed at the front must become reusable **without moving any other element**. A design that
  shifts everything left to keep the front at index 0 technically satisfies the API and
  completely misses the point.
- **Capacity is fixed and known up front.** No resizing, no reallocation, and no per-operation
  allocation. That is what makes a plain array the right substrate.
- **Overflow and underflow are return values, not exceptions.** `enQueue` on a full queue is a
  normal, expected outcome that returns `False`. This is a bounded queue, and the boundedness is
  part of the contract rather than an error condition.
- **`-1` is the empty sentinel**, and it works only because the constraint says
  `0 <= value <= 1000`. A stored value can never be `-1`, so the sentinel is unambiguous. If
  values could be negative the API would be broken and you would need `None` or an exception —
  worth saying out loud, because it shows you read the constraints rather than the prose.
- **No built-in queue types.** `collections.deque` is off the table. A Python `list` used as a
  fixed-size array is fine — it is standing in for `int buf[k]`.

Constraints: `1 <= k <= 1000`, `0 <= value <= 1000`, at most `3000` calls in total.

What makes this a Medium rather than an exercise: a ring has exactly one genuinely hard design
decision, and the whole problem is about it. If you track the window with a `head` pointer and a
`tail` pointer, then **an empty queue and a full queue look identical** — in both cases the two
pointers coincide. Every correct solution is a specific answer to "how do I break that tie", and
being able to name the tie, explain why it is unavoidable, and choose between the two standard
fixes *is* the interview.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the API and, crucially, restate the *failure* semantics — booleans, not exceptions;
   `-1`, not an error.
2. Name the naive design and why it is disqualified: a list with `pop(0)` shifts every element,
   which is exactly the copying the problem says a circular queue exists to avoid.
3. Get to the ring immediately: fixed array, a head index, and arithmetic mod capacity.
4. Then stop and raise the ambiguity yourself, before writing any code. This is the single
   highest-value thing to say in this problem, because a candidate who discovers it while
   debugging looks very different from one who predicts it.

Something you could actually say:

> "So it's a bounded FIFO over a fixed array, and the interesting constraint is that when I pop
> from the front I have to be able to reuse that slot without shifting the rest — otherwise
> every dequeue is O(k) and I've just written a list with extra steps.
> The standard shape is a ring: a head index, and every step is mod capacity. But there's a
> catch I want to deal with up front. If I represent the live region with a head and a tail
> index, then when the queue is empty, head equals tail — and when it's completely full, the
> tail has wrapped all the way around and head equals tail again. Two totally different states,
> identical representation. There are k+1 possible occupancy levels, from 0 to k, and only k
> distinct tail positions for a given head, so by pigeonhole some pair has to collide — it's not
> a bug I can code around, it's a counting fact.
> Two standard fixes. I can store the size explicitly, which costs one integer and makes every
> query trivial, or I can waste one slot so the buffer is k+1 long and 'full' becomes 'tail is
> one behind head'. I'll go with the size counter because Front, Rear, isEmpty and isFull all
> fall straight out of it, and I'll mention when the other one is actually preferable."

---

# 3. Clarifying Questions

- Is `k = 0` possible? (Constraints say `k >= 1`. If it were allowed, a zero-capacity queue is
  permanently empty *and* permanently full, and `[0] * 0` gives an empty buffer whose `%` would
  divide by zero — so it needs an explicit guard.)
- Can a stored value legitimately be `-1`? (No — `0 <= value <= 1000` — which is what makes the
  `-1` sentinel safe.)
- Should `enQueue` on a full queue silently drop, overwrite the oldest, or fail? (Fail with
  `False`. "Overwrite the oldest" is the *other* common ring-buffer policy, used for logging and
  audio, and it is worth naming so the interviewer knows you know both.)
- Does `deQueue` need to return the removed value? (Here it returns only a boolean, so the
  caller must `Front()` first. Slightly awkward API; worth confirming rather than assuming.)
- Are the operations called from multiple threads? (Assume single-threaded. If not, the answer
  changes materially — see section 20, because it is the reason the second design exists.)
- Am I allowed a Python `list` as the backing array, given "no built-in queue structures"?
  (Yes — the prohibition is on `deque`/`Queue`, not on arrays.)

**Which constraints actually decide the design.** Almost none of them force anything, and being
honest about that is better than pretending. `k <= 1000` with `<= 3000` total calls means even
the O(k)-per-dequeue design does at most ~3 × 10⁶ element moves and passes comfortably. So the
constraints do **not** rule out the naive version — the *problem statement* does, in the
sentence about reusing the space at the front. The constraint that does real work is
`0 <= value <= 1000`, which is what licenses `-1` as a sentinel. Recognising that this is a
design question judged on design, not a performance question judged by the clock, is part of
answering it well.

---

# 4. What Should I Notice?

### "Fixed capacity `k`, given in the constructor"

Allocate once, in `__init__`, and never again. That single fact eliminates every dynamic
structure: no appends, no linked-list nodes, no reallocation, no amortised anything. It also
means the worst-case cost per operation can be made *worst-case* O(1) rather than amortised
O(1) — which is exactly why ring buffers are what you find in interrupt handlers, audio
callbacks and network drivers, where an occasional O(k) resize is unacceptable.

### "The last position is connected back to the first"

This is a licence to use `%`. Concretely: the queue's contents live at physical slots
`head, head+1, …, head+size-1`, **all taken mod capacity**. So the contents are a contiguous run
in the ring, which may appear split when you print the raw array. Getting comfortable with
"logically contiguous, physically wrapped" is the whole mental model.

### "We can make use of the spaces in front of the queue"

The problem is telling you the failure mode it wants you to avoid. If the front of the queue is
pinned to physical index 0, then freeing it means moving everything else. Unpinning it — letting
the front *be* an index you store — is what turns O(k) dequeue into O(1). Notice this is a
pure bookkeeping change: no new data, just one integer that says where "the beginning" currently
is.

### Both `isEmpty()` and `isFull()` are in the API

This is the tell. The problem is explicitly asking you to distinguish the two states, which is a
strong hint that distinguishing them is not free. In a ring of `k` slots there are `k + 1`
distinct occupancy levels (0 through k inclusive) but only `k` distinct positions a tail pointer
can occupy relative to a fixed head. `k + 1` states, `k` representations — pigeonhole says at
least one pair collides, and inspection says the colliding pair is exactly *empty* and *full*.
That is not an implementation wart you can be clever about; it is a counting fact, and every
correct design pays for it somehow. Section 6 works through the two ways to pay.

### `Front()` and `Rear()` both return `-1` when empty, and values are `0..1000`

Two things follow. First, `-1` is a safe sentinel. Second — and this is a live bug — the backing
array will be initialised with something, and the natural choice in Python is `[0] * k`. Since
`0` is a **legal value**, you can never infer emptiness from a slot's contents. Occupancy has to
live in the index bookkeeping, never in the payload. Any design that scans the buffer looking
for "unused" slots is broken before it starts.

### At most 3000 calls, `k <= 1000`

Small. This is not a performance problem, and pretending it is would be dishonest. It is a
correctness-under-wrap-around problem: with 3000 operations on a 1000-slot buffer, the head
*will* travel around the ring several times, so any off-by-one in the modular arithmetic will be
found by the tests even though nothing will ever be slow.

---

# 5. Brute-Force Approach

## Intuition

This is a pure design problem, so the "brute force" is the naive *design* rather than a slower
algorithm: keep a plain Python list, append at the end, and remove from the front with
`pop(0)`. Enforce the capacity by comparing `len(items)` against `k`. Every query is then a
one-liner because the front of the queue is always at index 0 and the back is always at
index -1.

## Algorithm

1. `__init__(k)`: store `capacity = k` and an empty list `items`.
2. `enQueue(value)`: if `len(items) == capacity` return `False`; otherwise `items.append(value)`
   and return `True`.
3. `deQueue()`: if `items` is empty return `False`; otherwise `items.pop(0)` and return `True`.
4. `Front()` / `Rear()`: return `items[0]` / `items[-1]`, or `-1` when the list is empty.
5. `isEmpty()` / `isFull()`: compare `len(items)` against `0` / `capacity`.

## Python Code

```python
class MyCircularQueue:
    def __init__(self, k: int):
        self.capacity = k
        self.items = []

    def enQueue(self, value: int) -> bool:
        if len(self.items) == self.capacity:
            return False
        self.items.append(value)
        return True

    def deQueue(self) -> bool:
        if not self.items:
            return False
        self.items.pop(0)  # shifts every remaining element one slot left
        return True

    def Front(self) -> int:
        return self.items[0] if self.items else -1

    def Rear(self) -> int:
        return self.items[-1] if self.items else -1

    def isEmpty(self) -> bool:
        return len(self.items) == 0

    def isFull(self) -> bool:
        return len(self.items) == self.capacity
```

## Time Complexity

Per operation:

- `enQueue`: **amortised O(1)**. `list.append` writes one slot, and CPython over-allocates so
  the occasional internal reallocation is amortised away. Note "amortised", not worst case —
  an individual append can copy the whole list.
- `deQueue`: **O(k)** worst case. `list.pop(0)` removes the first element and then memmoves every
  remaining element one slot toward the front. With `s` elements present it moves `s - 1` of
  them.
- `Front`, `Rear`, `isEmpty`, `isFull`: **O(1)** — indexing and `len()` are constant.

Aggregate cost of a full fill-then-drain cycle on a queue of capacity `k`: the `k` enqueues cost
Θ(k), but the `k` dequeues cost `(k-1) + (k-2) + … + 1 + 0 = k(k-1)/2` element moves, i.e.
**Θ(k²)** to remove `k` items that were each written exactly once.

## Space Complexity

**O(k)**, but *dynamically* so — the list grows and shrinks as elements come and go, and CPython
keeps spare capacity between operations. Contrast with the ring buffer, which allocates exactly
`k` slots once and then never touches the allocator again.

## Why This Approach Is Too Slow / Not Ideal

Be precise about this, because the honest answer has two halves and only one of them is about
speed.

**It passes.** With `k <= 1000` and at most 3000 operations, the worst case is roughly
3000 × 1000 = 3 × 10⁶ element moves, which is milliseconds. Claiming this solution "times out"
would be wrong, and an interviewer who knows the constraints will notice.

**It is nevertheless the wrong answer**, for three concrete reasons:

1. **It does exactly the work the problem exists to eliminate.** The statement says a circular
   queue lets you "make use of the spaces in front of the queue". `pop(0)` refuses that gift: it
   keeps the front pinned to index 0 by physically relocating the entire payload. Submitting this
   is answering a different question.

2. **The cost is quadratic in the queue length, per cycle.** `deQueue` is the *hot* operation in
   every real use of a queue, and it is the one that degrades. Scale `k` from 1000 to 10⁶ — a
   realistic ring-buffer size for a network card — and the Θ(k²) per drain becomes 10¹²
   element moves. The constraint is hiding the flaw, not fixing it.

3. **It is not portable to the setting the data structure is for.** In C, or in a kernel, or in
   an audio callback, there is no growable list and there is no allocator you are allowed to
   call. The ring buffer exists precisely because "one fixed array plus two integers" is
   implementable where `list` is not.

The specific wasted work to name: **every dequeue re-copies data that has not changed, purely to
maintain the convention that the front lives at index 0.** That convention is the thing to
attack.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Follow a single value through the naive design. Suppose the queue holds `[a, b, c, d]` and we
dequeue three times. `d` is written once, then moved by the first `pop(0)`, moved again by the
second, and again by the third — three memory writes for one logical element that nobody
touched. Generalising: an element sitting at logical position `p` is physically relocated once
for every dequeue that happens ahead of it, so an element that waits through `p` dequeues is
copied `p` times.

None of those copies carry information. The queue's *contents* are unchanged by a dequeue except
for losing one element at the front; the copies exist solely to restore the invariant "the front
element is at physical index 0". So the repeated work is **maintaining a convention**, not
computing anything.

Once you see it that way, the fix is obvious and the only question is what it costs: stop
insisting the front is at index 0.

## What information do I wish I had?

> "I wish I could say *where* the front currently is, instead of forcing it to be somewhere.
> Then dequeuing would be moving a marker, not moving data."

Grant that wish and one integer, `head`, replaces every memmove: `deQueue` becomes
`head += 1`. Elements never move again. Each slot is written exactly once per pass around the
ring, and read once.

But granting it immediately raises a second, sharper wish, and this is where the actual design
problem lives. With the front unpinned, the occupied region is a window `[head, head + size)` in
a ring, and I have to be able to answer, in O(1), the two questions the API asks directly:

> "Given the raw index bookkeeping, is the queue empty, and is it full?"

The tempting representation is `head` (index of the front) and `tail` (index one past the back),
because then enqueue writes at `tail` and dequeue reads at `head` and both just advance. It is
also the representation that fails, and it fails for a reason worth stating precisely.

**The counting argument.** Fix `head`. The window's length can be any of the `k + 1` values
`0, 1, …, k`. The tail is determined by the length: `tail = (head + length) mod k`. But
`(head + length) mod k` takes only `k` distinct values as `length` ranges over `k + 1` values —
so two lengths must map to the same tail. Which two? `length = 0` gives `tail = head`, and
`length = k` gives `tail = (head + k) mod k = head`. **Empty and full are the collision, and
they are the only collision.** This is not a bug to code around; `(head, tail)` simply does not
have enough states to represent the queue. Any correct design must add information from
somewhere.

## What data structure or technique provides that?

A **ring buffer** — one fixed array of `k` slots plus index bookkeeping mod `k` — with one of
the two standard ways of adding the missing state:

**(a) Store the occupancy explicitly: `head` and `size`.** `size` ranges over `0 … k`, which is
`k + 1` values, so `(head, size)` represents all `k + 1` window lengths with nothing colliding.
The write position is derived rather than stored:

- next free slot (where `enQueue` writes): `(head + size) % capacity`
- last occupied slot (what `Rear()` reads): `(head + size - 1) % capacity`
- `isEmpty()` is `size == 0`; `isFull()` is `size == capacity`

Both derivations use exactly one `%`, and both operands are non-negative, which is worth
checking rather than assuming. For the write position, `enQueue` only computes it when
`size < capacity`, so `0 <= head + size < 2·capacity` — one modulo brings it into range, and it
can never be negative. For the rear, `Rear()` only computes it when `size >= 1`, so
`head <= head + size - 1 < 2·capacity` — again non-negative, again a single wrap. Neither needs
a defensive `+ capacity`.

**(b) Sacrifice one slot: `head` and `tail` over a buffer of `k + 1` slots.** Now the tail has
`k + 1` possible values for a fixed head while the length still ranges over `0 … k`, so the
counting works out exactly. The cost is one wasted slot, and the definitions become:

- empty: `head == tail`
- full: `(tail + 1) % (k + 1) == head` — i.e. the tail is one step behind the head, so advancing
  it would make the queue look empty
- `Rear()` reads `(tail - 1 + (k + 1)) % (k + 1)`

This is design (a)'s equal in time and one slot worse in space, and it is the right choice in
exactly one situation — concurrency — for a reason that has nothing to do with complexity. See
sections 20 and 21.

A third option exists and is worth knowing: keep `head`/`tail` over `k` slots and add a single
**boolean `is_full` flag**, since the ambiguity is one bit wide. It works, it wastes no slot, and
it is fiddlier than both alternatives because the flag must be updated on every enqueue *and*
every dequeue. Mention it, do not write it.

## What complexity does that remove?

- **`deQueue` goes from O(k) worst case to O(1) worst case.** Nothing is copied; one integer
  advances.
- **A fill-then-drain cycle goes from Θ(k²) element moves to Θ(k)** — each slot written once,
  read once.
- **`enQueue` goes from amortised O(1) to worst-case O(1).** No reallocation exists, so there is
  no rare expensive operation hiding inside the average. For a bounded queue in a latency-
  sensitive setting this is the whole point.
- **Allocation goes from "sometimes, unpredictably" to "once, at construction."**

Space is unchanged at Θ(k) — you must be able to hold `k` values — but the shape changes from a
growable list with slack to exactly `k` slots plus two integers. The `size`-counter design uses
the theoretical minimum buffer; the sacrificial-slot design gives up one slot in exchange for
never needing a counter that both ends of the queue would have to write.

---

# 7. Optimal Approach

## Core Idea

One fixed array of `capacity` slots, plus two integers:

- `head` — the physical index of the front element. Meaningful only when the queue is non-empty;
  when `size == 0` its value is arbitrary and must not be read.
- `size` — how many slots are currently occupied, always in `0 … capacity`.

The occupied slots are `head, head+1, …, head+size-1`, every index taken mod `capacity`. Nothing
else is stored, and no element is ever moved after it is written:

- `enQueue` computes the next free slot `(head + size) % capacity`, writes there, and increments
  `size`. `head` does not move.
- `deQueue` advances `head` to `(head + 1) % capacity` and decrements `size`. Nothing is erased —
  the stale value is simply outside the window now, and the next pass will overwrite it.
- `Front` reads `buffer[head]`; `Rear` reads `buffer[(head + size - 1) % capacity]`.
- `isEmpty` / `isFull` compare `size` against `0` / `capacity`.

## Why This Works

The pair `(head, size)` is a faithful encoding of the queue: `size` says how many elements there
are and `head` says where the first one sits, and those two facts determine the entire contents,
in order, via the ring formula. Because `size` is stored rather than inferred, empty and full are
distinguished by *different numbers* rather than by different index positions, so the collision
identified in section 6 cannot arise. Every operation updates `head` and `size` in a way that
keeps the encoding accurate, and the guard clauses ensure no operation is performed when it would
push `size` outside `0 … capacity`.

## Invariant

**Before and after every public method call:**

1. `0 <= size <= capacity`.
2. `0 <= head < capacity`.
3. The queue's contents, front to back, are exactly
   `buffer[(head + i) % capacity]` for `i = 0, 1, …, size - 1`, in that order.
4. Slots outside that window hold arbitrary garbage — previously dequeued values, or the `0`s
   from initialisation — and are never read. **In particular, occupancy is never inferable from a
   slot's contents**, because `0` is a legal stored value.
5. When `size == 0`, `head` is still a valid index by (2), but property (3) refers to no slots,
   so `head`'s specific value is unobservable.

Property (5) is what makes `deQueue` safe to implement as "advance head, decrement size" without
any special case for emptying the queue: leaving `head` pointing at a slot that is now garbage is
fine, because the next `enQueue` will compute its write position as `(head + 0) % capacity`,
which is exactly that slot.

---

# 8. Step-by-Step Optimal Algorithm

**Constructor `__init__(k)`**

1. `self.buffer = [0] * k` — allocate exactly `k` slots, once. The `0`s are placeholders with no
   meaning.
2. `self.capacity = k`.
3. `self.head = 0`, `self.size = 0`.

**`enQueue(value)`**

4. If `size == capacity`, return `False` without touching anything.
5. Compute `tail = (head + size) % capacity` — the first free slot after the current window.
6. `buffer[tail] = value`.
7. `size += 1`. **Do not move `head`.**
8. Return `True`.

**`deQueue()`**

9. If `size == 0`, return `False` without touching anything.
10. `head = (head + 1) % capacity`.
11. `size -= 1`. Do not clear the vacated slot — there is no need, and clearing it would tempt
    you into inferring occupancy from contents later.
12. Return `True`.

**`Front()`**

13. If `size == 0`, return `-1`.
14. Return `buffer[head]`.

**`Rear()`**

15. If `size == 0`, return `-1`.
16. Return `buffer[(head + size - 1) % capacity]`. Both the `- 1` and the `%` are load-bearing —
    see section 16.

**`isEmpty()` / `isFull()`**

17. Return `size == 0` and `size == capacity` respectively.

The two things to get exactly right are step 5 (`head + size`, not `head + size - 1`, and not
`tail + 1` from a stored tail you do not have) and step 16, where dropping the `- 1` silently
returns the next *free* slot and dropping the `%` raises `IndexError` the first time the window
wraps.

---

# 9. Optimal Python Solution

```python
class MyCircularQueue:
    def __init__(self, k: int):
        self.buffer = [0] * k
        self.capacity = k
        self.head = 0  # index of the front element; meaningless while size == 0
        self.size = 0  # how many slots are currently occupied

    def enQueue(self, value: int) -> bool:
        if self.size == self.capacity:
            return False
        tail = (self.head + self.size) % self.capacity
        self.buffer[tail] = value
        self.size += 1
        return True

    def deQueue(self) -> bool:
        if self.size == 0:
            return False
        self.head = (self.head + 1) % self.capacity
        self.size -= 1
        return True

    def Front(self) -> int:
        if self.size == 0:
            return -1
        return self.buffer[self.head]

    def Rear(self) -> int:
        if self.size == 0:
            return -1
        return self.buffer[(self.head + self.size - 1) % self.capacity]

    def isEmpty(self) -> bool:
        return self.size == 0

    def isFull(self) -> bool:
        return self.size == self.capacity
```

---

# 10. Optimal Complexity

## Time Complexity

**O(1) worst case for every operation**, and the "worst case" qualifier is earned rather than
assumed.

Each method body is straight-line code: at most one comparison, one addition, one modulo, one
array index, and one integer update. There are no loops anywhere in the class, no recursion, no
allocation after `__init__`, and therefore nothing that can be amortised — the cost of an
operation does not depend on `size`, on `capacity`, or on the history of calls. This is strictly
stronger than the naive design's *amortised* O(1) enqueue, where an individual `append` can
trigger a reallocation that copies the whole list.

The constructor is **O(k)**: `[0] * k` allocates and fills `k` slots. That is unavoidable — you
cannot have `k` slots without touching `k` slots — and it happens exactly once.

Across `m` operations on a queue of capacity `k`, total work is Θ(k + m), versus the naive
design's Θ(k + m·k) worst case.

## Space Complexity

**Θ(k)** total: exactly `k` array slots plus three integers (`capacity`, `head`, `size`). No
per-operation allocation, no slack, no growth.

This is the information-theoretic minimum for a queue that must be able to hold `k` values — you
need `k` slots, and the two integers are O(1) overhead. The sacrificial-slot design in section 21
uses `k + 1` slots for the same guarantees, so the counter version is strictly better on space,
by exactly one slot.

---

# 11. Why Is This Optimal?

**Time: yes, and the lower bound is immediate.** Every operation must at minimum inspect or
update O(1) words of state — you cannot enqueue without writing the value somewhere — so Ω(1)
per operation is the floor, and we achieve O(1) worst case. There is no room left: no operation
touches more than a constant number of memory words.

**Space: yes, to within a constant.** A structure that can hold `k` values of the given range
must have Ω(k) storage, and we use exactly `k` slots plus three integers. Among the standard ring
designs this one is the minimum: the sacrificial-slot variant needs `k + 1` slots, and a
linked-list implementation needs `k` nodes with a pointer each, roughly doubling memory and
scattering it across the heap instead of keeping it in one cache-friendly block.

**Where the tradeoffs actually are**, since neither complexity is contestable:

- **Against the sacrificial-slot design:** we win one slot; it wins in a single-producer /
  single-consumer concurrent setting, because `head` is then written only by the consumer and
  `tail` only by the producer, whereas our `size` is written by *both* and would need
  synchronisation. That is a real engineering reason, not a complexity one, and it is why both
  designs survive in practice.
- **Against a linked list:** ours has better locality and no allocation; a list handles unbounded
  capacity, which we deliberately do not.
- **The `%` operator** costs an integer division on most hardware. If `capacity` is rounded up to
  a power of two, `x % capacity` becomes `x & (capacity - 1)`, which is one instruction. That is
  a constant-factor optimisation only, and it changes the semantics (capacity is no longer
  exactly `k`), so it belongs in the follow-up discussion rather than in the submitted answer.

---

# 12. Correctness Reasoning

Write the abstract queue as a sequence `Q = [q₀, …, q_{s-1}]`, front first. The **abstraction
function** maps the concrete state to it:

> `Q = [ buffer[(head + i) % capacity]  for i in 0 … size-1 ]`, and `s = size`.

We show each method preserves the section-7 invariant and implements the intended abstract
operation. Assume the invariant holds on entry.

**`enQueue(value)`.** If `size == capacity` the method returns `False` and changes nothing, so
the invariant survives trivially; and abstractly, the queue was full, so rejecting is correct.
Otherwise `size < capacity`, so `0 <= head + size < 2·capacity` and
`tail = (head + size) % capacity` is a valid index — the single modulo suffices because the
argument is less than twice the modulus. Is that slot free? The occupied indices are
`(head + i) % capacity` for `i < size`. If `tail` equalled one of them we would have
`head + size ≡ head + i (mod capacity)` with `0 <= i < size <= capacity - 1`, hence
`size ≡ i (mod capacity)` with both `size` and `i` in `[0, capacity)`, forcing `size == i` —
contradicting `i < size`. So `tail` is outside the window and the write destroys nothing. After
`size += 1` the window is `head … head + size` and `buffer[tail]` is its new last element, so the
abstract queue has gained `value` at the back. Invariant clauses (1)–(3) hold; `head` is
untouched so (2) holds.

**`deQueue()`.** Empty is rejected, correctly. Otherwise `head` advances by one mod `capacity`,
which keeps clause (2), and `size` decreases by one, keeping clause (1). The new window is
`head+1 … head+size-1`, i.e. the old window minus its first element — exactly FIFO removal. The
old front slot is now outside the window; by clause (4) nobody may read it, so leaving the stale
value there is harmless, and a future `enQueue` will overwrite it when the window grows back
round to it.

**`Front()`.** Guarded on `size == 0`, so `head` is only read when clause (3) makes it
meaningful; it returns `buffer[(head + 0) % capacity] = q₀`.

**`Rear()`.** Guarded likewise. With `1 <= size <= capacity` we have
`head <= head + size - 1 <= head + capacity - 1 < 2·capacity`, so the expression is non-negative
and one modulo is enough — no `+ capacity` correction is needed. The index it produces is the
`i = size - 1` member of the window, which is `q_{s-1}`, the back element.

**`isEmpty()` / `isFull()`.** By clause (1), `size` faithfully counts the elements, so the two
comparisons are exactly the abstract predicates. **No two distinct abstract states share a
concrete representation**: `(head, size)` determines the contents by clause (3), and empty
(`size = 0`) and full (`size = capacity`) differ in `size` whatever `head` is. This is the
precise sense in which storing the count dissolves the ambiguity of section 6.

**Wrap-around is not a special case.** Nothing in the argument above assumed the window fits
without crossing index 0; every index expression carries its own `% capacity`, so the split
window and the contiguous window are handled by identical code. The only thing to verify is that
each expression needs exactly one wrap, which is what the two range checks above establish.

**Termination.** Every method is straight-line code with no loops.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum capacity `k = 1` | `q = MyCircularQueue(1)`; `enQueue(7)` | `isFull` written as `size == capacity - 1`; or `%1` arithmetic assumed degenerate | `size` becomes 1 == `capacity`, so `isFull()` is `True`; `head` stays 0 because every index mod 1 is 0; `Front() == Rear() == 7` |
| Empty vs full with `head == tail` | fill to capacity, then compare against a fresh queue | A `head`/`tail`-only design reports the same state for both — the core ambiguity | `size` is `capacity` in one case and `0` in the other; the two are never conflated |
| Operating on an empty queue | `deQueue()`, `Front()`, `Rear()` on a new queue | `IndexError` from reading `buffer[head]`, or returning the placeholder `0` instead of `-1` | Each method's first line is a `size == 0` guard that returns `False` / `-1` without touching the buffer |
| Enqueue on a full queue | 4th `enQueue` at `k = 3` | Overwriting the oldest element (the *other* ring-buffer policy) or letting `size` exceed `capacity` | The `size == capacity` guard returns `False` and leaves both `head` and `size` unchanged |
| Storing the value `0` | `enQueue(0)` into a fresh queue | Treating a `0` slot as empty, since `[0] * k` initialises with zeros | Occupancy lives entirely in `size`; the buffer's contents are never inspected to decide emptiness |
| Rear element sitting at physical index 0 after a wrap | `k = 3`: enqueue 1,2,3; dequeue; enqueue 4 → `head = 1`, `size = 3` | Dropping the `- 1` gives `(1+3)%3 = 1`, which is the **front** element, so `Rear()` returns 2; dropping the `%` indexes `buffer[3]` → `IndexError` | `(head + size - 1) % capacity = (1+3-1)%3 = 0` → `Rear() == 4` |
| Head travelling all the way round, repeatedly | fill and drain a `k = 3` queue four times | An index that grows without wrapping (`head += 1` with no `%`) eventually runs off the array | Both `head` and the derived tail carry `% capacity`, so all indices stay in `[0, capacity)` forever |
| Alternating single enqueue/dequeue | 50 × (`enQueue(v)`, `deQueue()`) | A design that only wraps on full queues never exercises the wrap; a stale `head` left un-advanced quietly corrupts `Front` | `head` advances on each dequeue and the derived tail follows it, so the pair circles the ring together with `size` pinned at 0 or 1 |

---

# 14. Dry Run the Optimal Solution

The official example: `k = 3`, then
`enQueue(1)`, `enQueue(2)`, `enQueue(3)`, `enQueue(4)`, `Rear()`, `isFull()`, `deQueue()`,
`enQueue(4)`, `Rear()`.

It is a well-chosen sequence — the final `enQueue`/`Rear()` pair is precisely the wrap-around
case, so it exercises both modular formulas.

| # | call | guard | derived index | buffer after | head | size | returns |
| - | ---- | ----- | ------------- | ------------ | ---: | ---: | ------- |
| 0 | `MyCircularQueue(3)` | — | — | `[0, 0, 0]` | 0 | 0 | — |
| 1 | `enQueue(1)` | `0 != 3`, ok | tail `= (0+0)%3 = 0` | `[1, 0, 0]` | 0 | 1 | `True` |
| 2 | `enQueue(2)` | `1 != 3`, ok | tail `= (0+1)%3 = 1` | `[1, 2, 0]` | 0 | 2 | `True` |
| 3 | `enQueue(3)` | `2 != 3`, ok | tail `= (0+2)%3 = 2` | `[1, 2, 3]` | 0 | 3 | `True` |
| 4 | `enQueue(4)` | `3 == 3` → reject | — | `[1, 2, 3]` | 0 | 3 | `False` |
| 5 | `Rear()` | `size != 0`, ok | `(0+3-1)%3 = 2` | `[1, 2, 3]` | 0 | 3 | `3` |
| 6 | `isFull()` | — | — | `[1, 2, 3]` | 0 | 3 | `True` |
| 7 | `deQueue()` | `size != 0`, ok | head `→ (0+1)%3 = 1` | `[1, 2, 3]` | 1 | 2 | `True` |
| 8 | `enQueue(4)` | `2 != 3`, ok | tail `= (1+2)%3 = 0` | `[4, 2, 3]` | 1 | 3 | `True` |
| 9 | `Rear()` | `size != 0`, ok | `(1+3-1)%3 = 0` | `[4, 2, 3]` | 1 | 3 | `4` |

Output: `[null, true, true, true, false, 3, true, true, true, 4]` — matching the expected array.

Two moments worth dwelling on:

- **Step 7.** The `1` at physical index 0 was *not* erased. It sits there as garbage, outside the
  window `[head=1, head+size=3)`, until step 8 overwrites it. Any code that decided emptiness by
  looking at slot contents would be wrong here.
- **Steps 8 and 9.** The window is now `head=1, size=3`, so it wraps: logical order is
  `buffer[1]=2, buffer[2]=3, buffer[0]=4`. The array printed raw is `[4, 2, 3]`, which looks
  scrambled and is completely correct. `Rear()` computes `(1 + 3 - 1) % 3 = 0` and reads `4`.
  This is the step that separates the correct formula from the two near-misses: dropping the
  `- 1` gives `(1 + 3) % 3 = 1`, i.e. `buffer[1] = 2`, which is the *front* element rather than
  the back one; and dropping the `%` gives `buffer[3]`, an `IndexError`. Step 5, where the window
  did not wrap, would have let both of them pass unnoticed.

---

# 15. How I Would Explain This While Coding

> "Bounded FIFO over a fixed array. The naive version is a list where dequeue is `pop(0)`, but
> that memmoves everything left on every dequeue, which is O(k) per call and is exactly the
> copying the problem says a circular queue is meant to avoid. So the front shouldn't be pinned
> to index 0 — I'll store where it is instead.
> That gives me a window in a ring, and now I have to decide how to represent that window. The
> obvious choice is head and tail indices, and it doesn't work: empty puts tail on head, and
> completely full wraps tail all the way round back onto head too. There are k+1 occupancy levels
> and only k tail positions per head, so something has to collide, and that's the pair that does.
> So I'll store head and size instead. Size ranges from 0 to k inclusive — k+1 values — so
> nothing collides, and isEmpty and isFull become one comparison each.
> Everything else I derive. The next free slot is (head + size) mod capacity, and the last
> occupied slot is (head + size − 1) mod capacity. Both halves of that second expression matter:
> without the minus one I'd be returning the next free slot instead of the last used one, and
> without the mod I'd index off the end of the array the first time the window wraps. And I'll
> pick a test where the window actually does wrap, because if it doesn't, both mistakes pass.
> Enqueue: bail if size equals capacity, write at the derived tail, bump size — head never moves.
> Dequeue: bail if size is zero, advance head mod capacity, drop size. I deliberately don't
> clear the vacated slot; it's outside the window, and I never look at slot contents to decide
> occupancy — which matters because zero is a legal value and the buffer starts full of zeros.
> Front and Rear both guard on empty and return −1, which is safe as a sentinel only because
> values are constrained to 0 through 1000. If they could be negative, I'd want None or an
> exception, and I'd flag that.
> Every method is straight-line — no loops, no allocation after the constructor — so it's
> worst-case O(1) per operation, not amortised, and Θ(k) space."

---

# 16. How I Should Code It in an Interview

1. **Write `__init__` completely first**, and say what each field means as you type it: the
   buffer is `k` slots of placeholder, `head` is a physical index, `size` is a count. Getting the
   state right makes the six methods almost transcription.
2. **Copy the method names exactly.** LeetCode uses `enQueue`, `deQueue`, `Front`, `Rear`,
   `isEmpty`, `isFull` — mixed capitalisation, capital `Q` in the middle of two of them, capital
   first letter on two others. A typo here is a runtime `AttributeError` on the driver, not a
   wrong answer, and it wastes minutes.
3. **Guard first, act second, in every mutator.** `enQueue` starts with the full check; `deQueue`
   starts with the empty check. Both return `False` *before* touching any state, so a rejected
   operation is genuinely a no-op.
4. **Derive the tail, do not store it.** With `size` stored, a separate `tail` field is redundant
   state that can drift out of sync with `size` — two sources of truth for one fact. One line,
   `tail = (self.head + self.size) % self.capacity`, recomputed where needed.
5. **Guard `Front` and `Rear` on `size == 0` before indexing.** Without the guard, a fresh queue
   returns `buffer[0]`, which is `0` — a plausible-looking wrong answer rather than a crash,
   which is worse.
6. Write `isEmpty` and `isFull` last; they are one line each and will be right if `size` is right.

Order-of-operations traps that actually bite here:

> **The rear index is `(head + size - 1) % capacity`, and both pieces are load-bearing.** Drop
> the `- 1` and you return `buffer[(head + size) % capacity]` — the next *free* slot, which on a
> full queue is the front element, so `Rear()` quietly returns the same thing as `Front()`. Drop
> the `%` and `buffer[head + size - 1]` raises `IndexError` the first time the window wraps past
> the end. Neither mistake shows up until the queue has actually wrapped, which is why the
> `k = 1` and `k = 2` tests matter more than the big ones.
>
> A related trap that is *not* a bug in Python but is one everywhere else: writing
> `(head + size) % capacity - 1`. When the modulo yields 0 that expression is `-1`, and Python's
> negative indexing maps it to the last slot — which happens to be exactly the right answer, so
> the version is silently equivalent here. In C, C++, Java or Go the same expression is an
> out-of-bounds read. Prefer the form that is correct in every language, and if you write the
> other one, know that you are relying on a Python-specific rescue.

> **Increment `size` after the write, not before.** If you bump `size` first and then compute the
> tail from it, you write one slot too far — clobbering a live element when the queue is nearly
> full. Compute the index, write, then update the count.

> **`enQueue` must not move `head`, and `deQueue` must not touch the buffer.** They are duals and
> it is easy to blur them under pressure. Enqueue writes data and grows the window at the back;
> dequeue moves the window's front and writes no data at all.

> **Do not "clean up" by clearing the dequeued slot** to some sentinel. It is dead code at best,
> and at worst it encourages the idea that occupancy can be read off the buffer — which is false
> the moment someone enqueues `0`.

> **Do not use `collections.deque`.** The problem forbids built-in queue structures, and using
> one answers nothing. A plain `list` as a fixed-size array is fine and is what a C array would
> be.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
k = 3
enQueue(1), enQueue(2), enQueue(3), enQueue(4), Rear(), isFull(), deQueue(), enQueue(4), Rear()
Expected: [true, true, true, false, 3, true, true, true, 4]
The official sequence. Its last two calls are the wrap-around case: the tail lands on physical
index 0, so this catches a `Rear()` written without the `- 1` (returns 2, the front element),
a `Rear()` written without the `%` (IndexError), and a missing modulo on the write index.
```

```text
k = 1
isEmpty(), enQueue(7), isFull(), Front(), Rear(), enQueue(8), deQueue(), isEmpty(), enQueue(9)
Expected: [true, true, true, 7, 7, false, true, true, true]
Minimum capacity. Catches `isFull` written as `size == capacity - 1`, and catches any assumption
that Front and Rear are distinct slots. Every index is 0 here, so wrong modulo arithmetic hides.
```

```text
k = 2
deQueue(), Front(), Rear(), isEmpty(), isFull()  -- all on a brand-new queue
Expected: [false, -1, -1, true, false]
Underflow on every read path. Catches an unguarded `buffer[head]`, which returns the placeholder
0 instead of -1 and looks like a legitimate answer.
```

```text
k = 2
enQueue(0), isEmpty(), Front(), Rear()
Expected: [true, false, 0, 0]
Storing the value zero into a zero-initialised buffer. Catches any attempt to infer emptiness
from slot contents rather than from `size`.
```

```text
k = 3
Fill 1,2,3 then drain, four times over, checking Front and Rear each cycle
Expected: Front/Rear correct in every cycle; isEmpty true after each drain
Drives `head` all the way around the ring several times. Catches an index that increments without
a modulo, which survives one cycle and then walks off the array.
```

```text
k = 4
Repeat 50 times: enQueue(v), assert Front() == Rear() == v, deQueue(), assert isEmpty()
Expected: passes every iteration
Keeps size pinned at 0 or 1 while head circles. Catches a dequeue that decrements size without
advancing head (Front then returns a stale value on the next round).
```

---

# 18. Common Interview Mistakes

- **Using `head` and `tail` with no third piece of state**, and then discovering mid-interview
  that empty and full are indistinguishable. This is *the* mistake this problem is built to
  provoke. Predict it out loud before you code.
- **Deciding emptiness from the buffer's contents** — checking for `0`, or for `None`, in the
  slots. `0` is a legal value under the constraints, and any sentinel you pick is one more thing
  to keep consistent. Occupancy belongs in `size`.
- **Getting the rear index wrong in one of the two ways that survive a non-wrapping test.**
  `buffer[(head + size) % capacity]` (no `- 1`) returns the next free slot, which on a full queue
  is the front element — so `Rear()` agrees with `Front()` and nothing looks obviously broken.
  `buffer[head + size - 1]` (no `%`) works until the window wraps and then raises `IndexError`.
  Both pass a test that never wraps, which is most hand-written tests.
- **Forgetting `+ capacity` when subtracting, in a language that is not Python.** Python's `%`
  always returns a non-negative result for a positive modulus, so `(tail - 1) % capacity` is fine
  here — but in C, C++, Java or Go it yields `-1` when `tail == 0`. If you write the
  sacrificial-slot variant, or you are interviewing in one of those languages, write
  `(tail - 1 + capacity) % capacity` and say why.
- **Bumping `size` before computing the write index**, which writes one slot past the intended
  one and corrupts the front element when the queue is nearly full.
- **Raising an exception instead of returning `False`/`-1`.** The bounded-ness is part of the
  contract, not an error.
- **Overwriting the oldest element when full.** That is the *ring-buffer-as-circular-log* policy
  (used for audio, telemetry, `dmesg`) and it is a perfectly good design — just not this API's.
  Naming both policies is a plus; silently implementing the wrong one is not.
- **Reaching for `collections.deque`**, which the problem forbids, or for a linked list, which
  works but costs `k` allocations and a pointer per element for no benefit at fixed capacity.
- **Shifting elements on dequeue** (`pop(0)` or a manual loop) and describing it as O(1). It is
  O(k), and it discards the one property the problem is named after.
- **Skipping the ambiguity discussion entirely** because the `size` counter made it a non-issue.
  The counter is the *answer* to a question the interviewer wants to hear you ask. Say why the
  counter is there, not just that it is.

---

# 19. Pattern Recognition

## Main Pattern

**Ring buffer (circular array): a fixed-length array, a base index, and all arithmetic mod the
length, with occupancy tracked explicitly so that the empty and full states are distinguishable.**

## What clues should make me think of it?

- **Capacity is fixed and known at construction**, and the problem says so up front. Bounded
  means array; unbounded means list or growable structure.
- **Insert at one end, remove from the other**, and both must be O(1). That is a queue, and the
  only way to get O(1) at *both* ends of an array is to let both ends move.
- **The problem forbids or discourages allocation**, or emphasises reusing freed space, or
  mentions worst-case (not amortised) latency. Ring buffers are what you use in interrupt
  handlers, audio callbacks, lock-free SPSC channels and network rings, for exactly this reason.
- **Both an `isEmpty` and an `isFull` operation appear in the API.** In a bounded circular
  structure that pairing is a signal that distinguishing the two is the design's crux.
- More generally: any time indices should "wrap", from a rotated array to a sliding window over a
  fixed buffer to a round-robin scheduler, `%` on a fixed-length array is the primitive.

## When should I NOT use this pattern?

- **When capacity is unbounded.** A ring must either reject or overwrite when full. If neither is
  acceptable you need a growable structure — and if you grow a ring, growth is O(k) because the
  window must be re-linearised into the new buffer.
- **When you need to remove from the middle in O(1).** A ring only supports removal at its ends;
  arbitrary removal would leave a hole and destroy the contiguity the index arithmetic depends
  on. *LRU Cache* (problem 11) is exactly this case, and it is why the answer there is a hash map
  plus a doubly linked list rather than an array.
- **When ordering is by priority rather than arrival.** That is a heap.
- **When elements are variable-sized** (byte streams of mixed-length records). The slot model
  assumes fixed-size cells; variable-length ring buffers exist but need a length prefix per
  record and are much fiddlier.
- **When you need random access by value or by key.** A ring gives you position, not lookup.

## Related pattern

**Two indices bounding a live region of an array** is the family. *Sliding Window Maximum*
(problem 38) keeps a monotonic deque, which is a queue that also pops from the back — implement
it over a ring and you have a circular deque, which is the natural follow-up to this problem. In
the other direction, *LRU Cache* (problem 11) is the case where the ring is not enough, and the
comparison is worth having ready: both are O(1)-per-operation bounded containers, but LRU needs
middle removal, so it pays for pointers where the ring pays for nothing. The deepest relative is
the **SPSC lock-free queue**, which is this exact data structure with the `size` counter
deliberately removed — see section 20.

---

# 20. Interview Follow-Ups

**"Make it grow when it fills up instead of rejecting."**
Allocate a new buffer of `2 * capacity` and copy the elements **in logical order** — that is, walk
`i` from 0 to `size - 1` copying `old[(head + i) % capacity]` into `new[i]` — then set `head = 0`
and `capacity *= 2`. The re-linearisation is the whole trick: a straight `memcpy` of the old array
would preserve the physical layout and lose the window's meaning. Cost is O(k) per growth,
amortised O(1) per enqueue by the usual doubling argument. Note this deliberately gives up the
worst-case O(1) guarantee, which is the reason real-time systems refuse to grow.

**"Now support `insertFront` and `deleteLast` too."**
That is *Design Circular Deque*, and it is a small delta: `insertFront` writes at
`(head - 1 + capacity) % capacity` and then moves `head` there; `deleteLast` just decrements
`size`. Two things to be careful about: the `+ capacity` is now genuinely required in most
languages because `head - 1` can go negative, and the `size` counter pays off again because both
ends now move, making a `head`/`tail`-only scheme even more error-prone.

**"Make it safe for one producer thread and one consumer thread, without locks."**
This is where the sacrificial-slot design earns its keep, and it is the best answer to "why does
anyone use the version that wastes a slot". With `head` and `size`, the producer must increment
`size` and the consumer must decrement it — a single variable written by both threads, which
needs an atomic read-modify-write or a lock. With `head` and `tail` over `k + 1` slots, the
producer writes only `tail` and reads `head`, and the consumer writes only `head` and reads
`tail`. Each variable has exactly one writer, so with appropriate acquire/release ordering the
whole queue is lock-free and wait-free. The wasted slot buys away the shared counter. That is a
genuine engineering tradeoff, not a complexity one, and it is worth being able to state.

**"Can you avoid the modulo?"**
Yes, if you round the capacity up to a power of two: `x % capacity` becomes `x & (capacity - 1)`,
turning an integer division into a single AND. Alternatively, keep the branch version —
`idx += 1; if idx == capacity: idx = 0` — which is often faster than `%` and works for any
capacity. Both are constant-factor changes. The power-of-two trick changes the observable
capacity, so it needs the caller's agreement.

**"What if values could be negative, so `-1` is a legal payload?"**
The API is then ambiguous and must change: return `Optional[int]` / `None`, raise on empty, or
split into `is_empty()` plus an unchecked `front()`. Worth flagging as a design smell in the
given API rather than working around it.

**"How would you test this?"**
Model-based testing: implement a trivially-correct reference (a Python list with `pop(0)`), then
drive both through thousands of random operation sequences with a small `k`, asserting the return
values agree at every single step. Small `k` is deliberate — `k = 1` and `k = 2` force wrap-around
constantly, so bugs surface within a handful of operations instead of needing a lucky sequence.

**"Why not just use a linked list?"**
It works and is O(1) per operation, and LeetCode lists it as an accepted approach. But it
allocates a node per enqueue, stores a pointer per element, scatters the data across the heap, and
gives up cache locality — all to gain unbounded capacity that the problem explicitly does not
want. The array version is strictly better here.

---

# 21. Alternative Optimal Approach

**The sacrificial-slot design: `head` and `tail` over `k + 1` physical slots.**

Instead of storing the count, deliberately keep one slot permanently empty so that "tail one step
behind head" is unambiguously *full* and "tail equals head" is unambiguously *empty*.

```python
class MyCircularQueue:
    def __init__(self, k: int):
        self.capacity = k + 1  # one slot is deliberately never used
        self.buffer = [0] * self.capacity
        self.head = 0  # index of the front element
        self.tail = 0  # index one past the last element

    def enQueue(self, value: int) -> bool:
        if (self.tail + 1) % self.capacity == self.head:
            return False
        self.buffer[self.tail] = value
        self.tail = (self.tail + 1) % self.capacity
        return True

    def deQueue(self) -> bool:
        if self.head == self.tail:
            return False
        self.head = (self.head + 1) % self.capacity
        return True

    def Front(self) -> int:
        if self.head == self.tail:
            return -1
        return self.buffer[self.head]

    def Rear(self) -> int:
        if self.head == self.tail:
            return -1
        return self.buffer[(self.tail - 1) % self.capacity]

    def isEmpty(self) -> bool:
        return self.head == self.tail

    def isFull(self) -> bool:
        return (self.tail + 1) % self.capacity == self.head
```

- Time: **O(1) worst case** per operation — identical to the primary solution, same straight-line
  shape.
- Space: **Θ(k)**, but concretely `k + 1` slots. One slot is wasted, forever, by design.

Why the arithmetic works out: with `k + 1` physical slots, the tail has `k + 1` possible positions
for a fixed head while the length still ranges over `0 … k` — exactly `k + 1` values — so the
mapping is a bijection and nothing collides. The wasted slot is precisely the extra state the
counter was providing.

**The one line to be careful about** is `(self.tail - 1) % self.capacity` in `Rear()`. When
`tail == 0`, that argument is `-1`, and Python's `%` returns `capacity - 1`, which is the answer we
want. **In C, C++, Java or Go the same expression returns `-1`** and either crashes or silently
reads out of bounds. Written portably it is `(tail - 1 + capacity) % capacity`. This is the single
most common bug in the sacrificial-slot version, and it is invisible in Python — which makes it
worth saying out loud rather than relying on.

**Which to present as your primary answer:** the `size` counter. It uses one fewer slot, `Front`,
`Rear`, `isEmpty` and `isFull` all read directly off stored state instead of being derived from a
comparison, and it generalises cleanly when both ends start moving (the deque follow-up). The
sacrificial-slot version is the one to reach for in a single-producer / single-consumer concurrent
setting, where the shared `size` counter would be the contention point — see section 20. Knowing
*why* both designs exist, rather than which is "the" answer, is the point of the question.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Ring buffer — fixed array + `head` index + `size` count, all indices mod `capacity`
**Brute Force:** Python list, `append` to add, `pop(0)` to remove
**Brute Time:** O(1) enqueue amortised but **O(k) dequeue**; Θ(k²) element moves per fill/drain
cycle — passes these constraints, but does the exact copying the problem exists to avoid
**Bottleneck:** Every dequeue relocates the whole payload solely to keep the front pinned at
physical index 0
**Key Insight:** Unpin the front — store *where* it is. Then `(head, tail)` alone is not enough:
`k+1` occupancy levels vs `k` tail positions per head, so empty and full must collide. Add the
missing state as an explicit `size` (or waste one slot)
**Optimal Algorithm:** write at `(head + size) % capacity` then `size += 1`; dequeue via
`head = (head + 1) % capacity` then `size -= 1`; `Rear()` reads `(head + size - 1) % capacity`
**Optimal Time:** O(1) **worst case** per op (no loops, no allocation after `__init__`); O(k)
constructor
**Optimal Space:** Θ(k) — exactly `k` slots + 3 integers; the spare-slot variant needs `k + 1`
**Invariant:** `0 <= size <= capacity`, `0 <= head < capacity`, and the contents are
`buffer[(head + i) % capacity]` for `i < size`; slots outside that window are garbage and are
never read
**Main Edge Case:** empty vs full when the indices coincide; plus `enQueue(0)` into a
zero-initialised buffer — occupancy must never be read off the payload
**Main Coding Trap:** `Rear()` is `buffer[(head + size - 1) % capacity]` — drop the `- 1` and you
return the next *free* slot (on a full queue, the front element); drop the `%` and you get
`IndexError` once the window wraps. Both survive any test that never wraps

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py` files,
no notebooks. Searching by title, by the LeetCode slug (`design-circular-queue`), by the
normalised filename (`096_design_circular_queue`) and by the class name `MyCircularQueue` found
nothing to compare against.

If an implementation turns up here later, five checks separate a correct ring from a lookalike:
(a) does `deQueue` advance an index or does it shift elements (`pop(0)`, `del items[0]`, or a
manual loop) — the latter is the naive design wearing the right class name; (b) how is empty
distinguished from full — an explicit `size`, a `k + 1`-slot buffer, or a boolean flag; if it is
none of those, it is wrong, and a fill-to-capacity test will show it; (c) does `Rear()` carry
**both** the `- 1` and the `%` — drive it through a sequence that wraps, since without the `- 1`
it returns the front element and without the `%` it raises; (d) do `Front()` and
`Rear()` guard on empty before indexing, or do they return the placeholder `0` from a fresh
buffer; and (e) does anything infer occupancy from a slot's contents, which breaks the moment
`enQueue(0)` is called. Driving it against a list-based reference for a few thousand random
operations at `k = 1` and `k = 2` exercises all five within seconds.
