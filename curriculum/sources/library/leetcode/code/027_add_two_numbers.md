# Add Two Numbers

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/add-two-numbers
**Topics:** Linked List, Math, Recursion
**Main Pattern:** Lock-step traversal of two lists with a carry, building output behind a dummy head
**CSV Position:** 27
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

Two non-negative integers are handed to us as singly linked lists, one decimal digit per node,
stored **least significant digit first**. So `[2, 4, 3]` is the number 342, not 243. We must
add the two numbers and return the sum in the same representation: a new linked list, again
least significant digit first.

The details that actually change the code:

- **"Reverse order" is a gift, not an obstacle.** Schoolbook addition runs right to left —
  ones, then tens, then hundreds — and the lists are already stored in exactly that order. So
  a single forward walk of both lists visits the digits in the order addition needs them. No
  reversal, no stack, no length measurement. (The variant where digits are stored
  most-significant-first is a genuinely harder problem; see section 20.)
- **Each node holds one digit, `0 <= Node.val <= 9`.** That bounds the column sum at
  `9 + 9 + carry_in`, and it is what makes the carry a single bit rather than a general number.
- **Up to 100 nodes per list.** That is a 100-digit number, roughly `10^100`. A 64-bit integer
  tops out near `1.8 × 10^19`. The constraint is there specifically to punish "convert to an
  int, add, convert back" in any language without arbitrary-precision arithmetic.
- **Both lists are non-empty** (`[1, 100]` nodes), so we never have to handle `None` input —
  but the two lists can have very different lengths, and *that* is the case people mishandle.
- **No leading zeros**, except the number 0 itself, which is the single-node list `[0]`. In
  this reversed layout "no leading zeros" means *the last node* is non-zero unless the list is
  exactly `[0]`. Two consequences: `[0] + [0]` must return `[0]` and not an empty list, and our
  output must not carry redundant high-order zero nodes either.
- **The result is a new list.** Nothing says we may mutate the inputs, so the clean answer
  allocates fresh nodes.

What makes it Medium is not the arithmetic — it is the list plumbing. Three specific things
have to be right simultaneously: reading a node's value *before* advancing past it, treating an
exhausted list as an infinite supply of zeros rather than stopping, and emitting one final node
when a carry survives past the end of both lists.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the representation and confirm the direction — this is the one thing that, if you
   get it backwards, invalidates everything after.
2. Point out immediately that reverse order matches the direction of addition. That is the
   observation the whole solution hangs on and it costs you one sentence.
3. Note the size constraint and say out loud why you are *not* going to convert to an integer.
4. Do a tiny example by hand, ideally one with a carry.

Something you could actually say:

> "So each list is a number with the ones digit at the head. `[2, 4, 3]` is 342. Let me confirm
> that's right — head is least significant? Good.
> That's convenient, because addition also goes right to left, so walking both lists forward
> from the head gives me the digits in exactly the order I want them.
> I'll note the constraint first: 100 nodes means up to a 100-digit number. In Python I *could*
> reconstruct the integer and let bignums handle it, and I'll write that as a baseline because
> it's obviously correct — but it wouldn't survive in Java or C++ without BigInteger, and the
> problem is clearly designed to check that I can do the schoolbook version.
> `[2,4,3] + [5,6,4]`: 2+5 = 7, write 7. 4+6 = 10, write 0 carry 1. 3+4+1 = 8, write 8. Result
> `[7,0,8]`, which is 807 — and 342 + 465 is 807, so that checks out.
> The two things I'll be careful about are unequal lengths and a carry that survives past both
> lists, like 5 + 5 needing a second node."

---

# 3. Clarifying Questions

Only the ones the statement genuinely leaves open:

- Is the head the least significant digit? (Confirm it. The statement says so, but saying it
  back is how you catch a misread before you have written 20 lines against it.)
- May I mutate the input lists, or must the result be freshly allocated? (This decides whether
  the `O(1)`-extra-node variant in section 20 is on the table.)
- Can the numbers be negative? (Here no — "non-negative" — but a follow-up may relax it, and
  sign handling changes the algorithm from addition to compare-then-add-or-subtract.)
- Is the digit alphabet always base 10, or should the base be a parameter? (Costless to ask,
  and it sets up a one-line generalisation later.)

Do **not** ask whether the lists can be empty (`1 <= nodes`) or whether values can exceed 9
(`0 <= Node.val <= 9`) — the constraints answer both.

**Which constraints actually decide the algorithm:** the 100-node bound is the whole story. It
puts the operands past every fixed-width integer type, which is what rules out the
convert-add-convert baseline as a *general* answer and forces digit-by-digit addition. The
`0 <= Node.val <= 9` bound is what keeps the carry in `{0, 1}` — if node values could be
arbitrary integers the carry would itself be a multi-digit number and the loop body would
change. And "both lists non-empty" means the output always has at least one node, so we never
need a "what if the result is empty" branch.

---

# 4. What Should I Notice?

### "The digits are stored in reverse order"

This is the single most load-bearing sentence in the statement. Addition has a strict data
dependency: column `i` of the output needs the carry out of column `i - 1`, so you must process
columns from least significant to most significant. The lists hand you the digits in precisely
that order. Whenever the storage order of a data structure matches the dependency order of the
computation, you should expect a **single forward pass with constant state** — and you should
say so, because the interviewer wants to know you noticed rather than got lucky.

### "Each node contains a single digit"

Digits are bounded by 9, so the maximum column sum is `9 + 9 + 1 = 19`. The carry out is
`19 // 10 = 1`. It can never be 2. That single fact gives you a real invariant (`carry ∈ {0,1}`)
and, more practically, it guarantees the loop terminates: once both lists are exhausted, at
most one extra iteration can run, because that iteration's total is just the carry `1`, which
produces digit 1 and carry 0.

### The lists can have different lengths, and you cannot ask how long they are

A singly linked list gives you no length and no random access — the only legal moves are "read
`.val`" and "follow `.next`". So you cannot pad the shorter number in advance. The idiomatic
fix is to treat *an exhausted list as an infinite supply of zeros*: guard each side
independently with `if l1 is not None`, rather than looping `while l1 and l2` and then bolting
on a "copy the rest" phase. Two independent guards is fewer lines and has fewer places to be
wrong.

### 100 nodes ⇒ a 100-digit number

`10^100` is far beyond `int64`. The problem is engineered so that the obvious "just make it a
number" approach is *correct in Python and impossible in Java/C++*. Recognise this shape: when
a problem represents a number as a sequence of digits and caps the length well past 19, it is
asking for arbitrary-precision arithmetic implemented by hand.

### "Return the sum as a linked list"

We are *building* a list, not modifying one. Building a singly linked list front to back has a
famous wart: the first node is special, because there is no predecessor whose `.next` you can
set. The **dummy head** idiom removes that special case — allocate one throwaway node, append
everything after it uniformly, and return `dummy.next` at the end. Any time you see "return a
new linked list", reach for a dummy head before you write the loop.

### The carry outlives the input

`[5] + [5] = [0, 1]`: the output is *longer* than either input. So the loop cannot be driven by
the input lists alone — its continuation condition must include the carry. This is the bug that
gets written most often, and noticing it before coding is worth more than fixing it after.

---

# 5. Brute-Force Approach

## Intuition

Forget that the numbers are lists. Walk each list, reconstruct the integer it represents by
accumulating `digit × place_value`, add the two integers with the language's `+`, then
decompose the sum back into digits with repeated `divmod(·, 10)` and thread them into a new
list. Python's integers are arbitrary precision, so this is genuinely correct for any input
size.

The decomposition loop has to be a do-while: if the total is 0, a `while total:` loop body
never runs and we would return an empty list instead of `[0]`.

## Algorithm

1. `to_int(node)`: start `value = 0`, `place = 1`; walk the list, doing
   `value += node.val * place` then `place *= 10`. Return `value`.
2. `total = to_int(l1) + to_int(l2)`.
3. Create a dummy head and a `tail` pointer at it.
4. Repeat: `total, digit = divmod(total, 10)`; append a node holding `digit`; advance `tail`;
   stop once `total == 0`.
5. Return `dummy.next`.

## Python Code

```python
from typing import Optional


# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next


class Solution:
    def addTwoNumbers(self, l1: Optional[ListNode], l2: Optional[ListNode]) -> Optional[ListNode]:
        total = self.to_int(l1) + self.to_int(l2)

        # Rebuild the digits, least significant first. The do-while shape is what
        # makes a total of 0 produce [0] rather than an empty list.
        dummy = ListNode()
        tail = dummy
        while True:
            total, digit = divmod(total, 10)
            tail.next = ListNode(digit)
            tail = tail.next
            if total == 0:
                break

        return dummy.next

    def to_int(self, node: Optional[ListNode]) -> int:
        value = 0
        place = 1
        while node is not None:
            value += node.val * place
            place *= 10
            node = node.next
        return value
```

## Time Complexity

Let `m = len(l1)`, `n = len(l2)`, and `d = max(m, n) + 1` (the number of output digits).

Counted in *node visits* this is `O(m + n + d) = O(m + n)` — three passes. But that count is
misleading, because the arithmetic is not `O(1)`. By the time `to_int` reaches node `k`, both
`place` and `value` are `k`-digit integers, and multiplying or adding `k`-digit bignums costs
`Θ(k)` machine words. Summing `k = 1 … m` gives **Θ(m²)** word operations, and likewise `Θ(n²)`
for the second list and `Θ(d²)` for the `divmod` decomposition. So the honest bound is
**Θ((m + n)²) word operations**.

With `m = n = 100` that is on the order of `10^4` word operations — instant. The complexity is
not what kills this approach; the representation is.

## Space Complexity

**Θ(m + n)** auxiliary machine words, for the two reconstructed integers and the running
`place` value. That is on top of the `Θ(d)` output list, which is required regardless. Compare
with `O(1)` auxiliary for the carry loop.

## Why This Approach Is Too Slow / Not Ideal

The complexity is fine here; four separate things are wrong with it anyway, and they are worth
naming individually because each one is a different kind of objection:

1. **It does not survive a change of language.** A 100-digit operand overflows every
   fixed-width integer type. In Java or C++ this exact code silently produces garbage; you
   would have to reach for `BigInteger`, at which point you are using a library to solve the
   problem the interviewer asked you to solve. The problem statement's 100-node cap exists
   precisely to make this the wrong answer.
2. **It computes global information to answer a local question.** Output digit `i` depends only
   on input digit `i` of each list plus one carry bit. The baseline instead builds two complete
   100-digit values — an object whose size is the whole input — and then takes it apart again.
   That is the structural waste, and it is why the arithmetic went quadratic.
3. **It cannot stream.** Three passes are needed and the first two must complete before any
   output digit is known. The carry version emits output digit 0 after reading exactly one node
   from each list, so it works on lists that do not fit in memory or that arrive incrementally.
4. **It silently rewrites the answer's structure.** Round-tripping through an integer
   *normalises* the digit string. On the off-spec input `l1 = [1, 0, 0]` (a redundant
   representation of 1) and `l2 = [0]`, the baseline returns `[1]` while a digit-by-digit
   solution returns `[1, 0, 0]`. Both denote 1, but they are different lists. The problem's
   no-leading-zeros guarantee is what makes this difference invisible — take the guarantee away
   and the two approaches are no longer interchangeable.

A fifth, Python-specific gotcha if you write the string variant (`int("".join(...))`): since
CPython 3.11 there is a default 4300-digit ceiling on `int(str)` conversion, and exceeding it
raises `ValueError` unless you call `sys.set_int_max_str_digits`. It does not fire at 100
digits, but it is a real trap in the "just parse it" family of solutions.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Not a re-scan this time — a **re-derivation**. Look at what `to_int` produces on the way to its
answer: after `k` steps it holds the exact value of the low `k` digits. That is a running
partial result that already contains everything needed to emit output digit `k - 1`… and the
baseline throws it away, keeps only the final total, and then spends a third loop taking that
total back apart digit by digit with `divmod`.

So the same digit boundary is crossed three times: once when `place *= 10` shifts a digit into
position, once again for the other list, and once more when `divmod` shifts it back out. The
composition/decomposition is a round trip that cancels itself.

There is a second, subtler cost. `value += node.val * place` touches every word of a growing
integer, so the work per digit grows with position. Digit 0 costs one word operation; digit 99
costs a hundred. All of that is bookkeeping for a positional representation we did not need,
because we already *have* the digits — they are sitting in the nodes.

## What information do I wish I had?

> "When I'm standing at column `i` of both lists, I wish I could emit output digit `i`
> immediately, using nothing but the two digits in front of me plus a constant amount of state
> summarising everything to the right."

The question is whether such a constant-size summary exists. It does, and it is forced by how
decimal addition works: the only thing column `i - 1` can communicate to column `i` is whether
it overflowed. Because digits are capped at 9, the column sum is at most `9 + 9 + 1 = 19`, so
the overflow is at most 1. **One bit is a sufficient summary of the entire lower half of the
computation.** That is the whole insight, and it is worth stating in exactly those terms —
"the interface between adjacent columns is one bit wide."

The second wish is about output construction:

> "I wish appending the first node were no different from appending the fiftieth."

## What data structure or technique provides that?

Neither wish needs a data structure. They need two idioms.

**The carry variable.** A single integer, provably confined to `{0, 1}`, threaded through the
loop. It *is* the schoolbook algorithm; recognising that hand addition is already the optimal
streaming algorithm is the point. Concretely, `carry, digit = divmod(total, 10)` does both
halves of the column step in one expression — the digit to emit and the bit to pass on.

**The dummy head.** Allocate one throwaway node before the loop and keep a `tail` pointer on
it. Now every append is the identical two lines, `tail.next = ListNode(digit)` and
`tail = tail.next`, with no "is this the first node?" branch. At the end, `dummy.next` is the
real head. The alternative — special-casing the head with `if head is None: head = node else:
tail.next = node` — is four extra lines and a state variable, and it is where head/tail bugs
come from.

**Treating an exhausted list as zeros.** Rather than a `while l1 and l2` loop followed by two
clean-up loops, guard each side independently inside one loop. Three loops become one, and the
carry cannot be dropped between phases.

## What complexity does that remove?

- **Arithmetic:** `Θ((m + n)²)` word operations → `Θ(max(m, n))`. Each column does one addition
  of numbers below 20 and one `divmod` by 10 — all single-word, all `O(1)`, regardless of how
  long the lists are.
- **Auxiliary space:** `Θ(m + n)` machine words for the reconstructed integers → `O(1)`. The
  only live state is `carry`, `total`, `digit`, `tail` and `dummy`.
- **Passes:** three → one. The algorithm becomes streaming: output digit `i` is final the
  moment columns `0 … i` have been read.
- **Language dependence:** removed entirely. The same loop transliterates into Java or C++
  with no `BigInteger`, because no intermediate value ever exceeds 19.

That last point is the one to say out loud. The asymptotic win is real but modest at `d = 100`;
the portability win is categorical.

---

# 7. Optimal Approach

## Core Idea

Simulate long addition one column at a time. Keep a single `carry` bit. On each iteration take
the digit from `l1` if it still has one (else 0), the digit from `l2` if it still has one (else
0), add the carry, split the result with `divmod(total, 10)` into the digit to emit and the new
carry, and append a node. Keep going while **either** list still has nodes **or** the carry is
non-zero. Build the output behind a dummy head and return `dummy.next`.

## Why This Works

The loop is a direct simulation of the standard positional addition algorithm, so correctness
reduces to two claims.

- **Every column is processed exactly once, in increasing significance.** The `l1 = l1.next`
  and `l2 = l2.next` advances happen inside their own guards, so each side moves forward by
  exactly one node per iteration until it is exhausted, and then contributes 0 forever after.
  A missing high-order digit really is 0 — that is what "no leading zeros" means — so
  substituting 0 is not an approximation, it is the exact value.
- **The carry correctly transports the overflow.** `divmod(total, 10)` splits `total` into
  `(total // 10, total % 10)` with `total = 10 × carry_out + digit` and `0 ≤ digit ≤ 9`. That
  is exactly the positional identity that makes long addition valid.

## Invariant

**At the top of each iteration, let `k` be the number of columns already processed. Then:**

1. `carry ∈ {0, 1}`;
2. the `k` nodes already appended after `dummy` hold, least significant first, the low `k`
   digits of the true sum;
3. writing `A_k` and `B_k` for the numeric values of the low `k` digits of the two inputs, and
   `E_k` for the value spelled out by those `k` emitted nodes,
   `A_k + B_k = E_k + carry × 10^k`;
4. `l1` and `l2` point at column `k` of their lists, or are `None` if that list is shorter
   than `k + 1`.

Consequences that fall straight out:

- **Clause 1 bounds the carry.** `total ≤ 9 + 9 + 1 = 19`, so `total // 10 ≤ 1`, so the new
  carry is again in `{0, 1}`. The invariant is preserved, and the carry never needs to be a
  multi-digit quantity.
- **Clause 3 is why the trailing node is mandatory.** When both lists are exhausted at
  `k = max(m, n)`, the invariant says the true sum equals `E_k + carry × 10^k`. If `carry` is 1
  and we stopped now, we would return `E_k`, which is short by exactly `10^k`. Running one more
  iteration emits that `1` and restores `carry = 0`, at which point `E = A + B` exactly. The
  `or carry` in the loop condition is not defensive coding — it is the invariant telling you
  the algorithm is not finished.
- **Clause 1 also gives termination.** After both lists are exhausted, the next iteration's
  `total` is just `carry ≤ 1`, so `divmod(1, 10) = (0, 1)` drives the carry to 0 and the loop
  condition fails. At most one iteration ever runs past the longer list.

---

# 8. Step-by-Step Optimal Algorithm

1. Create `dummy = ListNode()`, a throwaway node, and set `tail = dummy`. Set `carry = 0`.
2. Loop while `l1 is not None` **or** `l2 is not None` **or** `carry` is non-zero.
3. &nbsp;&nbsp;Set `total = carry`.
4. &nbsp;&nbsp;If `l1 is not None`: add `l1.val` to `total`, **then** set `l1 = l1.next`.
5. &nbsp;&nbsp;If `l2 is not None`: add `l2.val` to `total`, **then** set `l2 = l2.next`.
6. &nbsp;&nbsp;Split with `carry, digit = divmod(total, 10)`.
7. &nbsp;&nbsp;Append: `tail.next = ListNode(digit)`, then `tail = tail.next`.
8. When the loop exits, return `dummy.next` — **not** `dummy`, which is the placeholder.

Two orderings are load-bearing. In steps 4 and 5, read the value *before* advancing the
pointer; swapping those two lines silently uses the next digit. In step 7, set `.next` before
moving `tail`; swapping those lines drops every node.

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
    def addTwoNumbers(self, l1: Optional[ListNode], l2: Optional[ListNode]) -> Optional[ListNode]:
        dummy = ListNode()      # placeholder so the first real node needs no special case
        tail = dummy
        carry = 0

        while l1 is not None or l2 is not None or carry:
            total = carry
            if l1 is not None:
                total += l1.val
                l1 = l1.next
            if l2 is not None:
                total += l2.val
                l2 = l2.next

            carry, digit = divmod(total, 10)
            tail.next = ListNode(digit)
            tail = tail.next

        return dummy.next
```

---

# 10. Optimal Complexity

## Time Complexity

Let `m = len(l1)` and `n = len(l2)`.

Each iteration consumes one node from at least one list, or is the single final carry
iteration. So the loop runs `max(m, n)` times, plus at most one more — the "plus one" happens
exactly when the final carry is 1, as in `[5] + [5]`. That gives `max(m, n) + 1` iterations at
most.

Every iteration does a fixed amount of work: at most two integer additions of values below 20,
one `divmod` by 10 on a value below 20 (single machine word, unlike the baseline's growing
bignums), one node allocation and three pointer assignments. All `O(1)`.

Total: **Θ(max(m, n))**, equivalently **Θ(m + n)** up to a factor of two. At the constraint
ceiling that is 101 iterations.

## Space Complexity

**O(1) auxiliary.** The live state is `dummy`, `tail`, `carry`, `total` and `digit` — five
variables, none of which grows with input size. There is no recursion, so no stack cost.

The returned list occupies `max(m, n)` or `max(m, n) + 1` nodes, i.e. **Θ(max(m, n))**, but
that is the required output, not working memory: the problem asks for a list of that length, so
no algorithm can do better. Distinguish the two out loud — "`O(1)` extra, `Θ(max(m, n))`
output" — because "`O(n)` space" is an imprecise answer that invites a follow-up.

---

# 11. Why Is This Optimal?

Yes, in both time and auxiliary space, and both directions have a real argument.

**Time is Ω(m + n).** Any correct algorithm must read every input digit. Suppose it returned
without reading digit `j` of `l1`. An adversary changes that digit to a different value; the
execution trace is identical because the algorithm never observed that node, so it produces the
same output — but the true sum has changed (changing digit `j` changes the value by a non-zero
multiple of `10^j`, and no other digit changed to compensate). So it is now wrong. Hence all
`m + n` digits must be read, and our `Θ(max(m, n))` iterations touching each node once matches
that bound up to a factor of two.

**Output size is Ω(max(m, n)).** The sum of an `m`-digit and an `n`-digit number has at least
`max(m, n)` digits, so any correct answer must allocate that many nodes. We allocate exactly
`max(m, n)` or `max(m, n) + 1` — never a wasted node, since we stop the instant both lists are
exhausted and the carry is clear.

**Auxiliary space is Θ(1),** which cannot be improved.

The one honest caveat: this analysis counts a single-digit addition as `O(1)`, which is right
on any real machine. If you insisted on a bit-complexity model, the total is `Θ((m + n) log 10)`
bit operations — still linear in the input size, and still optimal. The baseline's `Θ((m+n)²)`
is what a bit-complexity model exposes as genuinely worse, which is a nice thing to be able to
articulate when an interviewer pushes on "but isn't the Python version also linear?"

---

# 12. Correctness Reasoning

**Termination.** By invariant clause 1, `carry ∈ {0, 1}` always. Define the potential
`Φ = (nodes remaining in l1) + (nodes remaining in l2) + carry`. Every iteration either
consumes at least one node (strictly decreasing the first two terms) or, if both lists are
exhausted, computes `total = carry ≤ 1` and hence `carry_out = 1 // 10 = 0`, driving `Φ` to 0.
`Φ` is a non-negative integer that strictly decreases every iteration, so the loop halts —
after at most `max(m, n) + 1` iterations.

**Soundness — the emitted digits are the digits of `A + B`.** Induct on the invariant of
section 7. Base case `k = 0`: nothing has been emitted, `carry = 0`, and `A_0 + B_0 = 0 + 0`,
so clause 3 holds. Inductive step: assume `A_k + B_k = E_k + carry × 10^k`. Let `a` and `b` be
the digits at column `k` (0 if the list is exhausted, which is the true value of a missing
high-order digit). Then `A_{k+1} = A_k + a·10^k` and `B_{k+1} = B_k + b·10^k`. The iteration
computes `total = a + b + carry` and sets `carry' = total // 10`, `digit = total % 10`, so
`total = digit + 10·carry'`. Therefore

```
A_{k+1} + B_{k+1} = (E_k + carry·10^k) + (a + b)·10^k
                  = E_k + total·10^k
                  = E_k + digit·10^k + carry'·10^(k+1)
                  = E_{k+1} + carry'·10^(k+1)
```

which is clause 3 at `k + 1`. When the loop exits, both lists are exhausted and `carry = 0`,
so the identity reduces to `A + B = E`. The emitted list is exactly the sum.

**Every emitted value is a legal digit.** `digit = total % 10 ∈ [0, 9]` by construction, and
`total ≤ 19` keeps `carry' ≤ 1`, preserving clause 1.

**No leading zeros in the output.** Suppose the last emitted node were a redundant 0. Emitting
it required an iteration to run, which required `l1`, `l2` or `carry` to be live. It cannot be
the carry (the carry is always 1 when it drives an iteration, so that iteration emits 1). So a
list still had a node, and that node was the most significant digit of an input, which the
problem guarantees is non-zero unless the whole input is `[0]`. A non-zero digit plus anything
in `[0, 1]` cannot produce digit 0 without a carry out — and if it carried out, another
iteration follows and this is not the last node. The only remaining case is both inputs being
`[0]`, which correctly returns the single node `[0]`.

**The result is never `None` and never the dummy.** Both inputs are non-empty, so the loop
condition is true on entry and at least one node is appended. `dummy.next` is therefore a real
node.

**The inputs are not mutated.** `l1 = l1.next` rebinds a local name; no `.val` or `.next` field
of an input node is ever assigned. The verification script checks this explicitly.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Both numbers are zero | `[0] + [0]` → `[0]` | A `while total:` decomposition, or a loop driven only by `carry`, returns an empty list | Both lists are non-empty, so the loop condition is true on entry and runs exactly once, emitting `0` |
| Carry survives past both lists | `[5] + [5]` → `[0, 1]` | Loop condition `while l1 or l2` drops the final 1 and returns `[0]` | `or carry` keeps the loop alive for one more iteration |
| Carry ripples the whole way | `[9]*100 + [1]` → `[0]*100 + [1]` | Handling the carry once instead of re-testing every column | `carry` is recomputed and re-tested each iteration; termination proof bounds it at one extra step |
| Very unequal lengths | `[1, 2, 3, 4, 5] + [1]` → `[2, 2, 3, 4, 5]` | `l2.val` after `l2` becomes `None` → `AttributeError`; or `while l1 and l2` truncating the answer | Each side is guarded by its own `if ... is not None`, so an exhausted list contributes 0 |
| Same, arguments swapped | `[1] + [1, 2, 3, 4, 5]` | Code that only handles "`l1` is the longer one" | The two guards are symmetric — no assumption about which list is longer |
| Maximum constraints | 100 nodes of `9` plus 100 nodes of `9` → 101 nodes | 64-bit overflow in a compiled language; recursion depth in the recursive variant | No intermediate value exceeds 19; the iterative version uses no stack |
| Single node on both sides, no carry | `[2] + [3]` → `[5]` | Unconditionally appending a trailing node → `[5, 0]` | The trailing node is emitted only when `carry` is actually non-zero |
| Off-spec input with leading zeros | `[1, 0, 0] + [0]` | Assuming the digit-by-digit and integer-round-trip answers are interchangeable | The carry loop returns `[1, 0, 0]`, the baseline returns `[1]`; both denote 1, and the problem's guarantee is what makes this case unreachable |

---

# 14. Dry Run the Optimal Solution

`l1 = [2, 4, 3]` (= 342), `l2 = [5, 6, 4]` (= 465). Expected `[7, 0, 8]` (= 807).

| iter | l1.val | l2.val | carry in | total | digit | carry out | list after append |
| ---- | -----: | -----: | -------: | ----: | ----: | --------: | ----------------- |
| 1 | 2 | 5 | 0 | 7 | 7 | 0 | `[7]` |
| 2 | 4 | 6 | 0 | 10 | 0 | 1 | `[7, 0]` |
| 3 | 3 | 4 | 1 | 8 | 8 | 0 | `[7, 0, 8]` |
| — | `None` | `None` | 0 | — | — | — | loop condition false → return `dummy.next` |

A second trace that exercises both the unequal-length path and the trailing carry —
`l1 = [9, 9]` (= 99), `l2 = [1]` (= 1), expected `[0, 0, 1]` (= 100):

| iter | l1.val | l2.val | carry in | total | digit | carry out | list after append |
| ---- | -----: | -----: | -------: | ----: | ----: | --------: | ----------------- |
| 1 | 9 | 1 | 0 | 10 | 0 | 1 | `[0]` |
| 2 | 9 | *exhausted → 0* | 1 | 10 | 0 | 1 | `[0, 0]` |
| 3 | *exhausted → 0* | *exhausted → 0* | 1 | 1 | 1 | 0 | `[0, 0, 1]` |
| — | `None` | `None` | 0 | — | — | — | exit → `[0, 0, 1]` |

Iteration 3 is the one that only exists because of `or carry` in the loop condition. Delete
that clause and this trace stops after row 2, returning `[0, 0]` = 0 instead of 100.

---

# 15. How I Would Explain This While Coding

> "The lists are stored least-significant-first, which is the same direction addition runs, so
> I can do this in one forward pass with a single carry. I'm not going to reconstruct the
> integers — 100 digits is well past 64-bit, and I want a solution that ports.
> I'll start with a dummy head node. That's purely to avoid special-casing the first append:
> with a dummy, every node gets attached the same way and I return `dummy.next` at the end.
> Loop condition is `l1 or l2 or carry`. The `or carry` is the important one — 5 plus 5 has to
> produce two nodes even though both inputs have one, so the loop has to be able to outlive the
> input.
> Inside, I start `total` at the carry, then add each list's digit *if that list still has one*.
> Two independent `if`s rather than a `while l1 and l2` plus clean-up loops — an exhausted list
> is just a supply of zeros, which is exactly what a missing high-order digit means.
> Note I read `.val` before I advance the pointer; if I advance first I lose the digit I was
> about to use.
> `divmod(total, 10)` gives me the carry and the digit in one line. Digits are at most 9 each
> plus a carry of 1, so `total` is at most 19 and the carry out is always 0 or 1 — it can never
> be 2, which is why one variable suffices.
> Append, advance the tail, repeat. One pass, `Θ(max(m, n))` time, `O(1)` extra space beyond
> the output list."

---

# 16. How I Should Code It in an Interview

1. Write `dummy = ListNode()` and `tail = dummy` **first**, before the loop, and say why in one
   sentence. If you start with `head = None` you will spend three lines on a first-node branch
   and it will be the thing you get wrong.
2. Initialise `carry = 0` on its own line. It is the algorithm's only real state; give it
   prominence.
3. Write the loop condition **complete on the first try**: `while l1 is not None or l2 is not
   None or carry:`. Do not write `while l1 or l2:` and promise to fix it after — you will
   forget, and the interviewer will have watched you write a known bug.
4. `total = carry` first, then the two guarded additions. Starting from the carry rather than
   from 0 means you cannot forget to fold it in.
5. Use `carry, digit = divmod(total, 10)` rather than two separate `//` and `%` lines. One
   expression, no chance of computing the digit from an already-updated `total`.
6. Append with `tail.next = ListNode(digit)` then `tail = tail.next`, in that order.
7. `return dummy.next`.

Order-of-operations traps that actually bite here:

> **Read before you advance.** `total += l1.val` must come *before* `l1 = l1.next`. If you
> write the advance first, `l1.val` refers to the wrong node — or throws `AttributeError` when
> `l1` has become `None`.

> **`or carry` belongs in the loop condition, not in a post-loop `if`.** A trailing
> `if carry: tail.next = ListNode(carry)` happens to work here only because the carry is
> capped at 1 and one extra node suffices. Put it in the loop condition instead: it is the
> same length, it is correct by the invariant rather than by a numeric coincidence, and it
> generalises immediately if the base or the digit range changes.

> **Advance the tail *after* linking, never before.** `tail = tail.next; tail.next = node`
> writes past the end of the list and loses everything.

> **Return `dummy.next`, not `dummy`.** Returning the dummy prepends a spurious `0` — and
> since `[0, ...]` is a plausible-looking answer, this bug survives a casual eyeball check.
> Name the variable `dummy` (not `head`) so the final line reads as obviously correct.

> **Guard each list separately.** `if l1 is not None and l2 is not None` collapses the two
> guards into one and truncates the answer at the shorter list.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
l1 = [2,4,3], l2 = [5,6,4]      (342 + 465)
Expected: [7,0,8]
The happy path with one interior carry. Catches a reversed digit order (you'd get [8,0,7] or
a wrong value) and catches dropping the carry between columns.
```

```text
l1 = [5], l2 = [5]              (5 + 5)
Expected: [0,1]
The output is longer than either input. This is the `or carry` test — without that clause the
answer is [0], which is 0 instead of 10.
```

```text
l1 = [0], l2 = [0]
Expected: [0]
Catches any construction that only appends when a digit is non-zero, or that returns an empty
list / None when the total is 0.
```

```text
l1 = [1,2,3,4,5], l2 = [1]      (54321 + 1)
Expected: [2,2,3,4,5]
Very unequal lengths, no carry propagation. Catches `while l1 and l2` truncation and catches
an unguarded `l2.val` after l2 runs out. Run it with the arguments swapped too.
```

```text
l1 = [9,9,9,9,9,9,9], l2 = [9,9,9,9]   (9999999 + 9999)
Expected: [8,9,9,9,0,0,0,1]
Carry ripples through the tail of the longer list and then past the end of it. Catches a carry
that is only applied while both lists are alive, and catches an off-by-one in the final node.
```

```text
l1 = [9]*100, l2 = [9]*100
Expected: [8] + [9]*99 + [1]   (101 nodes)
Maximum constraints. In a fixed-width language this is the overflow test; in Python it is the
test that the output length is max(m,n)+1 and that nothing quadratic creeps in.
```

---

# 18. Common Interview Mistakes

- **Dropping the final carry.** Writing `while l1 or l2:` and returning without the extra node.
  `[5] + [5]` → `[0]`. The single most common failure on this problem.
- **Advancing a pointer before reading its value.** Produces answers that are subtly shifted by
  one digit and are painful to debug because the output *length* is still right.
- **Stopping at the shorter list.** `while l1 and l2` plus a forgotten clean-up phase. Even
  with the clean-up phase, people forget that the carry must keep flowing into it.
- **Returning `dummy` instead of `dummy.next`,** prepending a phantom leading digit.
- **Converting to `int` and calling it done** without acknowledging that this only works
  because Python has bignums. If you present it, present it as the baseline and immediately say
  why the 100-node constraint rules it out elsewhere — otherwise it reads as not having
  understood the point of the problem.
- **Building the output list backwards** by prepending each new node to the head. That produces
  the digits in the wrong order for this representation. (It is exactly the right technique for
  the most-significant-first variant — see section 20 — which is why people mix them up.)
- **Assuming the carry can exceed 1** and writing `total // 10` into a loop, or worrying about
  it. With single digits it is provably 0 or 1; say so and move on.
- **Reusing input nodes without being asked, then claiming `O(1)` space.** Writing the sum into
  `l1`'s nodes does save allocations, but it mutates the caller's data. If you do it, say you
  are doing it and get agreement first.
- **Recursing without mentioning the stack.** The recursive version is elegant and one frame
  per digit; at 100 digits that is fine, but you should be the one to raise that it would blow
  up at 10⁵ digits, not the interviewer.
- **Saying "`O(n)` space"** without separating output from auxiliary. The right phrasing is
  "`O(1)` extra, plus the `Θ(max(m, n))` output that the problem requires".

---

# 19. Pattern Recognition

## Main Pattern

**Lock-step traversal of two sequences with a constant-size carried state, emitting into a new
list built behind a dummy head.**

## What clues should make me think of it?

- Two sequences are consumed **in the same direction at the same rate**, and the storage order
  already matches the order the computation needs.
- Output element `i` depends on input element `i` of each sequence plus a **bounded amount of
  state** from the previous step. Whenever you can prove the inter-step interface is
  constant-size (here: one bit, because digits are ≤ 9), a streaming one-pass solution exists.
- The sequences may have **different lengths**, and the natural fix is to treat the exhausted
  one as supplying an identity element (0 for addition) rather than to branch into a separate
  phase.
- The answer is **a new linked list**, which is the standing signal for the dummy-head idiom.
- The output can be **longer than either input**, so the loop cannot be driven by the inputs
  alone.

## When should I NOT use this pattern?

- When the storage order is **opposite** to the dependency order. Most-significant-first digits
  (LeetCode 445) break the lock-step directly — you need stacks, a reversal, or recursion with
  length alignment first.
- When the carried state is **not bounded**. Multiplying two digit lists cannot be done this
  way: column `i` of the product depends on `Θ(i)` pairs of input digits, so the state is not
  constant and you need `Θ(m·n)` schoolbook multiplication or Karatsuba.
- When you need **random access or backtracking** over the sequences. A singly linked list only
  goes forward; if the algorithm needs to look back, convert to an array or use a stack first.
- When the sequences must be **aligned by key** rather than by position (merging two sorted
  lists by value, joining two streams). Then it is a comparison-driven merge, not a positional
  lock-step — you advance one side or the other, not both.

## Related pattern

**Merge Two Sorted Lists** shares the exact same skeleton — dummy head, `tail` pointer, two
input pointers, one loop, `return dummy.next` — with two differences: the advance is chosen by
comparison instead of unconditional, and there is no carried state. If you can write one you
can write the other, and saying that out loud shows you are recognising a reusable skeleton
rather than a memorised solution.

The broader family is **streaming folds with `O(1)` carried state**: run-length encoding,
binary addition in a ripple-carry adder, and prefix-sum-style scans all have the same shape —
read forward, keep a bounded summary of everything behind you, emit as you go.

---

# 20. Interview Follow-Ups

**"What if the digits were stored most significant first?"**
That is LeetCode 445, and it is the natural follow-up. Now the storage order opposes the
dependency order, so you need to get to the least significant digits first. Three options:
(a) reverse both lists, run this exact algorithm, reverse the result — `O(1)` extra space but
it mutates the inputs; (b) push both lists onto stacks and pop — `O(m + n)` space, no mutation,
and the cleanest to write under pressure; (c) recurse to the end and add on the way back up,
which requires aligning lengths first by padding the shorter side. Also note that with stacks
you build the result by **prepending** each new node to the front, which is why that technique
belongs to 445 and not here.

**"Can you do it without allocating a new list?"**
Yes, if mutation is allowed. Walk the longer list (or `l1`, extending it if needed) and write
each digit back into the node you just read. That drops allocation to at most one node for the
final carry. Confirm with the interviewer first — silently destroying the caller's input is a
correctness bug in production even when it passes the tests.

**"What if the numbers can be negative?"**
Addition alone no longer suffices. Compare magnitudes first (longer list wins; on equal lengths
compare digits from the most significant end, which means a backwards walk), then either add or
subtract-with-borrow, and attach the sign of the larger magnitude. The borrow loop mirrors the
carry loop exactly: `if digit < 0: digit += 10; borrow = 1`. The extra work is entirely in the
comparison and in stripping the leading zeros that subtraction can create.

**"What if it's not base 10?"**
Replace both `10`s with a `base` parameter: `carry, digit = divmod(total, base)`. Nothing else
changes, and the carry stays in `{0, 1}` for any base as long as digits are capped at
`base - 1`. This is a good moment to mention that the algorithm is literally a ripple-carry
adder — the same circuit, in software.

**"Add `k` numbers instead of two."**
Keep `k` pointers and sum all the live digits per column. The carry is no longer a bit: with
`k` digits of at most 9 plus the incoming carry, the column total is under `9k + carry`, so the
carry is bounded by `k - 1` and needs a full integer. The loop shape is unchanged; only the
claim "`carry ∈ {0,1}`" has to be retired. This is a nice probe of whether you understood *why*
the carry was a bit rather than memorising that it was.

**"Do it recursively."**
See section 21. Worth doing if asked, worth flagging the `Θ(max(m, n))` stack depth
unprompted.

**"What if the lists are 10⁶ nodes long?"**
The iterative version is unchanged and still `O(1)` space. The recursive version dies on
`RecursionError` at CPython's default 1000-frame limit — a concrete reason to prefer iteration
that is worth naming rather than hand-waving about "recursion overhead".

---

# 21. Alternative Optimal Approach

**Recursion**, which the topic list explicitly calls out.

The structure is a clean induction: the sum of two lists starting at `a` and `b` with an
incoming carry is a node holding `(a.val + b.val + carry) % 10`, whose tail is the sum of the
rest of the lists with the new carry. The base case is the mirror image of the iterative loop
condition — stop when both lists are exhausted **and** the carry is clear.

```python
from typing import Optional


# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next


class Solution:
    def addTwoNumbers(self, l1: Optional[ListNode], l2: Optional[ListNode]) -> Optional[ListNode]:
        return self.add(l1, l2, 0)

    def add(self, a: Optional[ListNode], b: Optional[ListNode], carry: int) -> Optional[ListNode]:
        # Base case: nothing left to read and nothing left to carry.
        if a is None and b is None and carry == 0:
            return None

        total = carry
        if a is not None:
            total += a.val
        if b is not None:
            total += b.val

        carry, digit = divmod(total, 10)
        node = ListNode(digit)
        node.next = self.add(a.next if a else None,
                             b.next if b else None,
                             carry)
        return node
```

- Time: **Θ(max(m, n))** — one frame per output digit, `O(1)` work in each. Identical to the
  iterative version.
- Space: **Θ(max(m, n))** call-stack frames, versus `O(1)` for the loop. This is the whole
  trade.

What it buys: the dummy head disappears. Because each call *returns* its node rather than
appending to a shared tail, there is no "first node is special" problem to solve, and the
`return None` base case terminates the list automatically. The three-way base-case condition is
also a very direct restatement of the iterative loop condition, which makes the correspondence
between the two versions obvious.

What it costs: `Θ(max(m, n))` stack depth. At 100 digits that is safely inside CPython's
default 1000-frame limit, but the iterative version has no such ceiling and is what you should
present as the primary answer. Python also has no tail-call optimisation, and note that this
function is not tail-recursive anyway — the recursive call's result is assigned to `node.next`
before returning, so there is real work after the call.

A third variant worth *mentioning* but not writing: mutate `l1` in place, reusing its nodes for
the answer and extending it if `l2` is longer. It reaches `O(1)` allocations but destroys the
input; see section 20.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** One forward pass over both lists in lock-step, carrying a single bit, appending
behind a dummy head
**Brute Force:** Reconstruct both integers with `digit × place`, add them, decompose the total
back into nodes with repeated `divmod(·, 10)`
**Brute Time:** Θ((m + n)²) word operations — `value` and `place` grow into multi-digit bignums,
so per-digit cost grows with position
**Bottleneck:** It materialises the whole 100-digit number to answer a question that is purely
local, and it only works at all because Python has arbitrary-precision integers
**Key Insight:** The interface between adjacent columns is **one bit wide** — digits ≤ 9 means
`total ≤ 9 + 9 + 1 = 19`, so the carry is always 0 or 1, and reverse storage order already
matches addition's right-to-left dependency
**Optimal Algorithm:** `while l1 or l2 or carry:` → `total = carry` + each live digit →
`carry, digit = divmod(total, 10)` → append node → `return dummy.next`
**Optimal Time:** Θ(max(m, n)) — at most `max(m, n) + 1` iterations, each O(1)
**Optimal Space:** O(1) auxiliary, plus the Θ(max(m, n)) output list the problem requires
**Invariant:** `carry ∈ {0, 1}`, and after `k` columns the emitted digits `E_k` satisfy
`A_k + B_k = E_k + carry × 10^k`
**Main Edge Case:** `[5] + [5]` → `[0, 1]` — the output is longer than either input, so the
loop must be able to outlive both lists
**Main Coding Trap:** `or carry` in the loop condition; read `.val` **before** `l1 = l1.next`;
return `dummy.next`, not `dummy`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories and no Python,
notebook or other implementation files. A search by problem title ("Add Two Numbers"), by
LeetCode slug (`add-two-numbers`), by normalised filename (`027_add_two_numbers`,
`add_two_numbers`) and by folder name found nothing.

If an implementation appears here later, the four things to check it against are: (a) does the
loop condition include the carry, so `[5] + [5]` returns two nodes; (b) is `.val` read before
the pointer advances, and is each list guarded independently so `[1,2,3,4,5] + [1]` neither
crashes nor truncates; (c) does it return `dummy.next` rather than the placeholder node; and
(d) does it avoid reconstructing the integers, so the logic would still be correct transcribed
into a language without arbitrary-precision integers.
