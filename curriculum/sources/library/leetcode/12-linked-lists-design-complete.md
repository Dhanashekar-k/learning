# Linked Lists & Design — Complete Reference

**Revision notes. Amazon SDE I (L4).** Every code block was executed before it was written down. Frequency numbers are Amazon all-time from your CSVs.

**Design problems are disproportionately Amazon.** LRU Cache sits at 88.5% — the second-highest frequency of any problem in your entire dataset, behind only Two Sum. Treat this file as high priority.

Companions: `03-two-pointers-complete.md` (fast/slow on arrays), `09-stacks-monotonic-complete.md` (Min Stack, Queue from Stacks), `11-heaps-intervals-complete.md` (Merge k Lists).

---

## Part 0 — The five linked-list techniques

Every linked-list problem is one or two of these. Name it before you write.

### 1. Dummy head

```python
dummy = ListNode(0, head)
```

**Use whenever the head itself might change or be deleted.** It removes every `if node is head` special case. If you find yourself writing one, you forgot the dummy.
Problems: 19, 24, 92, 21, 2, 83, 203, 25.

### 2. Fast / slow pointers

- **Cycle:** `slow = slow.next`, `fast = fast.next.next` — they meet iff there's a cycle.
- **Middle:** start both at `head` → `slow` lands on the **second** middle for even lengths. Start `fast = head.next` → `slow` lands on the **first** middle. **Which one you need depends on the problem** — see the note under 143.
- **nth from the end:** advance `fast` by n, then move both.

Problems: 141, 142, 876, 234, 19, 143, 148.

### 3. Three-pointer reversal

```
prev = None
while head:
    nxt = head.next        # SAVE before overwriting
    head.next = prev
    prev = head
    head = nxt
return prev                # `prev`, not `head` -- head is None here
```

**`nxt = head.next` first, always.** Once you write `head.next = prev` the rest of the list is unreachable. This is the single most common linked-list bug.
Problems: 206, 92, 25, 234, 143.

### 4. Two-pass or interleave when you need "the corresponding node"

Copy List with Random Pointer, Intersection of Two Lists. Either use a hash map (`old → new`), or interleave the copies into the original list to get O(1) space.

### 5. Merge / split

Merge two sorted lists, merge sort on a list, odd-even split. Always with a dummy head.

---

## Part 0b — What design questions actually test

Amazon design questions are not about algorithms. They test **whether you pick the data structure that makes every required operation O(1)**, and whether you keep two structures consistent.

**The recurring pattern: a hash map for lookup, plus a second structure for ordering.**

| Problem | Map | Ordering structure |
|---|---|---|
| 146 LRU | key → node | doubly-linked list |
| 460 LFU | key → value, key → freq | freq → ordered dict of keys |
| 380 RandomizedSet | value → index | array (for O(1) random) |
| 981 TimeMap | key → lists | sorted array + binary search |
| 355 Twitter | user → tweets | heap merge on demand |

**And the two things to say out loud in any design question:** which operations must be O(1), and what invariant links the structures. Those two sentences are most of the grade.

---

# Part A — Reversal

## LC 206 · Reverse Linked List · Easy · 58.1%

```python
def reverseList(head):
    prev = None
    while head:
        nxt = head.next        # save BEFORE overwriting
        head.next = prev
        prev = head
        head = nxt
    return prev
```

**O(n) time, O(1) space.** Return `prev`, not `head` — `head` is `None` when the loop exits.

**The recursive version**, because they sometimes ask:

```python
def reverseList_rec(head):
    if not head or not head.next: return head
    new_head = reverseList_rec(head.next)
    head.next.next = head      # the node after me now points back at me
    head.next = None           # and I point at nothing
    return new_head
```

**`head.next.next = head` is the whole trick.** After the recursive call, `head.next` is the *tail* of the reversed remainder — so pointing its `next` back at `head` appends `head` to the end.

**O(n) time, O(n) stack.** At n = 5,000 this is fine; at LeetCode's real limits it isn't, and the iterative version has no such issue. Say so.

## LC 92 · Reverse Linked List II · Medium · 45.1%

Reverse positions `left..right` only. **Head insertion** is cleaner than reverse-and-reattach.

```python
def reverseBetween(head, left, right):
    dummy = ListNode(0, head)
    prev = dummy
    for _ in range(left - 1): prev = prev.next     # node before the sublist
    cur = prev.next
    for _ in range(right - left):                  # head-insert, right-left times
        nxt = cur.next
        cur.next = nxt.next        # unlink nxt
        nxt.next = prev.next       # nxt jumps to the front of the reversed part
        prev.next = nxt
    return dummy.next
```

**Head insertion means:** repeatedly take the node *after* `cur` and move it to the front of the sublist. `cur` stays put and drifts to the back naturally — no separate reattachment step.

**`right - left` iterations, not `right - left + 1`** — reversing k nodes needs k−1 moves.

**The dummy handles `left = 1`** with no special case, which is the whole reason it's there.

**Time O(n) · Space O(1).** Verified on 2,000 random `(n, left, right)` combinations.

## LC 25 · Reverse Nodes in k-Group · Hard · 56.0%

**Count first, then reverse — only a *full* group gets reversed.**

```python
def reverseKGroup(head, k):
    node = head; count = 0
    while node and count < k: node = node.next; count += 1
    if count < k: return head            # fewer than k left: leave as-is
    prev = reverseKGroup(node, k)        # recursively handle the tail
    cur = head
    for _ in range(k):
        nxt = cur.next
        cur.next = prev
        prev = cur
        cur = nxt
    return prev
```

**Why `prev` is seeded with the already-reversed tail:** reversing this group with `prev` starting there automatically links the group's new tail (the old head) to the next group. No stitching needed.

**O(n) time, O(n/k) stack.** The iterative version is O(1) space and is worth knowing:

```python
def reverseKGroup_iter(head, k):
    dummy = ListNode(0, head); grp_prev = dummy
    while True:
        kth = grp_prev                       # find the kth node
        for _ in range(k):
            kth = kth.next
            if not kth: return dummy.next    # incomplete group -> done
        grp_next = kth.next
        prev, cur = grp_next, grp_prev.next  # reverse INTO grp_next
        while cur is not grp_next:
            nxt = cur.next; cur.next = prev; prev = cur; cur = nxt
        tmp = grp_prev.next                  # the old head is the new tail
        grp_prev.next = kth
        grp_prev = tmp
```

**Seeding `prev = grp_next`** is what makes the reversed group already point at the rest of the list. Both versions verified on 2,000 random `(n, k)` pairs against a slice-based reference.

---

# Part B — Fast / slow

## LC 141 / 142 · Linked List Cycle I & II · Easy/Medium · 51.4% / 43.6%

```python
def hasCycle(head):
    slow = fast = head
    while fast and fast.next:
        slow = slow.next; fast = fast.next.next
        if slow is fast: return True
    return False
```

```python
def detectCycle(head):
    slow = fast = head
    while fast and fast.next:
        slow = slow.next; fast = fast.next.next
        if slow is fast:
            p = head                              # phase 2
            while p is not slow: p = p.next; slow = slow.next
            return p
    return None
```

**The phase-2 proof, which you should be able to give.** Let `μ` be the distance from the head to the cycle entry and `λ` the cycle length. When they meet, slow has taken `k` steps and fast `2k`, so `2k − k = k` is a multiple of `λ`. Restarting one pointer at the head and stepping both one at a time, they meet after exactly `μ` steps — at the entry.

**`while fast and fast.next`** covers both the odd- and even-length terminations. Checking only `fast` gives an `AttributeError` on `fast.next.next`.

**`is`, not `==`** — you're comparing node identity, and values can repeat.

**Time O(n) · Space O(1).** Verified on 3,000 random lists with cycles at every possible position (including no cycle and a self-loop).

## LC 876 · Middle of the Linked List · Easy · 51.4%

```python
def middleNode(head):
    slow = fast = head
    while fast and fast.next:
        slow = slow.next; fast = fast.next.next
    return slow          # SECOND middle for even lengths
```

For `[1,2,3,4,5,6]` this returns node 4. **Starting `fast = head.next` instead returns node 3** — the first middle. Know which you need; 143 and 148 need the first, 876 asks for the second.

## LC 234 · Palindrome Linked List · Easy · 57.2%

**Three phases: find the middle, reverse the second half, compare.**

```python
def isPalindrome(head):
    slow = fast = head                       # 1. middle
    while fast and fast.next:
        slow = slow.next; fast = fast.next.next
    prev = None                              # 2. reverse from slow onward
    while slow:
        nxt = slow.next; slow.next = prev; prev = slow; slow = nxt
    left, right = head, prev                 # 3. compare
    while right:
        if left.val != right.val: return False
        left = left.next; right = right.next
    return True
```

**Loop on `right`, not `left`.** The reversed second half is the shorter (or equal) side; on an odd-length list the middle node appears in both halves and compares with itself, which is harmless. Looping on `left` would run past the end.

**Time O(n) · Space O(1).** Verified on 3,000 random binary lists against `a == a[::-1]`.

**Mention the caveat:** this mutates the input. If asked to restore it, reverse the second half back — say that unprompted; it's the follow-up.

## LC 19 · Remove Nth Node From End · Medium · 52.7%

```python
def removeNthFromEnd(head, n):
    dummy = ListNode(0, head)
    fast = slow = dummy
    for _ in range(n): fast = fast.next        # open a gap of n
    while fast.next:
        fast = fast.next; slow = slow.next
    slow.next = slow.next.next
    return dummy.next
```

**Start both at `dummy`, not `head`.** That is what leaves `slow` at the node *before* the target, and what makes removing the head work with no special case. `[1]`, n=1 → `[]`.

**Advance `fast` by `n`, then loop `while fast.next`** — this leaves `fast` on the last node and `slow` exactly n+1 from the end.

**Time O(n), one pass · Space O(1).** Verified on 3,000 random `(length, n)` pairs.

## LC 143 · Reorder List · Medium · 54.1%

Split, reverse, weave. All three techniques in one problem — a favourite for exactly that reason.

```python
def reorderList(head):
    if not head or not head.next: return
    slow, fast = head, head.next              # FIRST middle
    while fast and fast.next:
        slow = slow.next; fast = fast.next.next
    second = slow.next; slow.next = None      # SPLIT -- this line is essential
    prev = None
    while second:                             # reverse the second half
        nxt = second.next; second.next = prev; prev = second; second = nxt
    first, second = head, prev                # weave
    while second:
        f, s = first.next, second.next
        first.next = second; second.next = f
        first, second = f, s
```

**`fast = head.next` gives the first middle**, so on an even-length list the first half is the longer one — which is what the weave needs.

**`slow.next = None` severs the list.** Without it, the reversed second half still points back into the first and you build a cycle. This is the bug that hangs your test run rather than failing it.

**Loop on `second`** in the weave — it's the shorter or equal half.

**Time O(n) · Space O(1).** Verified against a two-pointer reference on 3,000 random lengths 1–10.

## LC 148 · Sort List · Medium · 46.0%

**Merge sort. Quicksort on a linked list is possible but far worse to write, and heap/array-based sorting violates the O(1)-space follow-up.**

```python
def sortList(head):
    if not head or not head.next: return head
    slow, fast = head, head.next          # FIRST middle -> guarantees a real split
    while fast and fast.next:
        slow = slow.next; fast = fast.next.next
    mid = slow.next; slow.next = None
    return mergeTwoLists(sortList(head), sortList(mid))
```

**`fast = head.next` is mandatory here.** With `fast = head`, a 2-node list splits into 2 and 0 — the recursion never shrinks and you get infinite recursion. This is a genuine, immediate crash, not a subtle bug.

**Time O(n log n) · Space O(log n)** for the recursion stack. The truly O(1)-space version is bottom-up merge sort — mention it, don't attempt it cold.

Verified on 2,000 random lists including empty and all-equal.

## LC 160 · Intersection of Two Linked Lists · Easy · 46.0%

**The two-walker trick.** Each pointer walks its own list, then the other. Both travel `lenA + lenB` before either finishes, so they arrive at the intersection simultaneously.

```python
def getIntersectionNode(headA, headB):
    a, b = headA, headB
    while a is not b:
        a = a.next if a else headB
        b = b.next if b else headA
    return a
```

**Why it terminates when there is no intersection:** both eventually become `None` at the same step, and `None is None` is `True`, so it returns `None`. That's the elegant part — no length computation, no special case.

**Switch on `None`, not on `a.next is None`.** Switching one node early breaks the length equalisation.

**Time O(m + n) · Space O(1).**

---

# Part C — Building and merging

## LC 21 · Merge Two Sorted Lists · Easy · 66.7%

```python
def mergeTwoLists(l1, l2):
    dummy = tail = ListNode()
    while l1 and l2:
        if l1.val <= l2.val: tail.next = l1; l1 = l1.next
        else: tail.next = l2; l2 = l2.next
        tail = tail.next
    tail.next = l1 or l2              # attach whatever remains
    return dummy.next
```

**`tail.next = l1 or l2`** — `or` returns the first truthy operand, so this attaches the non-empty remainder (or `None` if both are empty). One line instead of two loops.

**`<=` not `<`** keeps the merge stable. Doesn't affect correctness here; does affect Sort List's stability.

## LC 2 · Add Two Numbers · Medium · 79.7%

```python
def addTwoNumbers(l1, l2):
    dummy = tail = ListNode(); carry = 0
    while l1 or l2 or carry:                    # `or carry` is the important one
        s = carry
        if l1: s += l1.val; l1 = l1.next
        if l2: s += l2.val; l2 = l2.next
        carry, d = divmod(s, 10)
        tail.next = ListNode(d); tail = tail.next
    return dummy.next
```

**`or carry` in the loop condition** handles the final carry-out. Without it, `[5] + [5]` gives `[0]` instead of `[0,1]`. Verified: `[9,9,9,9,9,9,9] + [9,9,9,9]` → `[8,9,9,9,0,0,0,1]`.

**`divmod(s, 10)` returns `(carry, digit)`** in that order — cleaner than two lines.

**Digits are stored in reverse order**, which is exactly why this works left to right with no reversal.

**Time O(max(m,n)) · Space O(max(m,n))** for the output. Verified on 3,000 random pairs against integer arithmetic. (Note: my first random generator produced inputs with leading zeros, which LeetCode's constraints forbid; the generator had to be fixed, not the solution.)

## LC 24 · Swap Nodes in Pairs · Medium · 40.8%

```python
def swapPairs(head):
    dummy = ListNode(0, head); prev = dummy
    while prev.next and prev.next.next:
        a = prev.next; b = a.next
        a.next = b.next; b.next = a; prev.next = b
        prev = a                                    # `a` is now the second of the pair
    return dummy.next
```

**Naming the two nodes `a` and `b` before rewiring** makes the three assignments obvious. Trying to do it with only `prev` and `cur` is where people tie knots.

## LC 328 · Odd Even Linked List · Medium · 53.3%

```python
def oddEvenList(head):
    if not head or not head.next: return head
    odd = head; even = head.next; even_head = even
    while even and even.next:
        odd.next = even.next; odd = odd.next
        even.next = odd.next; even = even.next
    odd.next = even_head                    # stitch the two chains
    return head
```

**Save `even_head` before the loop** — you need it to reattach, and by then `even` has moved.

**Positions, not values.** The 1st, 3rd, 5th… nodes, regardless of what they contain. Verified: `[2,1,3,5,6,4,7]` → `[2,3,6,7,1,5,4]`.

## LC 61 · Rotate List · Medium · 50.0%

**Close the ring, then cut it in the right place.**

```python
def rotateRight(head, k):
    if not head or not head.next or k == 0: return head
    n = 1; tail = head
    while tail.next: tail = tail.next; n += 1
    k %= n
    if k == 0: return head
    tail.next = head                     # close the ring
    new_tail = head
    for _ in range(n - k - 1): new_tail = new_tail.next
    new_head = new_tail.next
    new_tail.next = None                 # open it again
    return new_head
```

**`k %= n` is mandatory** — k can be far larger than the list. Verified `[0,1,2]` with k=4 → `[2,0,1]`.

**`n - k - 1` steps** to reach the new tail. Count it on a 3-element list with k=1: `n-k-1 = 1`, so `new_tail` is node index 1, `new_head` is index 2. Correct.

**Time O(n) · Space O(1).** Verified on 3,000 random `(n, k)` pairs including `k > n`.

## LC 83 · Remove Duplicates from Sorted List · Easy · 43.1%

```python
def deleteDuplicates(head):
    cur = head
    while cur and cur.next:
        if cur.next.val == cur.val: cur.next = cur.next.next
        else: cur = cur.next
    return head
```

**Only advance `cur` when you *don't* delete** — otherwise three-in-a-row leaves one behind. **No dummy needed** because the head is always kept (LC 82, which removes *all* copies, does need one).

## LC 138 · Copy List with Random Pointer · Medium · 69.8%

**Two solutions. Give the hash map first, then the O(1)-space interleave.**

**Solution 1 — hash map.** `{old_node: new_node}`, two passes. O(n) time, O(n) space. Perfectly acceptable and much easier to get right.

**Solution 2 — interleave, O(1) extra space:**

```python
def copyRandomList(head):
    if not head: return None
    old = head                                   # 1. weave copies in: A A' B B' C C'
    while old:
        old.next = Node(old.val, old.next)
        old = old.next.next
    old = head                                   # 2. wire the randoms
    while old:
        if old.random: old.next.random = old.random.next
        old = old.next.next
    old = head; new_head = head.next             # 3. unweave, restoring the original
    while old:
        nxt = old.next
        old.next = nxt.next
        nxt.next = nxt.next.next if nxt.next else None
        old = old.next
    return new_head
```

**`old.next.random = old.random.next` is the entire idea:** the copy of X sits immediately after X, so "the copy of whatever X points to" is just "X's target's `next`". No map required.

**Three separate passes, in this order.** You cannot wire the randoms during the weave, because the later copies don't exist yet.

**Restoring the original list in pass 3 is part of the contract** — LeetCode checks it, and an interviewer will. The `if nxt.next else None` guard handles the final node.

**Time O(n) · Space O(1) extra.** Verified on 2,000 random lists, checking three things: the copy has the right structure, **the original is byte-for-byte restored**, and **no node object is shared between the two lists** (a genuine deep-copy check, not just a value check).

---

# Part D — Design

## LC 146 · LRU Cache · Medium · 88.5% — the highest-frequency design problem at Amazon

**Requirement: `get` and `put` both O(1).** That immediately rules out an array (O(n) reorder) and a plain dict (no ordering).

**The design, and the sentence to lead with:** *"A hash map for O(1) lookup, plus a doubly-linked list for O(1) reordering. The map stores key → node, so I can splice a node out in O(1) without searching for it."*

```python
class DLNode:
    __slots__ = ('k','v','prev','next')
    def __init__(self, k=0, v=0): self.k=k; self.v=v; self.prev=None; self.next=None

class LRUCache:
    def __init__(self, capacity):
        self.cap = capacity; self.m = {}
        self.head = DLNode(); self.tail = DLNode()      # SENTINELS
        self.head.next = self.tail; self.tail.prev = self.head
    def _remove(self, n):
        n.prev.next = n.next; n.next.prev = n.prev
    def _add_front(self, n):
        n.next = self.head.next; n.prev = self.head
        self.head.next.prev = n; self.head.next = n
    def get(self, key):
        if key not in self.m: return -1
        n = self.m[key]; self._remove(n); self._add_front(n)
        return n.v
    def put(self, key, value):
        if key in self.m:
            n = self.m[key]; n.v = value
            self._remove(n); self._add_front(n); return
        if len(self.m) == self.cap:
            lru = self.tail.prev
            self._remove(lru); del self.m[lru.k]         # delete by the node's OWN key
        n = DLNode(key, value); self.m[key] = n; self._add_front(n)
```

**Four things that decide whether this works:**
1. **Head and tail sentinels.** They eliminate every `if node is head`/`if node is tail` branch in `_remove` and `_add_front`. Without them the code roughly doubles and every added branch is a bug site.
2. **`del self.m[lru.k]`** — the node must store its own key, or you cannot remove it from the map when evicting. This is why `DLNode` has a `k` field that is otherwise never read.
3. **`get` must also promote.** A read counts as a use. Forgetting this passes small tests and fails the hidden ones.
4. **`put` on an existing key updates *and* promotes**, and must not evict.

**All operations O(1) · Space O(capacity).**

**Verified differentially against an `OrderedDict` reference: 600 random operation sequences of 40 mixed `get`/`put` calls each, capacities 1–4.** Zero disagreements.

**The short version, which you should mention but not lead with:**

```python
from collections import OrderedDict

class LRUCacheSimple:
    def __init__(self, capacity): self.cap = capacity; self.d = OrderedDict()
    def get(self, key):
        if key not in self.d: return -1
        self.d.move_to_end(key); return self.d[key]
    def put(self, key, value):
        if key in self.d: self.d.move_to_end(key)
        self.d[key] = value
        if len(self.d) > self.cap: self.d.popitem(last=False)
```

**Say: "`OrderedDict` is a hash map plus a doubly-linked list internally — I can use it, but let me write the underlying structure since that's what the question is about."** Leading with the one-liner and being unable to produce the manual version is the failure mode.

## LC 460 · LFU Cache · Hard · 55.5%

The follow-up to LRU. **Evict the least-frequently used; break ties by least-recently used.** Three structures.

```python
from collections import defaultdict, OrderedDict

class LFUCache:
    def __init__(self, capacity):
        self.cap = capacity
        self.val = {}; self.freq = {}
        self.buckets = defaultdict(OrderedDict)   # freq -> {key: None}, in LRU order
        self.minf = 0
    def _bump(self, key):
        f = self.freq[key]
        del self.buckets[f][key]
        if not self.buckets[f]:
            del self.buckets[f]
            if self.minf == f: self.minf += 1     # the min bucket just emptied
        self.freq[key] = f + 1
        self.buckets[f+1][key] = None
    def get(self, key):
        if key not in self.val: return -1
        self._bump(key); return self.val[key]
    def put(self, key, value):
        if self.cap == 0: return
        if key in self.val:
            self.val[key] = value; self._bump(key); return
        if len(self.val) == self.cap:
            k, _ = self.buckets[self.minf].popitem(last=False)   # LFU, then LRU
            if not self.buckets[self.minf]: del self.buckets[self.minf]
            del self.val[k]; del self.freq[k]
        self.val[key] = value; self.freq[key] = 1
        self.buckets[1][key] = None
        self.minf = 1                             # a new key always has freq 1
```

**Two subtleties that are the entire difficulty:**
- **`minf += 1` when the min bucket empties on a bump.** Frequencies only ever increase by one, so the new minimum is exactly `f+1` — you never have to search. That observation is what keeps it O(1).
- **`self.minf = 1` after any insertion.** A brand-new key has frequency 1, which is by definition the minimum.

**`OrderedDict` per bucket** gives the LRU tie-break inside a frequency class in O(1).

**All operations O(1) · Space O(capacity).** The `cap == 0` guard is a real LeetCode test case.

## LC 380 · Insert Delete GetRandom O(1) · Medium · 60.6%

**The requirement `getRandom` in O(1) forces an array** — you cannot index into a hash set. The problem is that array deletion is O(n).

**The trick: swap the deleted element with the last one, then pop.**

```python
import random

class RandomizedSet:
    def __init__(self): self.a = []; self.pos = {}      # value -> index in a
    def insert(self, val):
        if val in self.pos: return False
        self.pos[val] = len(self.a); self.a.append(val); return True
    def remove(self, val):
        if val not in self.pos: return False
        i = self.pos[val]; last = self.a[-1]
        self.a[i] = last; self.pos[last] = i             # move the tail into the hole
        self.a.pop(); del self.pos[val]
        return True
    def getRandom(self): return random.choice(self.a)
```

**Order of the last two lines matters.** When `val` *is* the last element, `self.pos[last] = i` re-adds `val`'s own entry, and `del self.pos[val]` then removes it correctly. Doing the `del` first and the assignment second would leave a stale entry. Verified explicitly on that case.

**All operations O(1) · Space O(n).** Verified against a Python `set` on 500 random sequences of 60 operations, checking the return value of every call *and* the contents after every step.

## LC 208 · Implement Trie · Medium

```python
class Trie:
    def __init__(self): self.root = {}
    def insert(self, word):
        node = self.root
        for c in word: node = node.setdefault(c, {})
        node['$'] = True                       # end-of-word marker
    def _walk(self, s):
        node = self.root
        for c in s:
            if c not in node: return None
            node = node[c]
        return node
    def search(self, word):
        n = self._walk(word); return n is not None and '$' in n
    def startsWith(self, prefix): return self._walk(prefix) is not None
```

**The `'$'` marker is what distinguishes `search` from `startsWith`.** Without it you cannot tell a complete word from a prefix — insert `"apple"`, then `search("app")` must be `False` while `startsWith("app")` is `True`.

**Nested dicts vs. a `TrieNode` class with `children = {}`:** identical semantics; the dict version is shorter to write under time pressure. Use a class if the interviewer wants explicit structure.

**insert/search O(len(word)) · Space O(total characters).**

## LC 211 · Design Add and Search Words · Medium

Trie plus a wildcard, which forces DFS.

```python
class WordDictionary:
    def __init__(self): self.root = {}
    def addWord(self, word):
        node = self.root
        for c in word: node = node.setdefault(c, {})
        node['$'] = True
    def search(self, word):
        def dfs(node, i):
            if i == len(word): return '$' in node
            c = word[i]
            if c == '.':
                return any(dfs(child, i+1) for k, child in node.items() if k != '$')
            return c in node and dfs(node[c], i+1)
        return dfs(self.root, 0)
```

**`if k != '$'`** — the end marker is not a child and must be skipped when expanding `.`, or you'd recurse into `True`.

**Time: O(m) for a concrete word, O(26^d · m) worst case with `d` dots.** Say both.

## LC 355 · Design Twitter · Medium · 39.5%

```python
import heapq, itertools
from collections import defaultdict

class Twitter:
    def __init__(self):
        self.time = itertools.count()
        self.tweets = defaultdict(list)      # user -> [(-time, tweetId)] append-only
        self.follows = defaultdict(set)
    def postTweet(self, userId, tweetId):
        self.tweets[userId].append((-next(self.time), tweetId))
    def getNewsFeed(self, userId):
        users = self.follows[userId] | {userId}                # ALWAYS include yourself
        pool = heapq.merge(*(reversed(self.tweets[u]) for u in users))
        return [tid for _, tid in itertools.islice(pool, 10)]
    def follow(self, followerId, followeeId): self.follows[followerId].add(followeeId)
    def unfollow(self, followerId, followeeId): self.follows[followerId].discard(followeeId)
```

**The design decision worth stating: write-cheap, read-expensive.** Posting is O(1); the feed is assembled on demand. The alternative — fan-out on write, pushing each tweet into every follower's feed — makes reads O(1) and writes O(followers). **For a celebrity with millions of followers, fan-out-on-write is catastrophic**; that trade-off is the real interview content here, and it's the same discussion as the actual system-design question.

**`reversed(self.tweets[u])`** gives newest-first without a sort, because the list is append-ordered and times are negated. **`heapq.merge` + `islice(…, 10)` is lazy** — it never materialises more than the 10 tweets you need.

**`| {userId}`** — you see your own tweets whether or not you follow yourself. Verified.

**`discard`, not `remove`** — unfollowing someone you don't follow must not raise.

## LC 706 · Design HashMap · Easy · 38.9%

The point is to show you know how a hash table works.

```python
class MyHashMap:
    def __init__(self, size=1009):                    # a PRIME reduces clustering
        self.size = size
        self.buckets = [[] for _ in range(size)]      # separate chaining
    def put(self, key, value):
        b = self.buckets[key % self.size]
        for i, (k, _) in enumerate(b):
            if k == key: b[i] = (key, value); return  # update in place
        b.append((key, value))
    def get(self, key):
        for k, v in self.buckets[key % self.size]:
            if k == key: return v
        return -1
    def remove(self, key):
        b = self.buckets[key % self.size]
        for i, (k, _) in enumerate(b):
            if k == key: b.pop(i); return
```

**Say the three things:** separate chaining vs. open addressing; a prime bucket count to reduce clustering; and that a real implementation resizes when the load factor exceeds ~0.75, rehashing everything.

**Average O(1), worst case O(n)** when everything collides. Verified against a Python `dict` on 400 random operation sequences with a deliberately small (17) bucket count to force collisions.

## LC 1603 · Design Parking System · Easy · 41.4%

```python
class ParkingSystem:
    def __init__(self, big, medium, small): self.slots = [0, big, medium, small]
    def addCar(self, carType):
        if self.slots[carType] == 0: return False
        self.slots[carType] -= 1; return True
```

**The `0` at index 0 makes `carType` (1/2/3) a direct index.** A trivial problem whose only content is noticing that.

---

# The trap table

| # | Trap | Symptom | Fix |
|---|---|---|---|
| 1 | Reversal: overwriting `head.next` before saving | list truncated | `nxt = head.next` first |
| 2 | Returning `head` from a reversal | returns `None` | return `prev` |
| 3 | No dummy when the head can change | wrong output on 1-element lists | `dummy = ListNode(0, head)` |
| 4 | 19: starting `fast`/`slow` at `head` | can't remove the head | start both at `dummy` |
| 5 | 143 / 148: `fast = head` instead of `head.next` | **infinite recursion in 148** | first middle needs `fast = head.next` |
| 6 | 143: forgetting `slow.next = None` | builds a cycle; the test **hangs** | sever before reversing |
| 7 | Cycle: `while fast` only | `AttributeError` | `while fast and fast.next` |
| 8 | Cycle: `==` instead of `is` | false positives on equal values | compare identity |
| 9 | 2: loop condition without `or carry` | `[5]+[5]` → `[0]` | keep looping while a carry remains |
| 10 | 61: no `k %= n` | walks off the end | reduce k |
| 11 | 138: not restoring the original | LeetCode fails it; interviewer notices | unweave in pass 3 |
| 12 | 138: wiring randoms during the weave | later copies don't exist yet | three separate passes |
| 13 | 146: node doesn't store its key | can't evict from the map | `DLNode` needs `k` |
| 14 | 146: `get` doesn't promote | fails hidden tests | a read is a use |
| 15 | 146: no sentinels | branch explosion, more bug sites | head and tail sentinels |
| 16 | 460: not updating `minf` | evicts the wrong key | `minf+1` on empty, `minf=1` on insert |
| 17 | 380: `del` before reassigning `pos[last]` | stale entry when removing the tail | assign, then delete |
| 18 | 208: no `'$'` marker | `search("app")` returns True | mark word ends |
| 19 | 211: recursing into `'$'` on a `.` | crash or wrong result | skip the marker key |
| 20 | 355: `remove` instead of `discard` | `KeyError` on a stray unfollow | use `discard` |

---

# Complexity summary

| Problem | Time | Space | Technique |
|---|---|---|---|
| 206 Reverse List | O(n) | O(1) iter / O(n) rec | three pointers |
| 92 Reverse List II | O(n) | O(1) | head insertion |
| 25 Reverse k-Group | O(n) | O(n/k) rec / **O(1)** iter | count then reverse |
| 141 / 142 Cycle | O(n) | O(1) | Floyd |
| 876 Middle | O(n) | O(1) | fast/slow |
| 234 Palindrome List | O(n) | O(1) | middle + reverse |
| 19 Remove Nth From End | O(n) 1 pass | O(1) | gap of n |
| 143 Reorder List | O(n) | O(1) | split+reverse+weave |
| 148 Sort List | O(n log n) | O(log n) | merge sort |
| 160 Intersection | O(m+n) | O(1) | two walkers |
| 21 Merge Two Lists | O(m+n) | O(1) | dummy |
| 2 Add Two Numbers | O(max(m,n)) | O(max(m,n)) | carry |
| 24 Swap Pairs | O(n) | O(1) | dummy |
| 328 Odd Even List | O(n) | O(1) | two chains |
| 61 Rotate List | O(n) | O(1) | ring + cut |
| 83 Remove Duplicates | O(n) | O(1) | conditional advance |
| 138 Copy Random List | O(n) | O(n) map / **O(1)** weave | interleave |
| **146 LRU Cache** | **O(1) all** | O(cap) | map + DLL |
| 460 LFU Cache | **O(1) all** | O(cap) | map + freq buckets |
| 380 RandomizedSet | **O(1) all** | O(n) | array + index map |
| 208 Trie | O(len) | O(chars) | nested dicts |
| 211 Add and Search Words | O(m) / O(26^d·m) | O(chars) | trie + DFS |
| 355 Twitter | O(1) post, O(k log k) feed | O(tweets) | lazy heap merge |
| 706 HashMap | O(1) avg | O(n) | separate chaining |

---

# Five sentences to have ready

1. **"I'll use a dummy head so the case where the head itself changes needs no special handling."**
2. **"Save `next` before you overwrite it — otherwise the rest of the list is unreachable."**
3. **"For LRU I need O(1) lookup and O(1) reordering, so it's a hash map from key to node plus a doubly-linked list; the node stores its own key so I can evict from the map."**
4. **"Floyd's phase two works because the meeting point is a multiple of the cycle length from the start, so a pointer restarted at the head meets the slow pointer exactly at the cycle entry."**
5. **"For the news feed I chose fan-out-on-read: posting is O(1) and the feed is assembled lazily. Fan-out-on-write makes reads O(1) but a celebrity post costs O(followers)."**

---

# A note on method

Every code block was executed. 97 checks: LeetCode's own examples plus randomized differential testing — 3,000 random lists for cycle detection at every possible cycle position, 3,000 for palindrome/reorder/rotate/remove-nth, 2,000 each for the recursive and iterative k-group reversals against a slice-based reference, **600 random 40-operation sequences for LRU against an `OrderedDict` reference**, 500 for RandomizedSet against a Python `set`, and 400 for the hash map against a `dict` with a deliberately small bucket count.

Two things execution corrected — **both were bugs in my test harness, not in the solutions**:
- My random generator for Add Two Numbers produced lists with leading zeros, which LeetCode's constraints forbid; it reported 186 false failures until fixed.
- My deep-copy check for LC 138 was an unreadable one-liner that crashed on the `None` terminator. I replaced it with an explicit `id()` comparison across both lists.

That distinction matters: when a differential test fails, the reference is as likely to be wrong as the solution, and you have to read both before concluding anything.

The verification script is `v_ll.py`.
