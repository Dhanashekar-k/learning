# LRU Cache

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/lru-cache
**Topics:** Hash Table, Linked List, Design, Doubly-Linked List
**Main Pattern:** Hash Map + Doubly-Linked List (O(1) recency-ordered container)
**CSV Position:** 11
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We must build a fixed-size key→value store that automatically throws away the entry nobody
has touched for the longest time. Two operations:

- `get(key)` → the stored value, or `-1` if the key is not in the cache.
- `put(key, value)` → insert a new pair, or overwrite an existing key's value. If inserting a
  **new** key would push the size past `capacity`, first delete the **least recently used** key.

Details that actually change the code:

- **"Used" means both operations.** A successful `get` is a use, and so is a `put` — including
  a `put` that merely overwrites an existing key. Every successful operation moves its key to
  the front of the recency order. Candidates who only refresh on `get` fail the official
  example.
- **`put` on a key that is already present is an update, not an insert.** The size does not
  grow, so nothing may be evicted. Getting this wrong evicts a live entry on every overwrite.
- **A failed `get` is not a use.** There is nothing to promote, and the recency order must come
  out unchanged.
- **`-1` is the miss sentinel** and values are constrained to `0 <= value <= 10^5`, so `-1`
  can never collide with a real stored value. No `None`, no exception.
- Constraints: `1 <= capacity <= 3000`, `0 <= key <= 10^4`, `0 <= value <= 10^5`, and **at most
  `2 * 10^5` total calls** to `get` and `put`. Capacity is never 0, so there is no degenerate
  "cache that stores nothing" case to defend against.
- **The statement itself demands O(1) average time for both operations.** That is not a bonus
  follow-up — it is part of the specification. A correct-but-linear cache is a *wrong answer*
  here, not merely a slow one.

What makes it hard: we are asked to support two completely different access patterns over the
same data. "Give me the value for key K" wants a hash table. "Give me the entry nobody has
touched in the longest time" wants an ordering by time-of-last-use — and that ordering is
rewritten on **every single operation**. No single built-in container gives O(1) on both, so
the answer has to be two structures wired together.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the contract: two methods, a hard size cap, and an eviction *policy*.
2. Pin down what counts as a "use" — this is the one ambiguity that changes the output.
3. Say the required complexity out loud, because it is given and it eliminates the easy design.
4. Walk two or three operations of the official example by hand so the eviction order is
   concrete before any code exists.
5. Name the naive design and where it costs O(n), then optimise from there.

Something you could actually say:

> "So it's a bounded map with an eviction policy. `get` returns the value or −1, `put`
> inserts or overwrites, and when a *new* key would overflow the capacity I drop whichever key
> has gone longest without being touched. Let me confirm one thing: a `get` counts as touching
> the key, right? And a `put` that overwrites an existing key also counts, and doesn't evict
> anything because the size didn't change. Good. With capacity 2: put(1,1), put(2,2), then
> get(1) — that returns 1 and also makes key 1 the most recent, so the next put(3,3) has to
> evict key 2, not key 1. The naive design is a list ordered by recency plus a linear scan,
> which is O(capacity) per call — and the problem explicitly asks for O(1) average, so let me
> start there and then fix both of the linear parts."

---

# 3. Clarifying Questions

- Does a **failed** `get` count as a use? (It should not — there is no entry to promote.)
- Does `put` on an **existing** key refresh its recency, or only change the value? (Standard
  answer: it refreshes. Ask anyway, because the answer changes the eviction sequence.)
- Should `put` ever return the evicted entry, or is eviction silent?
- Do I need a `delete`/`erase` operation, or just these two?
- Does this need to be thread-safe, or is single-threaded fine?
- Is the capacity fixed at construction, or can it be resized later?

Do **not** ask "what does `get` return when the key is missing" or "can capacity be zero" —
the statement answers the first and the constraints answer the second.

**Which constraints decide the algorithm:** the pairing of **`2 * 10^5` calls** with
**`capacity` up to 3000** is what kills the naive design — 2×10⁵ operations each costing up to
3000 element comparisons and shifts is on the order of 6×10⁸ primitive steps, far past what
Python does in a second. The explicit "O(1) average" requirement removes any doubt about the
target. Separately, `key <= 10^4` is small enough that a plain array of size 10001 could serve
as the lookup table instead of a dict — worth mentioning as a constant-factor trick, but the
dict is the answer that generalises and the one to write.

---

# 4. What Should I Notice?

### "Least recently used" is an order that is rewritten on every call

Most ordering problems let you sort once. Here the order changes on every operation, and each
change is a *single element jumping to the front*. That specific motion — pluck one item out of
the middle, re-insert it at one end, leave everything else alone — is exactly what a linked
list does in constant time and exactly what an array cannot do, because an array has to shift
everything after the hole.

### Two different questions over the same data

"What is the value of key K?" is a lookup by identity → hash table. "Which entry is stalest?"
is a lookup by position in an order → sequence. Whenever a design problem asks two structurally
different questions about one dataset with an O(1) bound on both, the answer is almost always
*two structures over the same records*, cross-linked so one can hand you a handle into the
other. Recognising that shape is the point of this problem.

### The word "average" in the complexity requirement

"O(1) **average**" is permission to hash. Hash tables are O(1) expected, not worst case; if the
problem had demanded O(1) worst case we would be looking at a very different (and much more
exotic) design. The word is there to license the dict.

### The eviction victim is always at one fixed end

We never need to search for the victim. If the list is kept in recency order, the stalest entry
is whatever sits at the far end, reachable in O(1) if the list has a tail pointer. So eviction
is not a search problem at all — it is a bookkeeping problem.

### A linked list alone is not enough, and a hash map alone is not enough

A doubly-linked list can splice a node out and re-insert it at the head in O(1) — *but only if
you already hold the node*. Finding the node by key means walking the list: O(n). A dict finds
by key in O(1) — but has no notion of "stalest". Each structure has exactly the strength the
other lacks. That complementarity is the whole design.

### Why the list must be **doubly** linked

To unlink node `X` you must repair its predecessor's `next` pointer. In a singly-linked list
finding that predecessor costs a walk from the head — O(n), which reintroduces the very cost we
are removing. Storing a `prev` pointer makes the splice four pointer writes with no search.
This is why the problem's own tag list says *Doubly-Linked List* and not just *Linked List*.

---

# 5. Brute-Force Approach

There is no "slower algorithm for the same computation" here — this is a design problem, so the
baseline is the naive *design*: keep the entries in a plain Python list ordered by recency and
scan it.

## Intuition

Store `[key, value]` pairs in a list with the least recently used entry at the front and the
most recently used at the back. `get` scans for the key, pops it out, and appends it at the
back. `put` does the same on a hit; on a miss it pops index 0 if the cache is full, then
appends. The policy is implemented directly and obviously — you can read the eviction rule off
the code.

## Algorithm

1. Keep `items`, a list of `[key, value]`, LRU first, MRU last.
2. `get(key)`: scan `items` front to back for the key.
   - Miss → return `-1`, changing nothing.
   - Hit at position `p` → `items.pop(p)`, `items.append(entry)`, return the value.
3. `put(key, value)`: scan for the key.
   - Hit at position `p` → `items.pop(p)`, then `items.append([key, value])`. Size unchanged,
     no eviction.
   - Miss and `len(items) == capacity` → `items.pop(0)` to evict, then append.
   - Miss and there is room → append.

## Python Code

```python
class LRUCacheLinear:
    # On LeetCode this class must be named LRUCache; it is renamed here only so it
    # can sit next to the optimal version in the same file.

    def __init__(self, capacity: int):
        self.capacity = capacity
        self.items = []  # [key, value] pairs, least recently used FIRST

    def _find(self, key: int) -> int:
        for position in range(len(self.items)):
            if self.items[position][0] == key:
                return position
        return -1

    def get(self, key: int) -> int:
        position = self._find(key)
        if position == -1:
            return -1
        entry = self.items.pop(position)   # O(n): shifts everything after it
        self.items.append(entry)           # now the most recently used
        return entry[1]

    def put(self, key: int, value: int) -> None:
        position = self._find(key)
        if position != -1:
            self.items.pop(position)
            self.items.append([key, value])
            return
        if len(self.items) == self.capacity:
            self.items.pop(0)              # evict the least recently used
        self.items.append([key, value])
```

## Time Complexity

Let `c` be the capacity and `m` the number of calls. `_find` compares the key against up to `c`
stored keys, so it is O(c). `list.pop(p)` must move every element after position `p` one slot
left, which is up to `c` element moves, so it is also O(c) — and `pop(0)` is the worst case of
that, always moving all `c - 1` survivors. `append` is amortised O(1). So each call costs
**O(c)** and the whole run costs **O(m · c)**.

With `m = 2 * 10^5` and `c = 3000` that is up to 6×10⁸ primitive steps. Even with `pop` running
as a fast C memmove, the Python-level scan alone is hundreds of millions of comparisons —
seconds to minutes, and a guaranteed TLE.

## Space Complexity

**O(c)** — one two-element list per cached entry, plus the outer list. This part is already
optimal and does not change in the fast version.

## Why This Approach Is Too Slow / Not Ideal

Two *separate* linear costs are hiding in there, and it is worth naming them separately because
they are fixed by two different ideas:

1. **The search.** `_find` walks the list comparing keys one at a time. We are asking "where is
   key K?" and answering it by exhaustive scan, `m` times over.
2. **The physical move.** Even if a genie told us the position instantly, `pop(p)` still has to
   slide every later element down by one to close the gap, and `pop(0)` slides all of them.
   The list is a contiguous array; maintaining order in it means moving memory.

The naive design fails the stated O(1) requirement twice, for two independent reasons. A fix
that only addresses one of them (say, adding a `dict` from key to *list index*) does not work —
the indices are invalidated by every reorder, so you would spend O(c) repairing them.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Every call re-derives information the cache already knows.

- **Locating an entry.** The list has no index over its keys, so each call rebuilds, by brute
  scan, the answer to "which slot holds K?" — an answer that only changes when we ourselves
  move things. We are recomputing a mapping we could simply have maintained.
- **Maintaining the order.** Promoting one entry to "most recent" is conceptually a change to
  *one* item, but in an array it touches up to `c` items because contiguity forces the shift.
  We pay a cost proportional to the number of entries that did **not** change.
- **Eviction.** `pop(0)` is the pathological case of the same shift: we delete one entry and
  pay for all the others.

Note the asymmetry: the *logical* work per operation is tiny — one lookup, one reordering of a
single element, occasionally one deletion. The *physical* work is O(c). That gap is the entire
problem.

## What information do I wish I had?

Three wishes, and it is worth stating them separately because each one names a different
structure:

> **Wish 1.** "Given a key, I want to jump straight to its entry in O(1), without scanning."

> **Wish 2.** "Given that entry, I want to move it to the front of the recency order in O(1),
> without touching any other entry."

> **Wish 3.** "I want the stalest entry handed to me in O(1), without scanning for it."

Wish 1 is plainly a hash table. But notice what the map must store. If it maps
`key -> index into a list`, then wish 2 destroys it: moving one entry to the front renumbers
every entry it passed, so we would have to repair up to `c` dictionary values on every call —
we would have swapped an O(c) scan for an O(c) fix-up and gained nothing. So the map must store
a **handle that survives reordering**. An array index is a *positional* handle and it does not
survive. An object reference is an *identity* handle and it does.

That single observation is the crux of the problem: **store references to nodes, not positions
in an array.**

## What data structure or technique provides that?

- **Wish 2 → a doubly-linked list.** In a linked list, "order" is expressed by pointers rather
  than by memory adjacency, so moving one node is a constant number of pointer writes and no
  other node's identity changes. Doubly linked, specifically, because unlinking a node requires
  its predecessor and only a `prev` pointer gives you that without a walk.

- **Wish 1 → a dict from `key` to the node object.** Node references stay valid no matter how
  often the list is re-spliced, so the dict never needs bulk repair. It changes only when a key
  is genuinely added or removed.

- **Wish 3 → keep the list sorted by recency, MRU at the head, and read the victim off the
  tail.** Since every use moves its node to the head, the node at the far end is by construction
  the one longest untouched. No search.

- **Two sentinel nodes** (a permanent `head` and a permanent `tail` that hold no data) so that
  every real node always has both a predecessor and a successor. This deletes every
  "is the list empty?" / "is this the first node?" / "is this the last node?" branch from the
  splice helpers, which is where nearly all the bugs in this problem live.

One more consequence that is easy to miss until it bites you: **each node must store its own
`key`**, not just its value. At eviction time you hold a *node* and you need to delete the
corresponding *dict entry* — and a dict cannot be searched by value in O(1). Storing the key
inside the node is what makes `del self.table[lru.key]` an O(1) operation instead of an O(c)
reverse lookup.

## What complexity does that remove?

Both linear factors, independently:

| Cost in the naive design | Replaced by | New cost |
| --- | --- | --- |
| O(c) scan to locate a key | dict lookup on a node reference | O(1) expected |
| O(c) element shifting to reorder | 6 pointer writes (`_unlink` + `_push_front`) | O(1) worst case |
| O(c) `pop(0)` to evict | read `tail.prev`, unlink, `del table[node.key]` | O(1) expected |

Per-call cost drops from **O(c)** to **O(1) expected**, and the total from **O(m · c)** to
**O(m)** — 6×10⁸ steps down to a few hundred thousand. Space stays **O(c)**: we did not buy
speed with memory here, we bought it by choosing a representation whose cost model matches the
operation we actually perform.

---

# 7. Optimal Approach

## Core Idea

Hold every cached entry in a node of a doubly-linked list ordered strictly by recency —
**head end = most recently used, tail end = least recently used** — and keep a dict from key to
that node. The dict answers "where is it?" in O(1); the list answers "which is stalest?" in
O(1); the node object is the shared handle that lets each structure hand you into the other.

Every operation reduces to the same three primitives:

- **find**: `self.table.get(key)`
- **touch**: `_unlink(node)` then `_push_front(node)`
- **evict**: take `self.tail.prev`, unlink it, delete its key from the dict

## Why This Works

The eviction policy is "remove the entry whose last use is oldest". We never compute that by
comparing timestamps; we maintain it structurally. Because *every* successful operation moves
its node to the head and nothing else ever changes a node's position, the list at all times
lists nodes in decreasing order of last-use time. The minimum of that order is therefore always
the last real node, `tail.prev`. Reading it is O(1) precisely because we paid a constant amount
on every earlier operation to keep the order true.

## Invariant

After every completed call to `get` or `put`:

1. **Contents agree.** `table` has exactly one entry per real node, and `table[k]` is the unique
   node with `node.key == k`. The set of keys in the dict equals the set of keys in the list.
2. **Order is recency.** Walking `head.next, head.next.next, …` up to (not including) `tail`
   visits the cached entries in strictly decreasing order of most-recent use. Hence `head.next`
   is the MRU entry and `tail.prev` is the LRU entry.
3. **Size is legal.** `len(table) == number of real nodes <= capacity`.
4. **The list is doubly consistent.** For every node `x` in the chain, `x.prev.next is x` and
   `x.next.prev is x`; `head.prev` and `tail.next` are never dereferenced.
5. **Sentinels are permanent.** `head` and `tail` are never unlinked, never stored in `table`,
   and never returned to a caller — so no real node ever has a missing neighbour.

Two useful consequences fall out of (2) and (5): eviction never needs a search, and
`_unlink` never needs a null check.

---

# 8. Step-by-Step Optimal Algorithm

**Construction**

1. Save `capacity`.
2. Create an empty dict `table` mapping key → node.
3. Create two sentinel nodes `head` and `tail`, and link them to each other: `head.next = tail`,
   `tail.prev = head`. The list is now "empty" but structurally complete.

**Helper `_unlink(node)`** — remove a node from wherever it currently sits.

4. `node.prev.next = node.next`
5. `node.next.prev = node.prev`

**Helper `_push_front(node)`** — make a node the most recently used.

6. `node.prev = head`
7. `node.next = head.next` — read the old first node *before* overwriting `head.next`.
8. `head.next.prev = node`
9. `head.next = node`

**`get(key)`**

10. Look the key up in `table`. If it is absent, return `-1` and change nothing.
11. Otherwise `_unlink(node)` then `_push_front(node)`, and return `node.value`.

**`put(key, value)`**

12. Look the key up in `table`.
13. **Hit:** overwrite `node.value = value`, then `_unlink(node)` and `_push_front(node)`, and
    **return immediately**. Size did not change, so nothing is evicted.
14. **Miss and full** (`len(table) == capacity`): let `lru = tail.prev`, `_unlink(lru)`, and
    `del table[lru.key]`.
15. Create a new node with this key and value, store it as `table[key]`, and `_push_front` it.

---

# 9. Optimal Python Solution

```python
class Node:
    """One cache entry, living in a doubly-linked list ordered by recency."""

    def __init__(self, key: int = 0, value: int = 0):
        self.key = key
        self.value = value
        self.prev = None
        self.next = None


class LRUCache:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.table = {}                 # key -> Node

        # Two sentinels remove every "is this the first/last node?" special case.
        self.head = Node()              # head.next is the MOST recently used
        self.tail = Node()              # tail.prev is the LEAST recently used
        self.head.next = self.tail
        self.tail.prev = self.head

    def _unlink(self, node: "Node") -> None:
        node.prev.next = node.next
        node.next.prev = node.prev

    def _push_front(self, node: "Node") -> None:
        node.prev = self.head
        node.next = self.head.next
        self.head.next.prev = node
        self.head.next = node

    def get(self, key: int) -> int:
        node = self.table.get(key)
        if node is None:
            return -1
        self._unlink(node)
        self._push_front(node)
        return node.value

    def put(self, key: int, value: int) -> None:
        node = self.table.get(key)
        if node is not None:
            node.value = value
            self._unlink(node)
            self._push_front(node)
            return

        if len(self.table) == self.capacity:
            lru = self.tail.prev
            self._unlink(lru)
            del self.table[lru.key]     # delete by lru.key -- this is why nodes store the key

        fresh = Node(key, value)
        self.table[key] = fresh
        self._push_front(fresh)
```

---

# 10. Optimal Complexity

## Time Complexity

**O(1) expected per operation**, for both `get` and `put`.

- `get` does exactly one dict lookup, and on a hit two pointer writes in `_unlink` plus four in
  `_push_front`. That is a fixed six pointer writes regardless of how many entries the cache
  holds — the count does not depend on `capacity` at all.
- `put` does one dict lookup; on a hit, one field assignment plus the same six pointer writes;
  on a miss, at most one dict delete, one object allocation, one dict insert, and eight pointer
  writes (an unlink of the victim plus a push of the newcomer). Again a fixed ceiling.
- Nothing in either method loops. There is no path through the code whose length depends on the
  number of cached entries.

The honest caveat is the same one as any hash-based design: dict operations are O(1)
*expected*, not worst case, because adversarial keys could all collide. The problem statement
asks for "O(1) **average** time complexity", which is exactly the guarantee we can give. The
linked-list half is O(1) in the *worst* case — the expectation only comes from the dict.

Across the whole run of `m <= 2 * 10^5` calls, total work is **O(m)**.

## Space Complexity

**O(capacity)**. At most `capacity` `Node` objects exist at once — the eviction in step 14 fires
*before* the insert in step 15, so the count never transiently exceeds the cap — plus `capacity`
dict entries mapping to them, plus two sentinels. Crucially the memory does **not** grow with
the number of calls: this is a cache, and evicting is what keeps it bounded. No recursion, so no
stack cost.

---

# 11. Why Is This Optimal?

**Time is optimal up to constants, with a real argument.** Any implementation of `get(key)` must
at minimum read the key it was handed, so no operation can be faster than Ω(1); we achieve O(1)
expected. There is nothing left to shave asymptotically. The only remaining discussion is
constant factors — for example, `key <= 10^4` means you could replace the dict with a
10001-slot list of node references, trading ~80 KB of memory for guaranteed (not just expected)
O(1) lookups and slightly better cache locality. That is a systems optimisation, not an
asymptotic one.

**Space is also forced.** The cache must be able to answer `get` correctly for any of the up to
`capacity` keys currently stored. If it kept fewer than `capacity` records, an adversary asks
for the one it dropped and gets a wrong `-1`. So Ω(capacity) space is required and we use
O(capacity). Unlike most problems in this list, there is no time-space trade-off left open here;
both dimensions are pinned.

---

# 12. Correctness Reasoning

The proof is that each public method re-establishes the five-part invariant in section 7, and
that eviction under the invariant always picks the right victim.

**The invariant holds initially.** After `__init__` the dict is empty and the chain is
`head <-> tail` with zero real nodes. (1)–(4) are vacuous or trivially true, and (5) holds by
construction.

**`_unlink` and `_push_front` preserve double consistency.** `_unlink(x)` sets `x.prev.next` and
`x.next.prev` to point at each other, so the two survivors satisfy (4) with respect to each
other and `x` is out of the chain. Because sentinels are never unlinked, `x.prev` and `x.next`
are always real objects — no null check is needed, and this is precisely what the sentinels buy.
`_push_front(x)` then sets all four pointers around the new head position, in an order that
reads `head.next` before it is overwritten, so `x` re-enters the chain with (4) intact.

**`get` on a miss changes nothing.** It returns before touching the list, so all five parts
survive unchanged. This is what makes a failed lookup correctly *not* count as a use.

**`get` on a hit preserves (2).** The node is removed and re-inserted at the head, so it becomes
the most recent, and every other node's relative order is untouched by the splice — a linked
list splice modifies only the four pointers around the moved node. Since this call is by
definition the most recent use of that key, "MRU first" still describes the chain. (1) and (3)
are untouched because no key was added or removed.

**`put` on a hit preserves (1) and (3) and re-establishes (2).** The value is overwritten in
place, so the dict still maps the key to the same (still unique) node; the size is unchanged, so
no eviction is legal and none happens — the early `return` is what enforces that. The splice
re-establishes recency exactly as in `get`.

**`put` on a miss preserves (3).** If `len(table) == capacity` we remove exactly one entry from
both structures before adding exactly one, so the size ends where it started; otherwise the size
was strictly below capacity and rises by one. Either way (3) holds and the count never exceeds
`capacity` even momentarily.

**Eviction removes the correct entry.** By (2) the chain is ordered by decreasing recency, so
the last real node — `tail.prev`, non-sentinel because the cache is full and `capacity >= 1` —
has the oldest last-use time. That is the definition of least recently used. Removing it from
both structures preserves (1), because `lru.key` identifies exactly the dict entry that pointed
at that node.

**Termination.** Every method is straight-line code: no loops, no recursion, a bounded number of
pointer assignments. Each call terminates in constant time.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| `capacity == 1` | `put(1,1); put(2,2); get(1)` → `-1` | Evicting the node you are about to insert, or unlinking a sentinel | Evict `tail.prev` (the only real node) *before* creating the new node; sentinels are never the victim because the cache is non-empty when full |
| `get` must count as a use | `put(1,1); put(2,2); get(1); put(3,3)` → key **2** is evicted | Only refreshing recency on `put`, so key 1 is wrongly evicted | `get` runs the same `_unlink` + `_push_front` pair as `put` |
| `put` on an existing key | cap 2: `put(1,1); put(2,2); put(1,10); put(3,3)` → key 2 evicted, `get(1)` = 10 | Falling through to the insert branch: duplicate node, spurious eviction, size drift | The hit branch updates in place and `return`s before the eviction check |
| Failed `get` must not reorder | cap 2: `put(1,1); put(2,2); get(99); put(3,3)` → key **1** evicted | Inserting a placeholder node, or promoting something on a miss | Miss path returns `-1` before touching the list |
| Value `0` is legal | `put(0, 0); get(0)` → `0` | `if not value` / `if node:` truthiness tests treating 0 as missing | We branch on `node is None`, never on the value's truthiness |
| Re-inserting an evicted key | cap 2: `put(1,1); put(2,2); put(3,3); put(1,100)` | Stale dict entry left pointing at an unlinked node | Eviction deletes the dict entry via `lru.key`, so the key is genuinely gone and re-insert is a clean miss |
| Long run of misses at small capacity | cap 1, 50 distinct puts | List corruption after repeated evict-then-insert; `head`/`tail` losing each other | Each cycle is unlink-one, push-one; the sentinels are never moved, so the chain never degenerates |
| Repeated `get` on the same key | `get(2)` five times in a row | Self-loop from `_push_front` writing `head.next` before reading it, giving `node.next is node` | `_push_front` captures `self.head.next` into `node.next` first, so re-touching the current head is a no-op-shaped but valid re-splice |

---

# 14. Dry Run the Optimal Solution

Official example, `capacity = 2`. The list column is written MRU → LRU, which is exactly
`head.next … tail.prev`.

| # | Call | Hit? | Action taken | `table` keys | List (MRU→LRU) | Returned |
| - | ---- | ---- | ------------ | ------------ | -------------- | -------- |
| 1 | `LRUCache(2)` | – | link `head <-> tail` | `{}` | *(empty)* | `null` |
| 2 | `put(1, 1)` | miss, room | insert, push front | `{1}` | `1` | `null` |
| 3 | `put(2, 2)` | miss, room | insert, push front | `{1, 2}` | `2, 1` | `null` |
| 4 | `get(1)` | hit | unlink 1, push front | `{1, 2}` | `1, 2` | `1` |
| 5 | `put(3, 3)` | miss, **full** | victim = `tail.prev` = **2**; unlink, `del table[2]`; insert 3 | `{1, 3}` | `3, 1` | `null` |
| 6 | `get(2)` | miss | nothing | `{1, 3}` | `3, 1` | `-1` |
| 7 | `put(4, 4)` | miss, **full** | victim = `tail.prev` = **1**; unlink, `del table[1]`; insert 4 | `{3, 4}` | `4, 3` | `null` |
| 8 | `get(1)` | miss | nothing | `{3, 4}` | `4, 3` | `-1` |
| 9 | `get(3)` | hit | unlink 3, push front | `{3, 4}` | `3, 4` | `3` |
| 10 | `get(4)` | hit | unlink 4, push front | `{3, 4}` | `4, 3` | `4` |

Output array: `[null, null, null, 1, null, -1, null, -1, 3, 4]` — matches.

Row 5 is the row that matters: had step 4's `get(1)` not counted as a use, the victim would have
been key 1 and every later answer would be wrong.

---

# 15. How I Would Explain This While Coding

> "The naive version is a list in recency order with a linear scan, and it's O(capacity) per
> call for two separate reasons — finding the key, and physically shifting elements to reorder
> them. I want to kill both. For the search I want a dict, but the dict can't map key to a
> *list index*, because every promotion renumbers the entries after it and I'd be repairing the
> dict on every call. So it maps key to a **node object** — a reference stays valid no matter
> how I re-splice. For the reordering I want a doubly-linked list, because moving one node is
> four pointer writes and doesn't touch any other node. Doubly, not singly: to unlink a node I
> need its predecessor, and only a `prev` pointer gives me that without a walk.
>
> I'll keep the list MRU-first, so the eviction victim is always the last real node — no search.
> And I'll use two sentinel nodes, a permanent head and tail, so every real node always has both
> neighbours and I never write a null check inside the splice helpers.
>
> I'll write `_unlink` and `_push_front` first, because once they exist `get` is three lines and
> `put` is eight. One thing I'll flag as I write the eviction: each node stores its own key, not
> just its value. When I evict I hold the node and I need to remove the matching dict entry, and
> a dict can't be searched by value in O(1) — so `del self.table[lru.key]` is the reason the
> key lives on the node."

---

# 16. How I Should Code It in an Interview

1. **Write the `Node` class first**, with all four fields: `key`, `value`, `prev`, `next`. Say
   out loud why `key` is there — it earns you the eviction line later.
2. **Constructor: capacity, dict, two sentinels, link them.** Do not skip the sentinels to save
   two lines; they are what removes the null-handling bugs.
3. **Write `_unlink` and `_push_front` before either public method.** Both are two and four
   lines. Getting them right once means `get` and `put` cannot get the pointer plumbing wrong.
4. **`get`: look up, early-return `-1` on a miss, otherwise touch and return `node.value`.**
5. **`put`: handle the hit branch completely and `return`; then evict-if-full; then insert.**
6. State the complexity of each method as you finish it.

Order-of-operations traps that actually bite here:

> **In `_push_front`, read `self.head.next` before you overwrite it.** If you write
> `self.head.next = node` first and only then `node.next = self.head.next`, you have just set
> `node.next = node` — a self-loop, and the next traversal never terminates. The safe order is:
> set both of the new node's pointers, then patch the old neighbour, then patch the head.

> **In `put`, the hit branch must `return`.** If you let it fall through to the eviction check,
> an overwrite of an existing key on a full cache evicts a live entry and then inserts a
> duplicate node for a key that already has one — the dict silently loses the old node, which
> stays linked forever and corrupts the size accounting.

> **Evict *before* inserting, and compare with `==`, not `>`.** Check
> `len(self.table) == self.capacity` on the miss path *before* the new node exists. If you
> insert first and then trim with `> capacity`, you must be careful that the node you just
> inserted is not the one at the tail — which it is, when `capacity == 1`.

> **Delete by `lru.key`, not by the `key` parameter.** `del self.table[key]` inside the eviction
> block is a real bug people write on autopilot: it removes the wrong entry (or raises
> `KeyError`, since on the miss path `key` is not in the table yet).

> **Touch means unlink *then* push front, in that order.** Pushing before unlinking leaves the
> node linked in two places and the chain is immediately inconsistent.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
LRUCache(2); put(1,1); put(2,2); get(1); put(3,3); get(2); put(4,4); get(1); get(3); get(4)
Expected: [null, null, null, 1, null, -1, null, -1, 3, 4]
The official sequence. The load-bearing step is get(1) before put(3,3): if get does not
refresh recency, key 1 is evicted instead of key 2 and every later answer is wrong.
```

```text
LRUCache(2); put(1,1); put(2,2); put(1,10); put(3,3); get(2); get(1)
Expected: -1 then 10
put on an EXISTING key. Catches the hit branch falling through to the insert branch:
a duplicate node, a spurious eviction, and a size that drifts above capacity.
```

```text
LRUCache(1); put(1,1); get(1); put(2,2); get(1); get(2)
Expected: 1, then -1, then 2
capacity == 1, where the eviction victim and the incoming entry are adjacent in time.
Catches evicting after inserting, and catches unlinking a sentinel on a nearly empty list.
```

```text
LRUCache(2); put(1,1); put(2,2); get(99); put(3,3); get(1)
Expected: get(99) = -1, then get(1) = -1
A miss must leave recency untouched. If a failed get promotes anything or inserts a
placeholder, key 2 gets evicted here instead of key 1.
```

```text
LRUCache(2); put(0,0); get(0)
Expected: 0
Value zero is legal (0 <= value <= 10^5). Catches `if not node.value` or `if node:`
truthiness checks that report a stored 0 as a cache miss.
```

```text
LRUCache(1); for k in 0..49: put(k, 2k); get(k)
Expected: every get returns 2k, and len(cache) stays 1
Fifty evict-then-insert cycles at the minimum capacity. Catches slow structural corruption:
a self-looping node, a lost sentinel, or dict entries left pointing at unlinked nodes.
```

---

# 18. Common Interview Mistakes

- **Using a singly-linked list.** It looks like it should work until you try to unlink a node
  and discover you need its predecessor. Rediscovering that mid-interview costs you the
  structure you already committed to.
- **Mapping key → list index instead of key → node.** Positional handles are invalidated by
  the very reordering the problem is about. This is the single most instructive wrong turn here.
- **Omitting `key` from the node.** Everything works until the first eviction, at which point
  you hold a node and cannot find its dict entry without an O(capacity) scan of the dict.
- **Not refreshing recency on `get`.** Fails the official example on the fourth call.
- **Letting the `put`-hit branch fall through to eviction/insertion.** Duplicate node for one
  key, orphaned old node, size accounting breaks.
- **Claiming O(1) while using `list.remove`, `list.pop(i)`, `list.index`, or `in list`.** All of
  those are O(n) on a Python list. If you say O(1), every operation in the body must be O(1).
- **Reaching straight for `collections.OrderedDict`.** It is the right library answer and the
  wrong interview answer here — the tag list literally says *Doubly-Linked List*, and the point
  of the question is whether you can build it. Mention it at the end, do not lead with it.
- **Skipping sentinels** and then writing a growing pile of `if self.head is None` /
  `if node is self.tail` branches, at least one of which will be wrong under pressure.
- **Returning `None` instead of `-1`** on a miss, or raising `KeyError`.
- **Testing only the happy path.** Every real bug in this problem shows up at `capacity == 1`,
  on an overwrite, or on a miss — never on a plain insert-then-read.

---

# 19. Pattern Recognition

## Main Pattern

**Hash map + doubly-linked list** — a hash index for O(1) lookup by key, laid over a linked
sequence that maintains a mutable order, with node references as the shared handle. Sometimes
called a "hash-linked list" or an intrusive list.

## What clues should make me think of it?

- The problem demands **O(1) for both a lookup and an ordered removal** over the same data. One
  structure never gives you both; the answer is two structures cross-linked.
- The order is defined by **recency of access** and therefore changes on every operation. Any
  design that re-sorts or shifts is dead on arrival.
- Deletion or eviction happens at a **fixed end** of an order you control, rather than at a
  position you have to search for.
- The word "design" plus an explicit per-operation complexity bound. That combination almost
  always means "compose two containers", not "find a cleverer algorithm".

## When should I NOT use this pattern?

- When eviction is by a **numeric priority** (smallest timestamp, highest score) rather than by
  position in a sequence you control. A linked list cannot find a minimum in O(1) unless the
  order is maintained by construction, so that calls for a heap or a bucketed structure.
- When the policy is **LFU**: frequency is a value, not a position, so plain hash+DLL is not
  enough — you need a dict from frequency to its *own* list plus a running minimum (LC 460).
- When you need **access by rank** ("the 5th most recent"). Linked lists cannot index in O(1);
  that is a balanced BST or a skip list with subtree sizes.

## Related pattern

**Insert Delete GetRandom O(1) (380)** is the instructive sibling. It also pairs a dict with a
sequence, but because it needs uniform random sampling it uses a contiguous array and stores
*indices* in the dict — the positional handle that fails here. It gets away with it because a
deletion there moves exactly one element (swap with last), so exactly one dict entry needs
repair. Comparing 146 against 380 is the cleanest way to internalise when a positional handle
is affordable and when it is not.

---

# 20. Interview Follow-Ups

**"Make it thread-safe."**
The correctness problem is that even `get` mutates shared state (the splice), so a reader/writer
lock does not help — every operation is a writer. The simple answer is one mutex around both
methods; the scalable answer is **sharding**: `N` independent caches, key routed by
`hash(key) % N`, each with its own lock. That cuts contention by roughly `N` at the cost of a
slightly fuzzier global LRU order, since eviction becomes per-shard.

**"Reads massively outnumber writes and the lock is the bottleneck."**
This is where real systems abandon strict LRU. **CLOCK / second-chance** keeps entries in a ring
with a single reference bit per entry; a read only sets that bit, which is a cheap atomic write
with no list surgery and no global order to protect. You give up exactness — CLOCK approximates
LRU — and buy a read path that does not have to serialise.

**"Add a TTL so entries also expire by time."**
Keep the LRU list for capacity and add a second index for expiry: a min-heap keyed by expiry
time, popped lazily; or, if every entry gets the same fixed TTL, just a second FIFO list, since
insertion order then *is* expiry order. `get` checks expiry and treats an expired entry as a
miss, deleting it on the way out.

**"Bound the cache by bytes, not entries."**
Track a size per entry and a running total, then evict from the tail in a `while` loop until the
newcomer fits. One `put` can now evict many entries, so the bound becomes **amortised** O(1)
rather than worst-case O(1) — say that out loud, it is a real change to the claim.

**"What if `capacity` could be 0?"**
The constraints forbid it, but the code as written would break: `len(self.table) == 0 == capacity`
enters the eviction branch, where `tail.prev` is the `head` sentinel. The fix is an early
`return` in `put` when `capacity == 0`.

**"Can you make it O(1) worst case, not just average?"**
Not with a hash table, whose bound is only expected. Here you can, because `key <= 10^4`: replace
the dict with a direct-address list of 10001 node slots and every lookup is one indexed read.
That works only because the key range is tiny — it is not a general answer.

---

# 21. Alternative Optimal Approach

**`collections.OrderedDict`** — the library shortcut.

```python
from collections import OrderedDict


class LRUCacheOrdered:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.store = OrderedDict()

    def get(self, key: int) -> int:
        if key not in self.store:
            return -1
        self.store.move_to_end(key)      # becomes most recently used
        return self.store[key]

    def put(self, key: int, value: int) -> None:
        if key in self.store:
            self.store.move_to_end(key)
        self.store[key] = value
        if len(self.store) > self.capacity:
            self.store.popitem(last=False)   # pop the least recently used
```

Same asymptotics — `move_to_end` and `popitem(last=False)` are both O(1) — in a quarter of the
code. That is not a coincidence: **`OrderedDict` is itself a dict plus a doubly-linked list**,
written in C. It is not a different algorithm, it is this one with the list hidden.

Which to give: the explicit version. The problem is tagged *Doubly-Linked List* and *Design*,
so `OrderedDict` skips the entire question. Mention it in one closing sentence — "in production
I'd use `OrderedDict`, or `functools.lru_cache` if this were memoisation rather than an explicit
cache" — which shows you know the library without dodging the exercise.

One detail worth noticing: this version safely trims *after* inserting (`> capacity`), because
on an existing key `move_to_end` plus reassignment does not grow the dict, so the trim never
fires on an overwrite. The hand-rolled version checks *before* inserting instead. Either
discipline is fine; mixing them — insert first, then compare with `==` — is a bug.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Hash map (key → node) + doubly-linked list ordered by recency, with two sentinels
**Brute Force:** List of `[key, value]` in recency order, linear scan to find, `pop`/`append` to reorder
**Brute Time:** O(capacity) per call → O(m · c), about 6×10⁸ steps at the constraint limits
**Bottleneck:** Two separate linear costs — scanning for the key, and shifting array elements to maintain order
**Key Insight:** The dict must store a **node reference**, not a list index — references survive re-splicing, positions do not
**Optimal Algorithm:** `get`/`put` hit → unlink + push to head; `put` miss on a full cache → evict `tail.prev` and `del table[lru.key]`, then insert at head
**Optimal Time:** O(1) expected per operation (list half is O(1) worst case; the dict supplies the "expected")
**Optimal Space:** O(capacity) — bounded by eviction, not by the number of calls
**Invariant:** Dict keys = list nodes exactly; the chain reads MRU → LRU, so `tail.prev` is always the eviction victim
**Main Edge Case:** `put` on an existing key must update and refresh **without** evicting; and `capacity == 1`
**Main Coding Trap:** In `_push_front`, read `head.next` before overwriting it, or you create a self-loop; and evict by `lru.key`, never by the `key` parameter

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository at `/Users/shekar/Desktop/leetcode` contains only the problem-list CSV files —
no source directories, no Python/Java/C++ files, no notebooks. Searching by title
(`LRU Cache`), by slug (`lru-cache`), by problem number (`146`) and by normalised filename
(`lru_cache`, `146_lru_cache`) found no implementation to audit.

If an implementation appears here later, the five things to check it against are: (a) does
`get` refresh recency and not merely read, (b) does `put` on an existing key update in place and
return *before* any eviction logic, (c) does each node carry its own `key` so eviction can
`del table[node.key]` in O(1), (d) is the list doubly linked with sentinels rather than singly
linked with null checks, and (e) does the body avoid `list.pop(i)` / `list.index` / `in list`,
any of which would quietly invalidate the O(1) claim.
