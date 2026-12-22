# Palindrome Linked List

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/palindrome-linked-list
**Topics:** Linked List, Two Pointers, Stack, Recursion
**Main Pattern:** Fast/slow midpoint + in-place reversal of the second half
**CSV Position:** 62
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are handed `head`, the first node of a **singly** linked list. We must return `True` if the
sequence of values reads the same left-to-right as it does right-to-left, and `False` otherwise.

The details that actually shape the code:

- **Singly linked.** Each node has `val` and `next`. There is no `prev` pointer, no index, no
  stored length. You can move forward and only forward, and once you have moved past a node you
  cannot get back to it without starting again from `head`.
- A palindrome check is inherently a **two-ended** comparison: position `0` against position
  `n-1`, position `1` against position `n-2`, and so on. The data structure gives you one end
  cheaply and the other end not at all. **That mismatch is the entire problem.** In an array
  this question is four lines and nobody would ask it.
- Constraints: `1 <= number of nodes <= 10^5`, `0 <= Node.val <= 9`. So the list is never empty
  on LeetCode, values are single digits, and `n` is large enough that both `O(n²)` time and
  `O(n)` recursion depth are real failures rather than theoretical ones.
- **The follow-up is the actual question**: *"Could you do it in `O(n)` time and `O(1)` space?"*
  The `O(n)`-space answer is a warm-up that any candidate produces in a minute. If you stop
  there you have answered the easy half.

There is also an unstated question hiding in the `O(1)`-space requirement: **are you allowed to
modify the list?** Every known `O(n)`-time / `O(1)`-space method rewires the `next` pointers.
Whether you must put them back afterwards is a design decision, and raising it is one of the
better things you can do in this interview.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, stressing **singly** linked — that is the constraint that makes it non-trivial.
2. Say out loud why an array makes this trivial, so the interviewer knows you have identified
   the missing capability (backward movement) rather than the missing algorithm.
3. Ask the one clarifying question that changes the code: may I mutate the list, and if so must
   I restore it?
4. Give the `O(n)`-space baseline immediately, then say you expect to be asked for `O(1)`.

Something you could actually say:

> "So it's a singly linked list and I need to know whether the values are a palindrome. The
> awkward part is that a palindrome check wants to compare the front against the back, and a
> singly linked list only lets me walk forwards — I can't step backwards from the tail.
> The easy fix is to copy all the values into an array and run the normal two-pointer check;
> that's `O(n)` time and `O(n)` space. I'm guessing you'll want the `O(1)`-space version, which
> means I have to get backward traversal some other way — the standard trick is to physically
> reverse the second half of the list in place. Before I do that: am I allowed to modify the
> list? And if I am, do you want it back in its original shape when I return?"

That last question is worth asking even if the answer is "don't care", because it shows you
noticed that the elegant solution has a side effect.

---

# 3. Clarifying Questions

- **May I mutate the list?** If not, the `O(1)`-space solution is off the table and the honest
  answer becomes "`O(n)` space or `O(n²)` time, pick one".
- **If I mutate it, must the list be back to normal when I return?** Restoring costs one more
  reversal — the same `O(n/2)` pointer writes — and no extra memory.
- **Can anything else be reading this list while I run?** If yes, the temporary mutation is
  unsafe no matter how carefully I restore it, and I should copy instead.
- **Is the list guaranteed acyclic?** The constraints imply a proper list, but a `fast` pointer
  in a cyclic list never terminates, so it is worth a sentence.
- **Is a length or tail pointer available on the container?** If the caller already knows `n`,
  the midpoint step becomes a simple counted walk and the fast/slow trick is unnecessary.
- **Should this handle an empty list (`head is None`)?** The constraints say at least one node,
  but the parameter type is `Optional[ListNode]`, so I will guard it anyway.

**Which constraints decide the algorithm:** `n` up to `10^5` is the number that matters twice.
It rules out the `O(1)`-space naive approach (walking from the head to reach index `i` and index
`n-1-i` for every `i` is about `n²/2 ≈ 5×10^9` pointer hops), and it rules out plain recursion
(depth `10^5` against Python's default recursion limit of 1000 — a `RecursionError`, not a
slowdown). The `0..9` value range does *not* buy anything, and noticing that it does not is
itself useful: a palindrome is a statement about order, and no amount of counting digits can
decide order.

---

# 4. What Should I Notice?

### "Singly linked" is the missing capability, not a missing algorithm

The algorithm for palindromes is not in doubt — compare `i` with `n-1-i`. What is missing is the
ability to *reach* `n-1-i`. So the whole design space collapses to one question: **how do I get
backward traversal?** There are exactly three ways:

1. Copy the values into something with random access (a list) — costs `O(n)` memory.
2. Push values onto a stack while going forwards and pop them on the way back — still `O(n)`
   memory, just spelled differently.
3. Physically flip the `next` pointers so that "forwards" *becomes* "backwards" — costs `O(1)`
   memory and a temporary mutation.

Options 1 and 2 are the same idea; option 3 is the follow-up's answer. Framing it this way in
the interview is much stronger than producing the reversal trick out of nowhere.

### "`O(1)` space" on a linked-list problem almost always means "rewire pointers"

An array problem with an `O(1)`-space requirement usually means two pointers or arithmetic
encoding. A **linked list** problem with an `O(1)`-space requirement nearly always means
*reuse the nodes you already have* — reverse a section, relink it, splice it. The nodes are the
only memory you are allowed to touch, so the trick has to live in the `next` fields.

### The comparison is two-ended, so I need the middle

Reversing the whole list is useless (a reversed palindrome is still a palindrome; a reversed
non-palindrome is still a non-palindrome — you have learned nothing, and you have destroyed the
original order you needed to compare against). You need to reverse **exactly one half**, which
means you first need to find the midpoint — and you want that in one pass, without computing the
length first. That is precisely what a **fast/slow pointer pair** does.

### A frequency count cannot possibly work here

It is tempting to reach for the "at most one value with an odd count" rule. That rule answers
*"can these values be rearranged into a palindrome?"*, which is a different question.
`[1, 2, 1, 2]` has counts `{1: 2, 2: 2}` — perfectly balanced — and is not a palindrome. Any
solution built on a `Counter` is wrong for this problem, and being able to produce that
counterexample instantly is worth more than the solution itself.

### `n` up to `10^5` kills two of the "obvious" approaches

The `O(n²)` re-walk is `5×10^9` steps. The clean recursive version needs `10^5` stack frames.
Both of these are things a candidate reaches for naturally, so the constraint is not decoration
— it is the interviewer pre-rejecting two answers.

---

# 5. Brute-Force Approach

## Intuition

The only thing standing between us and a four-line solution is that we cannot walk backwards.
So build something we *can* walk backwards in: traverse once, copying every value into a Python
list, and then run the ordinary array palindrome check with two indices closing in from both
ends.

## Algorithm

1. Walk the list from `head`, appending each `node.val` to a list `values`.
2. Set `left = 0` and `right = len(values) - 1`.
3. While `left < right`: if `values[left] != values[right]` return `False`; otherwise move
   `left` forward and `right` backward.
4. If the loop finishes without a mismatch, return `True`.

## Python Code

```python
from typing import Optional


# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next


class Solution:
    def isPalindrome(self, head: Optional[ListNode]) -> bool:
        values = []
        node = head
        while node is not None:
            values.append(node.val)
            node = node.next

        left, right = 0, len(values) - 1
        while left < right:
            if values[left] != values[right]:
                return False
            left += 1
            right -= 1

        return True
```

## Time Complexity

**O(n).** The copying loop visits each of the `n` nodes once and does one `append`, which is
amortised `O(1)`. The comparison loop moves `left` up and `right` down by one each iteration and
stops when they meet, so it runs at most `n/2` times. Total: `n + n/2 = 1.5n` steps, i.e. `Θ(n)`.

## Space Complexity

**O(n).** The `values` list holds all `n` integers. Nothing else scales.

## Why This Approach Is Too Slow / Not Ideal

Be precise here, because the usual sentence ("it's too slow") is **false** for this problem. This
brute force is already **time-optimal** — you cannot beat `Θ(n)`. The waste is entirely in
*space*: we duplicate data that is already sitting in memory, into a second container, for the
sole purpose of gaining an ability (indexing backwards) that the original container lacks. For
`10^5` nodes that is an extra `10^5`-slot Python list — roughly 800 KB of pointers on top of the
nodes themselves. If you chose a linked list in the first place because you could not afford to
materialise the data contiguously, this solution defeats the point.

There is a second, dumber baseline that fixes the space and breaks the time — worth having in
your pocket, because contrasting the two is what motivates the real answer:

```python
from typing import Optional


# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next


class Solution:
    def isPalindrome(self, head: Optional[ListNode]) -> bool:
        length = 0
        node = head
        while node is not None:
            length += 1
            node = node.next

        for i in range(length // 2):
            front = head
            for _ in range(i):
                front = front.next
            back = head
            for _ in range(length - 1 - i):
                back = back.next
            if front.val != back.val:
                return False

        return True
```

This uses `O(1)` extra space and takes `O(n²)` time: for the `i`-th pair it re-walks `i` steps to
reach the front node and `n-1-i` steps to reach the back node, so every pair costs a full
traversal. Summed over `n/2` pairs that is about `n²/2` pointer dereferences — `5×10^9` at the
maximum input.

So the two obvious solutions each blow exactly one budget. **That framing is the setup for
section 6:** the interesting question is whether the two budgets are genuinely in tension, or
whether we can have both.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Look at the `O(n²)` version, because that is the one with visible repetition. To compare the
pair at distance `i` from the ends, it walks from `head` twice — once for `i` steps and once for
`n-1-i` steps. Then for the pair at distance `i+1` it throws all of that away and walks from
`head` again. The list is traversed `n/2` times, and each traversal rediscovers the same
positions the previous one already stood on. Nothing about the structure is remembered between
iterations.

The array version has no repeated *time*; its waste is a duplicated *representation*. We build a
second copy of the data whose only added value over the original is that its elements can be read
in reverse. We are paying `n` words of memory to buy one property: backward traversal.

Both baselines are therefore failing for the same underlying reason — **we do not have a cheap
way to move backwards, and we keep paying for it, either in time or in memory.**

## What information do I wish I had?

> "When I am standing on the `k`-th node from the front, I wish I could also be standing on the
> `k`-th node from the back — and I wish advancing both by one step were `O(1)`, without me
> having stored all `n` values."

Break that wish into two smaller ones, because they have two different answers:

1. *"I wish I knew where the middle is, in one pass, without first computing the length."*
2. *"I wish the second half could be traversed backwards, using memory I already own."*

## What data structure or technique provides that?

**Wish 1 — fast/slow pointers.** Start two pointers at `head`. Move `slow` one node per step and
`fast` two nodes per step. When `fast` runs out of list, `slow` has covered exactly half the
distance, so it is at the midpoint. This is the tortoise-and-hare idea used for cycle detection,
repurposed: the ratio of speeds, not the cycle, is what we are exploiting. One pass, two
variables, no length pre-computation.

**Wish 2 — in-place reversal.** The classic three-pointer reversal (`previous`, `node`,
`following`) walks a chain and flips each `next` to point at the node before it. It allocates
nothing: the "memory" it uses is the `next` fields that already exist. After reversing the
segment after the midpoint, the old tail becomes the head of that segment, and walking *forward*
from it visits the original nodes in *reverse* order — which is exactly the backward iterator we
wished for.

Put those together and the palindrome check becomes two ordinary forward walks, one starting at
`head` and one starting at the reversed second half's new head, marching toward each other.

**Why nothing cheaper exists.** We are not going to beat `Θ(n)` time — see section 11 — so the
only thing left to optimise was space, and reversal is the standard way to buy structure without
buying memory in a linked list.

## What complexity does that remove?

It removes the `O(n)` auxiliary array **without** paying for it in time:

| Phase | Work |
| ----- | ---- |
| Find the midpoint | `slow` takes `⌊(n-1)/2⌋` steps, `fast` twice that → `~1.5n` pointer moves |
| Reverse the second half | `⌊n/2⌋` iterations, three pointer writes each |
| Compare | at most `⌊n/2⌋` value comparisons |
| Restore | `⌊n/2⌋` iterations again |

Roughly `2.5n` pointer operations in total — a slightly larger constant than the array copy, but
the same `Θ(n)` class, with `O(1)` extra memory. So we did not trade time for space; we improved
space and kept time. That is unusual and worth saying out loud.

The price is not zero: **the price is mutation.** For the duration of the call, the list is not a
valid copy of its former self. That is the cost the array version does not pay, and it is why the
restore step exists.

---

# 7. Optimal Approach

## Core Idea

Four phases, each a small standard routine you have written before:

1. **Split.** Use fast/slow pointers to land `slow` on the last node of the first half.
2. **Reverse.** Reverse the chain starting at `slow.next` in place; call its new head
   `second_half`.
3. **Compare.** Walk `left` forward from `head` and `right` forward from `second_half`, comparing
   values, until `right` runs out. Record the verdict; do not return yet.
4. **Restore.** Reverse `second_half` back and reattach it to `slow.next`. Now return the verdict.

## Why This Works

After phase 2, walking forward from `second_half` visits the original nodes in reverse order:
`second_half` is the original tail, then the original second-to-last node, and so on. Meanwhile
`head` still gives the original forward order. So we have manufactured exactly the two-ended
iterator that the array version got for free, and the comparison is the same one an array would
do.

The split point is chosen so the second half is **never longer** than the first:

- For even `n`, `slow` ends on index `n/2 - 1`, so both halves have `n/2` nodes.
- For odd `n`, `slow` ends on the exact middle node `(n-1)/2`, the first "half" has `(n+1)/2`
  nodes and the second has `(n-1)/2`.

Because the second half is the shorter side, driving the comparison loop with `while right is not
None` compares every pair exactly once and simply never touches the middle node when `n` is odd —
which is correct, since a palindrome puts no constraint at all on its central element.

## Invariant

**Phase 1 (midpoint).** Before each iteration, `slow` is at index `k` and `fast` is at index
`2k` for the same `k`, starting at `k = 0`. The guard `fast.next is not None and fast.next.next
is not None` continues only while index `2k+2` exists. The loop therefore exits at
`k = ⌊(n-1)/2⌋`, and the sublist strictly after `slow` contains exactly `⌊n/2⌋` nodes.

**Phase 2 (reversal).** At the top of each iteration of `reverse`, `previous` is the head of the
already-flipped prefix, `node` is the head of the untouched remainder, and together they contain
every node of the segment exactly once, each appearing in exactly one of the two chains.

**Phase 3 (comparison).** Before the `(k+1)`-th comparison, `left` is the *original* node at
index `k`, `right` is the *original* node at index `n-1-k`, and every pair `(j, n-1-j)` for
`j < k` has already been found equal.

**Phase 4 (restoration).** `second_half` is never advanced during phase 3 — only the throwaway
`right` moves — so at the end it still points at the head of the reversed segment regardless of
whether we broke out early. Reversing that chain again yields the original segment order, and
assigning it to `slow.next` re-links the halves. Every `next` pointer ends up where it started.

---

# 8. Step-by-Step Optimal Algorithm

1. If `head is None` or `head.next is None`, return `True`. A zero- or one-node list is a
   palindrome and needs no work. (The main algorithm actually survives `n = 1` unaided — the
   reversal of `None` is `None` and the compare loop runs zero times — but the guard documents
   the intent and protects against a `None` head.)
2. Set `slow = head` and `fast = head`.
3. While `fast.next is not None` **and** `fast.next.next is not None`: advance `slow` by one node
   and `fast` by two. When this ends, `slow` is the last node of the first half.
4. Call the reversal helper on `slow.next` and store the result in `second_half`. Keep this
   variable untouched from now on — it is the handle you need in step 7.
5. Set `result = True`, `left = head`, `right = second_half`.
6. While `right is not None`: if `left.val != right.val`, set `result = False` and `break`;
   otherwise advance both `left` and `right` by one node.
7. Reverse `second_half` again and assign the result to `slow.next`, re-joining the two halves.
8. Return `result`.

The reversal helper itself:

1. Set `previous = None`.
2. While `node is not None`: remember `following = node.next`; point `node.next` at `previous`;
   move `previous = node` and `node = following`.
3. Return `previous`, which is the new head.

The one thing to get right in step 6 is that a mismatch **sets a flag and breaks**; it does not
return. Returning from inside the loop is what skips step 7 and leaves the caller with a broken
list.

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
    def isPalindrome(self, head: Optional[ListNode]) -> bool:
        if head is None or head.next is None:
            return True

        # 1. Walk to the end of the first half. When the loop stops, `slow` is
        #    the last node of the first half (even n) or the exact middle node
        #    (odd n) -- either way, everything after `slow` is the second half.
        slow, fast = head, head
        while fast.next is not None and fast.next.next is not None:
            slow = slow.next
            fast = fast.next.next

        # 2. Reverse the second half in place.
        second_half = self.reverse(slow.next)

        # 3. Compare. The second half is never longer than the first, so it is
        #    the side that decides when to stop; an odd middle is simply skipped.
        result = True
        left, right = head, second_half
        while right is not None:
            if left.val != right.val:
                result = False
                break
            left = left.next
            right = right.next

        # 4. Put the list back the way we found it before returning.
        slow.next = self.reverse(second_half)
        return result

    def reverse(self, node: Optional[ListNode]) -> Optional[ListNode]:
        previous = None
        while node is not None:
            following = node.next
            node.next = previous
            previous = node
            node = following
        return previous
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n).** Count the pointer operations phase by phase. Phase 1 advances `slow` `⌊(n-1)/2⌋` times
and `fast` twice as often, so about `1.5n` dereferences. Phase 2 iterates once per node of the
second half — `⌊n/2⌋` iterations, three pointer assignments each. Phase 3 does at most `⌊n/2⌋`
comparisons and `n` pointer advances. Phase 4 repeats phase 2's `⌊n/2⌋` iterations. Every node is
touched a bounded number of times (at most four), so the total is `Θ(n)` with a constant factor
of roughly 2.5 — larger than the array copy's constant, identical in class.

## Space Complexity

**O(1).** The live variables are `slow`, `fast`, `second_half`, `left`, `right`, `result` in the
main method and `previous`, `node`, `following` in the helper — nine references, independent of
`n`. There is no recursion, so no stack growth.

The precise claim is **O(1) auxiliary** space: we do use scratch storage, but the scratch storage
is the input's own `next` fields, borrowed and returned. If the interviewer's definition of
`O(1)` space forbids touching the input at all, this solution does not qualify and you should say
so rather than let it slide.

---

# 11. Why Is This Optimal?

**Time is optimal, with a defensible lower bound.** Any correct algorithm must read the value of
every node. Suppose an algorithm returns an answer without inspecting node `k`'s value. Take a
list that is a palindrome; an adversary changes node `k`'s value to any of the other nine legal
digits, producing a non-palindrome (for `n ≥ 2` and `k` not the middle of an odd list, changing
one element always breaks the symmetry). The algorithm cannot distinguish the two inputs and must
answer the same for both, so it is wrong on one of them. Hence `Ω(n)` reads are necessary, and
this algorithm is `Θ(n)`.

**Space is optimal, conditionally.** `O(1)` auxiliary space cannot be beaten. But the honest
statement is that we only reach it because we are permitted to **mutate** the input. For a
genuinely read-only singly linked list with `O(1)` working memory, no method is known that runs
in `O(n)` time — the choices collapse back to `O(n)` space (copy or stack) or `O(n²)` time
(re-walking). So the correct claim is: *optimal in both time and space **given permission to
rewire the list**,* and that permission is the assumption to state out loud.

---

# 12. Correctness Reasoning

**It terminates.** Every loop advances a pointer strictly forward along a finite, acyclic chain:
phase 1 advances `fast` by two, phases 2 and 4 advance `node` by one along a segment of fixed
length, phase 3 advances `right` by one along a segment of fixed length. None of them can revisit
a node, so all four are bounded by `n` iterations.

**Phase 1 lands on the right node.** By the phase-1 invariant, `slow` sits at index `k` whenever
`fast` sits at index `2k`. The guard requires indices `2k+1` and `2k+2` to exist, so the last
iteration is the largest `k` with `2k+2 ≤ n-1`, giving a final `slow` index of `⌊(n-1)/2⌋`. For
`n = 4` that is index 1 (halves of 2 and 2); for `n = 5` it is index 2 (the middle, with 2 nodes
after it). In both cases the segment after `slow` has exactly `⌊n/2⌋` nodes and is never longer
than the prefix ending at `slow`.

**Phase 2 produces a genuine reverse iterator.** The reversal invariant says every node of the
segment ends up in the flipped chain exactly once, in reverse order of the original. Therefore
the `j`-th node reached by walking from `second_half` is the original node at index `n-1-j`.

**Phase 3 checks exactly the palindrome condition.** Combining the two previous paragraphs, the
`j`-th iteration compares original index `j` with original index `n-1-j`, for
`j = 0 … ⌊n/2⌋ - 1`. That set of comparisons is precisely the definition of a palindrome. It
never compares a node with itself: the largest `j` is `⌊n/2⌋ - 1`, and `n-1-j ≥ n - ⌊n/2⌋ > j`
for all `n ≥ 2`. For odd `n` the middle index `(n-1)/2` is never compared, which is correct
because the middle element of a palindrome is unconstrained.

**It cannot report a false positive.** `result` stays `True` only if every one of the `⌊n/2⌋`
comparisons succeeded, and the loop is driven by the shorter (second) half, so no pair is skipped.

**It cannot report a false negative.** `result` becomes `False` only when a concrete pair
`(j, n-1-j)` differs, which by definition means the list is not a palindrome.

**Restoration is unconditional.** The mismatch path uses `break`, not `return`, so phase 4 runs
on every path. `second_half` is a separate variable from the walking pointer `right`, so it still
points at the head of the reversed segment when phase 4 begins, and reversing a reversed chain
restores it exactly. The list the caller passed in is byte-for-byte the list they get back.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single node (minimum input) | `[1]` | `head.next.next` dereferenced on a one-node list; an empty second half crashing the compare loop | The `head.next is None` guard returns `True` immediately; even without it, `reverse(None)` is `None` and the compare loop runs zero times |
| Two nodes | `[1, 2]` | A midpoint loop that puts both nodes on the same side, so nothing is ever compared and everything returns `True` | The phase-1 loop body never executes, leaving `slow = head`; the halves are 1 node and 1 node, and one comparison happens |
| Odd length with a distinct middle | `[1, 2, 3, 2, 1]` | Comparing the middle against itself or against the wrong node, producing a false `False` | The second half is the shorter side and the loop is driven by `right`, so the middle is never compared |
| Same multiset, wrong order | `[1, 2, 1, 2]` | A `Counter`-based "at most one odd count" check returns `True` | Every comparison is positional; the first pair (`1` vs `2`) already fails |
| Mismatch only on the final pair | `[1, 2, 2, 3]` | A loop bounded by `left is not right` or `left.next is not None` stops one comparison early and returns `True` | `while right is not None` runs the full `⌊n/2⌋` comparisons |
| Value `0` | `[0, 0]`, `[0]` | Truthiness tests such as `while node.val:` or `if not node.val:` treat a legal `0` as end-of-list | All loop guards test `is not None`; all value tests are explicit `!=` |
| Maximum size | 100,000 nodes | The recursive version raises `RecursionError`; the `O(n²)` walker needs ~`5×10^9` steps | Fully iterative, about `2.5n` pointer operations, constant stack |
| Caller reuses the list afterwards | any input, then traverse from `head` again | An early `return` inside the compare loop leaves the list split and half-reversed; a later traversal yields the wrong values or half the nodes | The mismatch path `break`s, so phase 4 always runs and reattaches `slow.next` |

---

# 14. Dry Run the Optimal Solution

`head = [1, 2, 3, 2, 1]` — five nodes, referred to by their original indices `0 … 4`.

**Phase 1 — find the midpoint**

| iteration | `slow` at | `fast` at | `fast.next` / `fast.next.next` | action |
| --------- | --------- | --------- | ------------------------------ | ------ |
| start | 0 | 0 | idx 1 ✓ / idx 2 ✓ | advance both |
| 1 | 1 | 2 | idx 3 ✓ / idx 4 ✓ | advance both |
| 2 | 2 | 4 | `None` | stop — `slow` is the middle, idx 2 |

**Phase 2 — reverse the segment `idx3 → idx4`**

| iteration | `previous` | `node` | `following` | rewiring performed |
| --------- | ---------- | ------ | ----------- | ------------------ |
| 1 | `None` | idx 3 | idx 4 | `idx3.next = None` |
| 2 | idx 3 | idx 4 | `None` | `idx4.next = idx3` |
| 3 | idx 4 | `None` | — | stop; `second_half = idx4` |

**Phase 3 — compare**

| comparison | `left` (idx / val) | `right` (idx / val) | equal? | after |
| ---------- | ------------------ | ------------------- | ------ | ----- |
| 1 | 0 / `1` | 4 / `1` | yes | `left → idx1`, `right → idx3` |
| 2 | 1 / `2` | 3 / `2` | yes | `left → idx2`, `right → None` |
| 3 | — | `None` | loop ends | `result = True` |

Note that node `idx2` (value `3`, the middle) is never on the right-hand side of a comparison —
the loop stopped because the shorter half ran out.

**Phase 4 — restore**

`reverse(idx4)` walks `idx4 → idx3` and flips it back to `idx3 → idx4`; assigning that to
`slow.next` gives `idx2.next = idx3`. The list is `1 → 2 → 3 → 2 → 1` again. Return `True`.

---

# 15. How I Would Explain This While Coding

> "The check itself is trivial — compare position `i` with position `n-1-i`. The problem is that
> a singly linked list won't let me reach position `n-1-i`. So the baseline is: copy every value
> into an array and do the array check. `O(n)` time, `O(n)` space. To get the space down to
> `O(1)` I need backward traversal without a copy, and the only place I can get it is by flipping
> the `next` pointers themselves.
>
> I don't want to reverse the whole list — that tells me nothing, because I'd have destroyed the
> forward order I need to compare against. I want to reverse exactly the second half, so I need
> the middle first. Fast and slow pointers give me that in one pass: `fast` moves two nodes for
> every one that `slow` moves, so when `fast` hits the end, `slow` is halfway.
>
> I'll stop `slow` on the *last node of the first half*, not on the first node of the second, so
> that `slow` stays as the join point and I can reattach with a single assignment at the end.
> Then I reverse `slow.next`, and now I have two forward walkers — one from `head` going forward,
> one from the reversed half going backward through the original order.
>
> I drive the comparison loop from the second half, because with an odd number of nodes the first
> half is one longer and the extra node is the middle, which a palindrome doesn't constrain.
>
> Last thing: I set a flag on a mismatch instead of returning, because I want to reverse the
> second half back before I hand control to the caller. Their list came in as one shape and it
> should go out as the same shape — and it costs me one more `n/2` walk and no memory."

---

# 16. How I Should Code It in an Interview

1. **Write the `reverse` helper first, as a separate method.** Almost every bug in this problem
   lives in the reversal, not in the palindrome logic. Writing it standalone lets you sanity
   check it on a 1-node and a 2-node chain before it is entangled with anything else.
2. **Handle `head is None` / `head.next is None` on line one.** It is free, and it removes the
   need to think about degenerate shapes for the rest of the function.
3. **Pick one midpoint convention and stick to it.** With
   `while fast.next and fast.next.next`, `slow` ends on the **last node of the first half** and
   you reverse `slow.next`. With `while fast and fast.next`, `slow` ends on the **first node of
   the second half** and you reverse `slow` itself. Both work; mixing them — reversing `slow.next`
   after the second loop, say — silently misaligns the halves and produces wrong answers on even
   lengths. Say which convention you are using as you write it.
4. **Store the reversed head in its own variable and never advance it.** Walk with `right`. This
   is what makes the restore a one-liner and what makes an early `break` safe.
5. **Drive the compare loop off the second half** (`while right is not None`), never off `left`.
   The first half can be one node longer, and `left.val` on a `None` is the crash you will get.
6. **`break`, do not `return`, on a mismatch.** Then restore, then return the flag.
7. Compare `left.val != right.val` — the values — not `left != right`, which compares node
   identity and is always `True` for distinct nodes.

Order-of-operations traps worth stating explicitly:

> **Reverse before you compare, and restore after you compare — but capture the reversed head
> before you start comparing.** If you try to restore using `right` you will restore only the
> unwalked tail; if you `return` from inside the loop you will not restore at all.

> **Find the middle before you reverse anything.** Once you have flipped pointers, `fast` and
> `slow` are walking a list whose shape you have changed, and any midpoint you compute afterwards
> is meaningless.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
head = [1, 2, 2, 1]
Expected: True
The even-length happy path. Catches a midpoint that splits 3/1 or 1/3, and catches a
comparison loop that runs zero times and returns True by accident.
```

```text
head = [1, 2]
Expected: False
Two nodes. Catches a midpoint convention that puts both nodes in the first half, which
leaves the second half empty and returns True for everything.
```

```text
head = [1]
Expected: True
Minimum input. Catches an unguarded head.next.next dereference and a reversal helper that
assumes at least two nodes.
```

```text
head = [1, 2, 3, 2, 1]
Expected: True
Odd length with a distinct middle. Catches driving the compare loop from the longer half,
which either crashes on left.val when right is None or falsely compares the middle.
```

```text
head = [1, 2, 1, 2]
Expected: False
Same multiset, wrong order. Catches any Counter/frequency-based solution, which sees two 1s
and two 2s and reports True.
```

```text
head = [1, 2, 2, 3]  -- then walk the list again from head
Expected: False, and the list must still read 1 -> 2 -> 2 -> 3
Catches an early `return False` that skips restoration, and catches restoring from the walked
pointer instead of the saved reversed head (which would leave the list truncated).
```

---

# 18. Common Interview Mistakes

- **Returning from inside the comparison loop**, so the restore never runs. The function is
  correct in isolation and quietly corrupts the caller's data structure. This is the mistake
  that separates "works on LeetCode" from "works".
- **Mixing the two midpoint conventions.** Using `while fast and fast.next` and then reversing
  `slow.next` shifts the split by one node and breaks every even-length case.
- **Driving the comparison from the first half.** On odd lengths the first half has the extra
  middle node, so `right` becomes `None` while `left` is still valid, and `right.val` raises
  `AttributeError`.
- **Reversing the entire list and comparing it to the original.** After an in-place reversal
  there *is* no original — you are comparing the reversed list to itself and will return `True`
  for every input. (Comparing against a reversed *copy* works, but that is the `O(n)`-space
  solution wearing a disguise.)
- **Using a `Counter` and the "at most one odd count" rule.** That answers whether the values
  *can be rearranged* into a palindrome. `[1, 2, 1, 2]` is the counterexample.
- **Recursing.** The front-pointer recursion is genuinely elegant and genuinely fails at
  `n = 10^5` in Python with a `RecursionError`. Offer it as an alternative, never as the answer
  to a follow-up that explicitly asked for `O(1)` space — the call stack is `O(n)`.
- **Claiming `O(1)` space while pushing the first half onto a stack.** `n/2` is still `O(n)`.
  If you use a stack, say `O(n)` and move on.
- **Comparing nodes instead of values** (`left != right`), which is `True` for every pair of
  distinct nodes and makes the function return `False` for palindromes.
- **Forgetting that `fast` can be `None` mid-check.** Writing `while fast.next.next is not None`
  without first testing `fast.next` throws on even-length lists.

---

# 19. Pattern Recognition

## Main Pattern

**Fast/slow midpoint + in-place reversal of the second half** — the linked-list version of
"restructure the pointers you already own instead of allocating a copy". It decomposes into two
textbook subroutines: *Middle of the Linked List* (LC 876) and *Reverse Linked List* (LC 206).

## What clues should make me think of it?

- The input is a **singly** linked list and the task needs access to the **back** of the list, or
  to pairs `(i, n-1-i)`, or to the list in reverse order.
- There is an explicit **`O(1)` space** requirement or follow-up. On array problems that means
  two pointers; on linked-list problems it almost always means pointer surgery.
- The task is naturally phrased over **halves** — compare halves, interleave halves, sum twin
  positions.
- You catch yourself wanting `list(...)`, a stack, or recursion purely to gain reverse access.

## When should I NOT use this pattern?

- **When the list must not be mutated** — concurrent readers, a shared structure, or an
  interviewer who says the input is read-only. Then pay the `O(n)` space and copy.
- **When you will answer many queries** on the same list. Reversal costs `O(n)` per call; copying
  once into an array costs `O(n)` once and makes every subsequent query cheap.
- **When the list is doubly linked.** You already have backward pointers — walk in from both ends
  and skip the reversal entirely.
- **When the property you are checking is order-independent** (a multiset question, a sum, a
  count). Then a single pass with a hash map is simpler and does not touch the structure.

## Related pattern

*Reorder List* (LC 143) uses the identical three phases — find the middle, reverse the second
half, then merge the halves alternately instead of comparing them. *Maximum Twin Sum of a Linked
List* (LC 2130) is the same skeleton again with `+` instead of `==`. Recognising the skeleton is
what makes all three problems the same problem: **split at the midpoint, reverse the tail, walk
the two halves in lockstep.** *Reverse Nodes in k-Group* (LC 25) extends the reversal primitive
to repeated segments.

---

# 20. Interview Follow-Ups

**"What if the list were doubly linked?"**
No reversal, no midpoint search, no mutation. Walk `front` forward from `head` and `back`
backward from `tail`, comparing until they meet or cross. `O(n)` time, `O(1)` space, and the
structure is never touched — strictly better in every respect. This is a good moment to point out
that the difficulty of the original problem is a property of the *data structure*, not the task.

**"What if you are not allowed to modify the list at all?"**
Then `O(n)` time with `O(1)` space is not achievable by any method I know. You choose between
`O(n)` space (copy the values, or push the first half onto a stack) and `O(n²)` time (re-walk
from the head for each pair). For `n = 10^5` the space version is the only practical one.

**"Another thread might read this list while your function runs."**
Restoration is not enough — there is a window in which the list is genuinely broken, and a
concurrent reader can observe a truncated or reversed list. Either take a lock for the duration,
or abandon the in-place approach and copy. Saying this unprompted is a strong signal.

**"Do it recursively."**
See section 21. It is `O(n)` time and `O(n)` stack, and in Python it raises `RecursionError` well
before `n = 10^5`. Worth writing, worth labelling as unsuitable at these constraints.

**"What if the list might contain a cycle?"**
Then "palindrome" is not well defined, and worse, the `fast` pointer never terminates. Run
Floyd's cycle detection first (the same fast/slow pair, testing `slow is fast`) and reject a
cyclic list before doing anything else.

**"Return how many single-value changes would make it a palindrome."**
Identical skeleton — same split, same reversal, same lockstep walk. Replace `break on mismatch`
with `count += 1` and run the loop to completion. Still `O(n)` / `O(1)`.

**"The values are only 0–9. Does that help?"**
Not for correctness, and this is worth saying clearly: a palindrome is a statement about order,
so no frequency or bitmask summary of the values can decide it. The bound only helps in
languages where you would otherwise worry about comparison cost.

---

# 21. Alternative Optimal Approach

Two alternatives are worth knowing, for two different follow-ups.

**A. Recursion with a front pointer** — the answer to "do it without an explicit container".

```python
from typing import Optional


# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next


class Solution:
    def isPalindrome(self, head: Optional[ListNode]) -> bool:
        self.front = head
        return self.check(head)

    def check(self, node: Optional[ListNode]) -> bool:
        if node is None:
            return True
        if not self.check(node.next):
            return False
        if node.val != self.front.val:
            return False
        self.front = self.front.next
        return True
```

The recursion descends to the tail and then unwinds, so on the way back up `node` walks the list
*backwards* while `self.front` walks it *forwards* — the call stack is doing exactly what the
reversal did, only with real memory instead of borrowed pointers.

- Time: **O(n)** — one call per node.
- Space: **O(n)** — the call stack, which is why it does not answer the `O(1)` follow-up.
- Practical failure: at `n = 10^5` Python raises `RecursionError` (default limit 1000). Raising
  the limit trades a clean exception for a possible interpreter crash. Do not ship this.

**B. Stack the first half** — the answer to "you may not modify the list".

```python
from typing import Optional


# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next


class Solution:
    def isPalindrome(self, head: Optional[ListNode]) -> bool:
        stack = []
        slow, fast = head, head
        while fast is not None and fast.next is not None:
            stack.append(slow.val)
            slow = slow.next
            fast = fast.next.next

        if fast is not None:        # odd length -- step over the middle node
            slow = slow.next

        while slow is not None:
            if slow.val != stack.pop():
                return False
            slow = slow.next

        return True
```

- Time: **O(n)**, one pass to fill the stack and one to drain it.
- Space: **O(n/2) = O(n)** — half the array copy's memory, but the same class. Do not call it
  `O(1)`.
- It never mutates the list, it is short, and it is hard to get wrong. Note the convention shift:
  this version uses `while fast and fast.next`, so `slow` ends on the *first node of the second
  half*, and `fast is not None` after the loop is exactly the test for an odd length.

Why the half-reverse remains the primary answer: it is the only one of the three that satisfies
the stated follow-up (`O(n)` time **and** `O(1)` space), and the mutation it needs is fully
reversible.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Fast/slow midpoint + in-place reversal of the second half
**Brute Force:** Copy all values into a list, run the array two-pointer palindrome check
**Brute Time:** O(n) time — already time-optimal; the problem is its O(n) space
**Bottleneck:** A singly linked list gives no backward traversal, so you pay for it either in
memory (copy/stack) or in time (re-walk from the head, O(n²))
**Key Insight:** Reversing the second half *in place* manufactures a backward iterator out of
pointers you already own — no allocation
**Optimal Algorithm:** Find the last node of the first half with slow/fast → reverse `slow.next`
→ walk both halves in lockstep → reverse back and reattach → return the flag
**Optimal Time:** O(n), about 2.5n pointer operations
**Optimal Space:** O(1) auxiliary (the input's own `next` fields are the scratch space)
**Invariant:** `slow` is at index `k` whenever `fast` is at index `2k`; it stops at
`⌊(n-1)/2⌋`, so the segment after it holds exactly `⌊n/2⌋` nodes and is never the longer side
**Main Edge Case:** Odd length with a distinct middle (`[1,2,3,2,1]`) — drive the loop from the
shorter second half so the middle is never compared
**Main Coding Trap:** `break` on a mismatch instead of `return`, so the restoration step still
runs and the caller's list comes back intact

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py`/`.java`/
`.cpp` files, no notebooks. Searching by title, by LeetCode slug (`palindrome-linked-list`), by
problem number (234) and by normalised filename turned up nothing to compare against.

If an implementation appears here later, the four things to check it against are: (a) does it
achieve `O(1)` auxiliary space, or is it the array/stack copy claiming to; (b) does it `break`
rather than `return` on a mismatch, so the second half is reversed back before returning;
(c) does the comparison loop terminate on the *second* half, so odd lengths do not dereference
`None`; and (d) is the midpoint convention (`fast.next and fast.next.next` versus
`fast and fast.next`) consistent with which node the reversal starts from.
