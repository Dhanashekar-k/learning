# Remove Element

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/remove-element
**Topics:** Array, Two Pointers
**Main Pattern:** In-place compaction with a read/write pointer pair under a `k`-return contract
**CSV Position:** 74
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are handed an integer array `nums` and a single integer `val`. Every element equal to `val`
must be removed **from the array itself** — not from a copy — and we return `k`, the number of
survivors.

The contract is stated in an unusual way, and reading it precisely is most of the problem:

- After we return, `nums[0 : k]` must contain exactly the elements that were **not** equal to
  `val` — every one of them, with the right multiplicity.
- `nums[k :]` is explicitly declared irrelevant. Whatever debris is there, the judge ignores it.
- **The order of the survivors does not matter.** The statement says so outright, and the custom
  judge proves it: it sorts `nums[0 : k]` before comparing against the expected multiset. So
  `[0, 1, 4, 0, 3]` and `[0, 0, 1, 3, 4]` are both accepted for the second example.
- We return a **count**, not the array. The function's return value and the array's mutated
  prefix are two halves of one answer.

Constraints worth pinning down:

- `0 <= nums.length <= 100` — an **empty array is legal input**. Any code that touches `nums[0]`
  before checking the length is wrong.
- `0 <= nums[i] <= 50` and `0 <= val <= 100`. Note the asymmetry: `val` may be as large as 100
  while no element can exceed 50, so "`val` does not occur at all" is a first-class case, not a
  contrived one. Also, `0` is a perfectly ordinary value here — it cannot be used as a
  "deleted" sentinel.

What actually makes it hard is not the algorithm; at `n <= 100` a solution that allocated three
temporary arrays would still pass. What is being tested is whether you can honour an in-place
contract without a scratch buffer, and whether you notice that "order may be changed" is a
*licence* that unlocks a second, cheaper strategy.

---

# 2. What Should I Say First in an Interview?

A natural order to work through out loud:

1. Restate the contract in terms of the caller: they will read `k` and then look at the first
   `k` slots. Everything else is yours to trash.
2. Confirm the thing that changes the algorithm: does relative order have to be preserved? The
   statement says it does not — say it back, because it is the fact that unlocks section 21.
3. Ask about the empty array, since the constraint explicitly allows length 0.
4. Do one tiny example with a duplicate, because `val` occurring several times is the whole point.
5. Name the baseline (filter into a new list, copy back), say what is wrong with it, and only
   then write the in-place version.

Something you could actually say:

> "So I mutate `nums` in place and hand back a count. The caller only ever looks at the first
> `k` entries, and the problem says the survivors can come back in any order — the judge sorts
> them — so I have a lot of freedom about *where* I put things. Let me take
> `nums = [0,1,2,2,3,0,4,2]`, `val = 2`. Five survivors: two zeros, a one, a three, a four. So
> `k = 5` and the first five slots have to hold exactly that multiset. The obvious thing is to
> build a filtered list and copy it back, which is correct but allocates a whole second array,
> and the problem is clearly asking me not to. I think I can walk the array once and compact it
> into its own front half."

---

# 3. Clarifying Questions

- Does the relative order of the surviving elements have to be preserved, or genuinely not? (The
  statement says it may change — but confirming it out loud tells the interviewer you spotted
  the licence, and it changes which of two correct solutions is better.)
- What is the caller allowed to assume about `nums[k :]`? Debris, or must it be zero-filled /
  truncated? (Here: debris is fine. *Move Zeroes*, LC 283, answers this differently, and that is
  precisely why that problem needs a second pass.)
- Can `nums` be empty? (Yes — `0 <= nums.length`.)
- Am I allowed to allocate O(n) scratch space, or is O(1) auxiliary required? (The word
  "in-place" is doing work; ask, because if the answer is "O(n) is fine" the problem is trivial.)
- Do you care about the number of **writes**, not just the asymptotics? (This is the question
  that opens the swap-with-last conversation. Interviewers who ask this problem at all usually
  want it.)

Do not ask whether the array is sorted — it is not, and nothing in the algorithm would change if
it were, because the keep-or-drop test looks at one element in isolation.

**Which constraints actually decide the algorithm:** almost uniquely for an array problem, the
size constraint decides *nothing*. `n <= 100` means every approach on this page runs in
microseconds; there is no complexity wall to hit. What decides the algorithm is the **interface**:
"in-place" forbids the scratch array, "return `k`" tells you the answer is a boundary index, and
"order may be changed" tells you the boundary does not have to be filled in scan order. The value
range (`nums[i] <= 50 < val <= 100`) matters only because it makes "no occurrences" a real input.
Read the signature, not the size, on this one.

---

# 4. What Should I Notice?

### "Remove ... in-place. Return the number of elements which are not equal to `val`."

Returning a *length* rather than an array is the tell for compaction. It means the answer lives in
a prefix, and the only thing the algorithm really has to compute is **where that prefix ends**.
An index that marks "everything before me is finished answer" is exactly a write pointer. Once you
see the return type as a boundary, the shape of the loop writes itself.

### "The order of the elements may be changed"

This is the sentence that separates this problem from *Remove Duplicates from Sorted Array*
(LC 26, problem 021 in this list). There, the survivors must come out in their original order, so
the write head can only move forward and every keeper must be copied. Here, order is free — which
means an element that is already sitting somewhere harmless can be **left where it is**, and a hole
in the front can be plugged with any survivor at all, including one taken from the far end. That
licence is what makes a second, write-cheaper algorithm legal (section 21). Whenever a problem
volunteers that order does not matter, ask what that buys you; it is never mentioned by accident.

### The keep-or-drop test is a predicate on one element

`x != val` needs no context: not the previous element, not a running count, not sortedness. The
decision at index `i` is independent of every other index. That is why this problem's state is a
single integer and its space is O(1), and it is a genuine contrast with 021, where the test needed
the last value already committed to the answer. When the predicate is stateless, compaction is
mechanical; when it needs history, you have to think about what the anchor should be.

### "Elements beyond the returned `k` are irrelevant"

The array does not have to shrink, and it must not be re-sorted or cleaned. This is a licence to
leave stale copies behind — which is exactly what makes an in-place, single-pass, allocation-free
solution possible. If the tail had to be zeroed, you would need a second pass; if the array had to
be truncated, you would be back to O(n) relocations.

### `0 <= nums.length` and `0 <= nums[i]`

Two small traps hidden in the constraint block. The array can be empty, so no unguarded `nums[0]`.
And `0` is a legal element value, so it cannot double as a tombstone — "set removed slots to 0"
would silently corrupt an input like `[0, 0, 0, 1]`.

---

# 5. Brute-Force Approach

## Intuition

Forget in-place for a moment and just answer the question: which elements survive? Walk the array,
collect everything that is not `val` into a fresh list, then copy that list back over the front of
`nums` so the caller sees the right prefix, and return its length. It is obviously correct because
the filtered list *is*, by construction, the exact multiset the judge is going to ask for.

There is a second naive baseline — repeatedly find an occurrence of `val` and `pop` it — which is
what most people reach for first. It is correct, and it is O(n²) because each `pop` shifts the
entire tail down one slot. That quadratic-memmove analysis is worked through in detail for problem
021 (*Remove Duplicates from Sorted Array*), and it behaves identically here, so I will not repeat
it; the interesting baseline for *this* problem is the scratch-array one, because its cost is
**space**, and watching that space disappear is the lesson.

## Algorithm

1. Create an empty list `kept`.
2. For each `x` in `nums`, if `x != val`, append `x` to `kept`.
3. For `i` from `0` to `len(kept) - 1`, set `nums[i] = kept[i]`.
4. Return `len(kept)`.

## Python Code

```python
from typing import List


class Solution:
    def removeElement(self, nums: List[int], val: int) -> int:
        kept = []  # a second array: O(n) extra memory
        for x in nums:
            if x != val:
                kept.append(x)

        for i in range(len(kept)):  # copy the answer back into nums
            nums[i] = kept[i]

        return len(kept)
```

## Time Complexity

The first loop runs exactly `n` times and does one comparison plus at most one amortised-O(1)
`append`. The second loop runs `k` times, `k <= n`, doing one indexed read and one indexed write.
Total work is `n + k <= 2n` constant-cost steps, so **Θ(n)** — this baseline is not asymptotically
slow at all.

## Space Complexity

**O(n) auxiliary.** `kept` grows to hold every survivor; when `val` never occurs it is a full-size
duplicate of the input. Python's list also over-allocates during growth, so the real peak is a bit
above `k` slots.

## Why This Approach Is Too Slow / Not Ideal

Nothing here is *slow*; what it does is fail the requirement it was given, and burn work doing so.
Three concrete complaints:

1. **It allocates a second array the problem told us not to allocate.** "In-place" is not
   decoration — it is the constraint under test. Handing back a correct answer that ignores it is
   the same as ignoring "no extra space" anywhere else.
2. **Every survivor is written twice.** Once into `kept`, once back into `nums`. For an input with
   no occurrences of `val` at all, that is `2n` writes and `n` words of memory to accomplish
   literally nothing — the array was already the answer.
3. **It only looks free because Python hides the allocation.** In C or Java the same idea means
   `new int[n]`, and on an embedded target or inside a hot loop that allocation *is* the cost. The
   pop-based baseline has the mirror-image flaw: it stays in place but pays Θ(n²) in memmoves.
   Neither baseline gives us both.

The specific redundancy to attack: `kept` exists only as a **staging area**, holding survivors
until we know where they belong. But we already know where each survivor belongs the instant we
decide to keep it — and, crucially, that destination is somewhere we have already read.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Not a computation — a **relocation**. Every kept element makes two journeys: `nums[i] → kept[j]`
and then `kept[j] → nums[j]`. The second journey is the real one; the first exists purely because
we did not trust ourselves to write into `nums` while still reading from it.

So the wasted resource is not time-per-element (that is already one comparison, which is optimal);
it is that we bought a whole array to serve as a temporary parking space.

## What information do I wish I had?

The useful wish here is not "where does this element go?" — that answer is easy, it goes after all
the survivors found before it. The wish is about **safety**:

> "I wish I had somewhere inside `nums` itself that I could write to without destroying data I
> still need to read."

Follow that. Which slots of `nums` are safe to overwrite at the moment I am examining index
`read`? Every slot at index `< read` — I have already looked at all of them, and I have already
decided each one's fate. Their contents are, from this point on, worthless to me.

That is the whole insight: **the region behind the read head is free memory.** The array supplies
its own scratch buffer, and it does so at exactly the rate we consume it. We never needed to
allocate anything, because the input array is being emptied of *useful* information from the left
at precisely the speed we need to fill it with *answer* from the left.

Now the second half falls out. How many survivors have I found so far? Call it `write`. The next
survivor belongs at index `write`. And is index `write` behind the read head? Yes — `write` counts
survivors among `nums[0 : read]`, so `write <= read` always, with equality only when nothing has
been dropped yet. When `write == read` the assignment is a harmless self-write; when `write < read`
we are writing into a slot whose original value was already consumed. Either way nothing is lost.

## What data structure or technique provides that?

No data structure at all — **two integer indices moving in the same direction at different speeds**:

- `read` visits every index exactly once, left to right, never backtracking. It is the source.
- `write` is the size of the answer built so far, and simultaneously the index of the next free
  slot. It advances only on a survivor, so it lags `read` by exactly the number of elements
  dropped.

The lag *is* the correctness argument, and it is also the return value. That double duty — the
same integer is both "where to put the next one" and "how many there are" — is why the function
can just `return write` at the end with no extra bookkeeping.

## What complexity does that remove?

The entire auxiliary array, and half the writes:

| | brute force | two-pointer |
| --- | --- | --- |
| element reads | `n` | `n` |
| element writes | `n + k` (up to `2n`) | `k` |
| auxiliary space | `Θ(n)` | `O(1)` — two integers |
| passes over the data | 2 | 1 |

**Θ(n) space → O(1) space**, with the time already Θ(n) and staying there. That is worth noticing
as a category: this is not the usual "spend memory to buy time" trade. Here we *removed* memory
and the time did not get worse, because the memory was never buying anything — it was insurance
against a hazard (overwriting unread data) that turns out not to exist.

Having pushed space to its floor, the only resource left to squeeze is the write count, and that is
where "order may be changed" finally gets spent — see section 21.

---

# 7. Optimal Approach

## Core Idea

One pass, two indices. `read` scans the array; `write` marks the end of the answer being assembled
in the front of the same array. For each `read`, test `nums[read] != val`. If it survives, copy it
to `nums[write]` and advance `write`. If it does not, do nothing at all — no shifting, no deleting,
no marking — and let `read` move on. When the scan ends, `write` is the answer.

Dropping an element costs literally zero instructions. That is the trick: we never remove anything,
we just decline to copy it, and the surviving elements close the gap on their own.

## Why This Works

The judge asks two things: that `k` equals the number of non-`val` elements, and that
`nums[0 : k]` holds exactly those elements as a multiset. Both fall out of one observation — the
loop performs one `nums[write] = nums[read]; write += 1` for **each** survivor and for no other
element, in scan order. So after the loop, `write` has been incremented once per survivor (giving
the correct count) and the slots `0, 1, ..., write - 1` received the survivors in order (giving the
correct multiset, and in fact the original relative order, which is more than required).

The one thing that could break it is a write landing on an element we have not yet read. It cannot:
`write` is incremented at most once per iteration and only after `read` has been consumed, so
`write <= read` holds at every assignment.

## Invariant

**At the top of each iteration, `nums[0 : write]` contains exactly those elements of the original
`nums[0 : read]` that are not equal to `val`, in their original relative order, and
`write <= read`.**

Reading each clause for what it buys:

- *"exactly those ... not equal to `val`"* — the answer is always complete and correct for the
  portion scanned so far, so when `read` reaches `n` the answer is complete for the whole array.
- *"in their original relative order"* — a free bonus. The problem does not demand it, but this
  algorithm delivers it, which is why the same skeleton is reusable for problems that do.
- *"`write <= read`"* — the safety clause. It is what licenses writing into the array we are
  reading. Initially `write = read = 0`; each iteration increments `read` by one and `write` by at
  most one, so the gap never shrinks below zero.

---

# 8. Step-by-Step Optimal Algorithm

1. Initialise `write = 0`. It means both "how many survivors so far" and "index of the next free
   slot" — those are the same number.
2. Loop `read` from `0` to `len(nums) - 1`. (If `nums` is empty this loop body never runs, which is
   the correct behaviour: `write` stays 0.)
3. Read `nums[read]` and compare it to `val`.
4. If `nums[read] == val`, do nothing — skip to the next `read`. Do **not** shift anything, do not
   overwrite the slot, do not touch `write`.
5. If `nums[read] != val`, assign `nums[write] = nums[read]` and then increment `write`. The
   assignment happens first, the increment second; swapping them writes one slot too far right.
6. When the loop finishes, return `write`. Do not truncate `nums`, do not clear the tail, do not
   sort — the judge handles all of that.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def removeElement(self, nums: List[int], val: int) -> int:
        write = 0  # keepers committed so far == index of the next free slot

        for read in range(len(nums)):
            if nums[read] != val:
                nums[write] = nums[read]
                write += 1

        return write
```

---

# 10. Optimal Complexity

## Time Complexity

**Θ(n).** The `for` loop runs exactly `len(nums)` times with no early exit and no back-jumps. Each
iteration performs one indexed read, one integer comparison, and — at most — one indexed write and
one increment. All of those are O(1), so the total is bounded above and below by a constant times
`n`. Counting the actual writes: exactly `k = n - count(val)` of them, so an input made entirely of
`val` performs zero writes and an input containing no `val` performs `n` (all of them
self-assignments — see section 21 for how to suppress those).

Θ rather than O is the honest claim, because the loop never terminates early. There is no
"lucky input" that finishes in sublinear time, and there could not be: see section 11.

## Space Complexity

**O(1) auxiliary.** Two integers, `write` and the loop variable `read`. No list, no set, no
recursion, no slicing. The array itself is the caller's, mutated in place, and does not count
against auxiliary space.

---

# 11. Why Is This Optimal?

Yes, and both halves of the claim can be defended rather than asserted.

**Time is Ω(n), so Θ(n) is optimal.** Suppose an algorithm returns a correct `k` without reading
some index `j`. An adversary is then free to set `nums[j]` to `val` or to something else after the
fact; the two versions of the input have different correct values of `k` (they differ by one), yet
the algorithm produced the same answer for both. So it is wrong on one of them. Every index must be
read, giving a linear lower bound, and this algorithm reads each index exactly once.

**Space is at its floor.** O(1) auxiliary cannot be beaten, since the algorithm must at minimum
hold the count it is going to return.

**Writes are the one resource still on the table, and this version is not optimal in that
sub-metric.** The true minimum number of writes is the number of `val` occurrences sitting *inside*
the first `k` slots — those are the only positions that are actually wrong and must be fixed.
For `nums = [1, 2, 2, 2], val = 2` that minimum is zero (the array already starts with its single
survivor), yet this implementation performs one write and the swap-with-last variant performs
three. So the right thing to say is: **Θ(n) time and O(1) space are provably optimal; the write
count is not, and section 21 shows how to trade it against the input's shape.**

---

# 12. Correctness Reasoning

**The invariant holds initially.** Before the first iteration `read = write = 0`, so both
`nums[0 : 0]` and the set of scanned elements are empty. The empty prefix trivially contains
exactly the survivors of the empty scan, and `0 <= 0`.

**Each iteration preserves it.** Consider the top of the loop with the invariant true for
`(read, write)`.

- If `nums[read] == val`, we change nothing and `read` becomes `read + 1`. The survivors of
  `nums[0 : read + 1]` are the same set as the survivors of `nums[0 : read]` because the newly
  scanned element is not one, so `nums[0 : write]` still lists exactly them. `write <= read + 1`
  follows from `write <= read`.
- If `nums[read] != val`, we execute `nums[write] = nums[read]`. Because `write <= read`, this slot
  is either strictly behind the read head — already consumed, safe to clobber — or is `read`
  itself, a self-assignment. Either way no unscanned data is destroyed and `nums[read]`'s value is
  now stored at index `write`, appended after the previously committed survivors. Then `write`
  becomes `write + 1` and `read` becomes `read + 1`, so `nums[0 : write + 1]` lists exactly the
  survivors of `nums[0 : read + 1]`, in order, and `write + 1 <= read + 1`.

**It terminates and the invariant gives the result.** The loop is a bounded `for` over `n` indices.
On exit `read = n`, so the invariant reads: `nums[0 : write]` contains exactly the elements of the
original array not equal to `val`. That is precisely the judge's requirement, and `write` is that
prefix's length, which is the required `k`.

**Nothing outside the contract is violated.** The list is never resized (no `pop`, no `del`, no
slice assignment that changes length), so the caller's array object still has `n` slots, with
positions `write .. n-1` holding stale values the judge is told to ignore.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Empty array (allowed by the constraints) | `nums = [], val = 3` | Touching `nums[0]`, or `len(nums) - 1` used as a starting index in a `while` version | `range(0)` is empty, the loop body never runs, `write` stays `0` and is returned |
| `val` never occurs | `nums = [1,2,3,4], val = 9` | Returning `0`, or a "found a hole first" precondition that never fires | Every element passes the test, `write` tracks `read` exactly, returns `4` with the array unchanged in content |
| `val` larger than any possible element | `nums = [1,2,3,4], val = 100` | Assuming `val` is drawn from the same range as `nums[i]` (it is not: `val <= 100`, `nums[i] <= 50`) | Same as above — the comparison is just a comparison, no range assumption anywhere |
| Every element equals `val` | `nums = [2,2,2,2], val = 2` | Returning `n`, or crashing on an empty result; zero writes can look like "nothing happened" | The `if` never fires, `write` stays `0`, returns `0`; the judge then compares two empty prefixes |
| `val` is `0` | `nums = [0,0,0,1], val = 0` | Using `0` as a tombstone to mark deleted slots, which is indistinguishable from real data | Nothing is ever marked; slots are only overwritten by real survivors |
| Occurrence at the very first / very last index | `nums = [5,1,2,3], val = 5` and `nums = [1,2,3,5], val = 5` | Loops that start at `1` or stop at `n-1`; special-casing the head | `read` covers `0 .. n-1` uniformly, no special cases |
| Single element | `nums = [3], val = 3` → `0`; `nums = [3], val = 5` → `1` | Off-by-one in a `while read < len(nums) - 1` condition | The `range` bound is `len(nums)`, so index 0 is visited |
| Survivors returned in a different order than expected | `nums = [0,1,2,2,3,0,4,2], val = 2` | Asserting `nums[:k] == [0,0,1,3,4]` in your own test and "fixing" a correct solution | Order is irrelevant to the judge; compare sorted multisets in your own tests |

---

# 14. Dry Run the Optimal Solution

`nums = [0, 1, 2, 2, 3, 0, 4, 2]`, `val = 2`

| read | nums[read] | keep? | write before | action | nums after this step |
| ---: | ---------: | ----- | -----------: | ------ | -------------------- |
| 0 | 0 | yes | 0 | `nums[0] = 0` (self-write), `write → 1` | `[0,1,2,2,3,0,4,2]` |
| 1 | 1 | yes | 1 | `nums[1] = 1` (self-write), `write → 2` | `[0,1,2,2,3,0,4,2]` |
| 2 | 2 | **no** | 2 | nothing — `write` now lags by 1 | `[0,1,2,2,3,0,4,2]` |
| 3 | 2 | **no** | 2 | nothing — `write` now lags by 2 | `[0,1,2,2,3,0,4,2]` |
| 4 | 3 | yes | 2 | `nums[2] = 3`, `write → 3` | `[0,1,3,2,3,0,4,2]` (slot 2 changed) |
| 5 | 0 | yes | 3 | `nums[3] = 0`, `write → 4` | `[0,1,3,0,3,0,4,2]` (slot 3 changed) |
| 6 | 4 | yes | 4 | `nums[4] = 4`, `write → 5` | `[0,1,3,0,4,0,4,2]` (slot 4 changed) |
| 7 | 2 | **no** | 5 | nothing | `[0,1,3,0,4,0,4,2]` |

Return `write = 5`. The judge reads `nums[0:5] = [0, 1, 3, 0, 4]`, sorts it to `[0, 0, 1, 3, 4]`,
and compares — match. Note the debris in slots 5–7 (`[0, 4, 2]`), including a stale copy of `4`
that also appears inside the answer. That duplication is expected and harmless: nothing says the
tail must be consistent.

---

# 15. How I Would Explain This While Coding

> "The naive version filters into a new list and copies back — correct, linear, but it allocates a
> second array and writes every survivor twice, and the problem is explicitly asking for in-place.
> The thing I notice is that the temp array is only there so I don't overwrite something I still
> need. But I don't need anything behind my scan position — I've already decided the fate of every
> element to my left. So the front of the array is my scratch space.
>
> I'll keep one index, `write`, which is both the count of survivors so far and the slot the next
> survivor goes into. I scan with `read`. If the current element isn't `val`, I copy it to
> `nums[write]` and bump `write`. If it is `val`, I do nothing at all — that's the part that feels
> odd the first time, because 'remove' sounds like it should involve an action, and here removal is
> just declining to copy.
>
> Safety-wise, `write` starts equal to `read` and only ever falls behind, so I'm always writing at
> or before my read position. At the end `write` is exactly the number of survivors, which is what
> I return. One pass, Θ(n) time, O(1) space. And since the problem says order doesn't matter, there
> is a variant that does fewer writes when `val` is rare — want me to go through it?"

---

# 16. How I Should Code It in an Interview

1. Say what `write` means **before** you type it: "count of survivors so far, which is also the
   index of the next free slot". Naming it `write` rather than `j` or `k` makes the next four
   lines self-documenting.
2. Write `for read in range(len(nums)):`. Using `range(len(nums))` rather than `enumerate` is the
   better choice here because you index `nums` twice per hit anyway, and it makes the
   `write`/`read` comparison the reader is checking visible on the page.
3. The condition is `!=`, not `==`. Half the bugs in this problem are an inverted predicate that
   compacts the elements you were supposed to throw away.
4. Assignment **then** increment. `nums[write] = nums[read]` followed by `write += 1`.
5. `return write` — not `len(nums)`, not `nums`, not `write + 1`.

Order-of-operations traps that actually bite here:

> **Increment `write` before the assignment** and you write each survivor one slot too far right,
> leaving `nums[0]` untouched and shifting the whole answer. On `[1, 2], val = 5` you would return
> 2 with `nums = [1, 1, 2]`-shaped nonsense — or an `IndexError` at the last element.

> **Do the removal branch instead of nothing.** Writing `else: nums[read] = 0` or `else: del
> nums[read]` in the `val` case is the reflex to fight. `del` changes the length mid-iteration and
> makes the loop skip elements; assigning a sentinel corrupts data because `0` is a legal value.
> The correct `else` branch is *no branch at all*.

> **Do not truncate at the end.** `del nums[write:]` or `nums[:] = nums[:write]` "cleans up" and
> is not asked for; in the fixed-size-array languages this problem was written for it is not even
> expressible, and it turns an O(1)-space solution into one that reallocates.

> **In the swap variant (section 21), do not advance `i` after pulling the last element in.** The
> value you just moved has never been tested. `[2, 2]` with `val = 2` returns 1 instead of 0 if you
> advance.

Finally: when you write your own quick test, compare `sorted(nums[:k])`, not `nums[:k]`. Asserting
an exact order is how people "discover" that a correct swap-based solution is broken.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [3, 2, 2, 3], val = 3
Expected: k = 2, sorted(nums[:2]) == [2, 2]
The happy path with the removals at both ends. Catches an inverted `==` / `!=` predicate,
which would return 2 with the two 3s in front.
```

```text
nums = [], val = 0
Expected: k = 0
Length 0 is explicitly legal. Catches any unguarded nums[0], and catches a while-loop
written as `while read <= len(nums) - 1` (which becomes `while read <= -1`... fine) or a
`right = len(nums) - 1` two-pointer variant that starts out of bounds.
```

```text
nums = [2, 2, 2, 2], val = 2
Expected: k = 0
Every element removed. Catches returning len(nums), and catches a loop that assumes at
least one survivor exists (e.g. seeding write = 1).
```

```text
nums = [1, 2, 3, 4], val = 100
Expected: k = 4, nums[:4] == [1, 2, 3, 4]
val cannot occur at all (nums[i] <= 50 < val). Catches a solution that requires finding a
hole before it starts copying, and confirms the array is left content-identical.
```

```text
nums = [2, 2, 1], val = 2
Expected: k = 1, nums[:1] == [1]
For the swap-with-last variant specifically: the element pulled into the hole is itself
`val`, so the algorithm must re-test the same index instead of advancing. Catches the
"i += 1 in both branches" bug, which returns 2 here.
```

```text
nums = [0, 0, 0, 1], val = 0
Expected: k = 1, nums[:1] == [1]
Zero is real data, not a tombstone. Catches "mark removed slots with 0" schemes, which
would report k = 4 or leave the answer indistinguishable from the debris.
```

---

# 18. Common Interview Mistakes

- **Deleting as you iterate.** `for x in nums: if x == val: nums.remove(x)` mutates the list under
  the iterator; every removal makes the iterator skip the following element, so `[2, 2]` with
  `val = 2` leaves one `2` behind. If you must delete, iterate backwards — but the whole point here
  is not to delete at all.
- **Returning the array instead of the count**, or returning `len(nums)`. The signature says `int`,
  and after this algorithm `len(nums)` is still `n`, not `k`.
- **Zero-filling or truncating the tail** because it "looks untidy". Wasted work at best; at worst
  it destroys the O(1)-space claim or corrupts an input where `0` is a real value.
- **Asserting an exact output order in your own tests** and then rewriting a correct solution to
  match. The judge sorts. Compare multisets.
- **Advancing the index in the swap-with-last variant** after moving the tail element forward, so
  the moved element is never checked. This is the one true bug in that variant, and it only shows
  up when the tail also contains `val`.
- **Claiming O(1) space while using `[x for x in nums if x != val]`.** The comprehension allocates;
  the claim is then simply false. Slicing (`nums[read:]`) inside a loop is the same crime with a
  worse constant.
- **Copying 021's solution wholesale.** The anchor there is `nums[write - 1]`, the last *committed*
  value, because duplicates must be detected. Here the test is against `val`, a fixed parameter,
  and reaching for `nums[write - 1]` will crash on the first element (`write - 1 == -1` silently
  reads the last element in Python — a genuinely nasty silent bug rather than an exception).
- **Skipping the brute force because the problem is Easy.** The interviewer is watching for the
  "the front of the array is my scratch buffer" argument, not for four lines of code.

---

# 19. Pattern Recognition

## Main Pattern

**Read/write two-pointer in-place compaction**, under the LeetCode `k`-return contract: mutate the
prefix, return its length, abandon the tail.

## What clues should make me think of it?

- The return type is an **integer length** while the real output is the array — the two-part
  contract is the signature of this family.
- The words **in-place** together with an explicit statement that the tail is don't-care.
- The keep-or-drop decision is answerable from the current element plus O(1) of accumulated state.
  Here it needs *no* state at all; in 021 it needs one previous value; in *Remove Duplicates II*
  (LC 80) it needs two. As long as the state is constant-size, compaction works.
- The output is a **sub-multiset of the input**, so it always fits in the space the input occupies.
  That is what makes "build the answer in the front of the same array" legal in the first place.

## When should I NOT use this pattern?

- When the output can be **longer** than the input, or elements must move rightwards — a forward
  write head then overwrites unread data. Fill from the back instead, as *Merge Sorted Array*
  (LC 88) does.
- When the tail is **not** don't-care. *Move Zeroes* (LC 283) needs the same first pass plus an
  explicit zero-fill of `nums[write:]`, precisely because the caller inspects the whole array.
- When the keep decision needs unbounded history — e.g. "remove duplicates from an *unsorted*
  array" requires a `set` of everything seen, which is O(n) space and a different pattern.
- When the removed elements must be **kept somewhere**, not discarded. That is a stable partition
  (Dutch national flag, `nums[i] < pivot` style), not a compaction.

## Related pattern

**Remove Duplicates from Sorted Array** (LC 26, problem 021 here) is the same skeleton with a
history-dependent predicate and a hard order requirement — which is exactly why it cannot use the
swap-with-last variant that this problem can. **Move Zeroes** (LC 283) is this problem with
`val = 0` plus a mandatory tail cleanup. **Sort Colors** (LC 75) generalises the swap-with-last
idea into a three-way partition with two boundaries instead of one. And the same "declining to copy
is how you delete" idea is the entire content of *Remove Linked List Elements* (LC 203), where the
write head is replaced by relinking `prev.next`.

---

# 20. Interview Follow-Ups

**"Now preserve the relative order of the survivors."**
Nothing to do — the shipped solution already does, as the invariant in section 7 states. Worth
saying explicitly, because it means the swap variant is the one that becomes illegal, not this one.

**"Now the caller wants `nums[k:]` zero-filled."**
Add `for i in range(write, len(nums)): nums[i] = 0` after the loop. Still Θ(n) time and O(1) space;
still one conceptual pass plus a cleanup. This is literally LC 283.

**"Remove every element that satisfies an arbitrary predicate."**
Replace `nums[read] != val` with `not predicate(nums[read])`. Nothing else changes; the pattern
never cared what the test was, only that it was O(1) and stateless. If the predicate is expensive,
the complexity becomes Θ(n · cost(predicate)).

**"Minimise the number of writes."**
Section 21. Two-pointer costs `n - count(val)` writes; swap-with-last costs `count(val)`. Pick by
whether removals are rare or common — and note neither is strictly write-optimal (section 11).

**"What if `nums` were a linked list?"**
LC 203. There is no write pointer, because you never move data: walk with a `prev` pointer and set
`prev.next = node.next` to drop a node. O(1) space, Θ(n) time, and a dummy head removes the
special case where the list starts with `val`.

**"What if this is a filter on a stream you can't fit in memory?"**
Then in-place compaction is irrelevant; you emit survivors as you see them and never materialise
the input. Same predicate, no pointers, O(1) memory by construction — a useful reminder that the
two-pointer trick is an artefact of owning the whole array.

---

# 21. Alternative Optimal Approach

**Swap with the last live element — minimises writes when removals are rare.**

The shipped solution copies every *survivor*. If only two elements out of a hundred equal `val`,
that is 98 writes to fix 2 problems. Since the problem says order may change, there is a much
lazier option: leave every element where it is, and when you find a `val`, plug the hole with the
last element of the still-live region and shrink that region by one.

```python
from typing import List


class Solution:
    def removeElement(self, nums: List[int], val: int) -> int:
        i = 0
        n = len(nums)  # active length: nums[0 : n] is still under consideration

        while i < n:
            if nums[i] == val:
                nums[i] = nums[n - 1]  # pull the last live element into the hole
                n -= 1                 # do NOT advance i: the moved value is untested
            else:
                i += 1

        return n
```

**Invariant:** `nums[0 : i]` contains no `val`, and `nums[i : n]` is exactly the multiset of
original elements not yet classified. Each iteration either certifies one element (`i += 1`) or
discards one (`n -= 1`), so `n - i` strictly decreases and the loop terminates in at most `n`
iterations.

**Writes.** Every iteration of the removal branch decrements `n` by exactly one, and the loop ends
with `n = k`, so that branch runs exactly `n₀ - k = count(val)` times — one write each. Compare:

| input | two-pointer writes | swap-with-last writes |
| --- | ---: | ---: |
| `[1..100]`, `val = 100` (one removal) | 99 | **1** |
| 100 elements, all equal to `val` | **0** | 100 |
| general | `n - count(val)` | `count(val)` |

So swap-with-last wins exactly when `count(val) < n / 2` — removals rare — and loses when most of
the array is being thrown away. Both are Θ(n) time and O(1) space; the difference is entirely in
the constant, and specifically in the memory-write constant, which is the expensive one on real
hardware.

**Dry run** on `nums = [0, 1, 2, 2, 3, 0, 4, 2]`, `val = 2` (`n` starts at 8):

| i | n | nums[i] | action | array |
| -: | -: | -: | --- | --- |
| 0 | 8 | 0 | keep, `i → 1` | `[0,1,2,2,3,0,4,2]` |
| 1 | 8 | 1 | keep, `i → 2` | `[0,1,2,2,3,0,4,2]` |
| 2 | 8 | 2 | pull `nums[7] = 2` in, `n → 7`, `i` stays | `[0,1,2,2,3,0,4,2]` (slot 2 rewritten with a 2) |
| 2 | 7 | 2 | pull `nums[6] = 4` in, `n → 6`, `i` stays | `[0,1,4,2,3,0,4,2]` (slot 2 changed) |
| 2 | 6 | 4 | keep, `i → 3` | `[0,1,4,2,3,0,4,2]` |
| 3 | 6 | 2 | pull `nums[5] = 0` in, `n → 5`, `i` stays | `[0,1,4,0,3,0,4,2]` (slot 3 changed) |
| 3 | 5 | 0 | keep, `i → 4` | `[0,1,4,0,3,0,4,2]` |
| 4 | 5 | 3 | keep, `i → 5` = `n`, stop | `[0,1,4,0,3,0,4,2]` |

Returns 5 with `nums[0:5] = [0, 1, 4, 0, 3]` — which is exactly the array LeetCode prints in its
own Example 2 output, and a different permutation from the one the shipped solution produces. Three
writes instead of five. Note row 3: the value pulled in was itself a `2`, and the algorithm survives
only because `i` did not advance.

**Which to give as your primary answer:** the read/write version. It is easier to argue correct, it
preserves order (a strictly stronger guarantee, and one the follow-up will ask for), and it has no
"don't advance the pointer" trap. Present swap-with-last as the write-optimising variant once
you have the first one on the board — that ordering is what turns an Easy problem into a good
conversation.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Read/write two-pointer in-place compaction, return the boundary index
**Brute Force:** Filter into a new list, copy it back over the front of `nums`
**Brute Time:** Θ(n) time — but Θ(n) auxiliary space and up to 2n writes
**Bottleneck:** The scratch array exists only to avoid clobbering unread data
**Key Insight:** Everything behind the read head is already consumed, so the front of `nums` *is*
free space — and the count of survivors so far is exactly the index the next one belongs at
**Optimal Algorithm:** One pass; if `nums[read] != val` then `nums[write] = nums[read]; write += 1`;
removing an element means doing nothing
**Optimal Time:** Θ(n) — every index must be read (adversary argument)
**Optimal Space:** O(1) — two integers
**Invariant:** `nums[0 : write]` = survivors of `nums[0 : read]`, in order, with `write <= read`
**Main Edge Case:** `nums = []` (length 0 is legal) and `nums = [2,2,2,2], val = 2` → `k = 0`
**Main Coding Trap:** Assign then increment; the `val` branch does *nothing* — no `del`, no
sentinel, no shifting. (In the swap variant: do not advance `i` after pulling the tail element in.)

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — there are no source directories, notebooks,
or `.py` files anywhere in it, so there is nothing to compare against for this problem. A search by
title (`Remove Element`), by slug (`remove-element`), by normalised filename
(`074_remove_element`, `remove_element`, `removeElement`) and by LeetCode number (27) returned
nothing.

If an implementation shows up later, the four things to check it against are: (a) does it return
`k` rather than the array or `len(nums)`; (b) does the `val` branch genuinely do nothing — no
`del`, no `remove`, no zero-fill — so the O(1)-space claim survives; (c) if it uses the
swap-with-last form, does it correctly *not* advance the index after moving the tail element in
(test `[2, 2], val = 2` → expect `0`); and (d) does it survive `nums = []`, which the constraints
permit and which a `right = len(nums) - 1` initialisation quietly breaks.
