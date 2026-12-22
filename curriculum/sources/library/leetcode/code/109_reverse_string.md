# Reverse String

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/reverse-string
**Topics:** Two Pointers, String, Recursion
**Main Pattern:** Two pointers converging from both ends, swapping in place
**CSV Position:** 109
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are handed `s`, a **list of single-character strings**, and must reverse it **in place using
`O(1)` extra memory**. The method returns nothing; the answer is the mutation.

There is no algorithm to discover here. The entire content of this problem is three contract
details:

- **The input is a list, not a `str`.** Python strings are immutable, so LeetCode hands you a
  mutable list precisely so that in-place reversal is expressible at all.
- **The deliverable is a side effect.** The signature returns `None` and the judge inspects the
  argument you were given. Any solution that rebinds the local name `s` produces nothing.
- **`O(1)` extra memory is a stated requirement**, not a nice-to-have. That is unusual: the
  obvious solution is already optimal in *time*, so the only axis left to optimise is space.

Constraints: `1 <= len(s) <= 10^5`, and each `s[i]` is a printable ASCII character. The length
bound rules out anything quadratic; the "printable ASCII" note means the characters are opaque
values with no encoding subtleties to worry about.

---

# 2. What Should I Say First in an Interview?

Keep this short — spending three minutes framing a two-line problem reads worse than solving it.

1. Confirm the contract: mutate the list, return nothing.
2. Confirm the space requirement, since it is the only thing that makes the problem a problem.
3. Name the library call, then say you will write the loop anyway.

Something you could actually say:

> "So `s` is a list of characters and I have to reverse it in place, returning nothing, with
> constant extra space. In production I'd write `s.reverse()` — that's in-place and `O(1)`
> — but I assume you want the pointer logic, so I'll write it out.
>
> Reversal pairs position `i` with position `n-1-i`, and that pairing is symmetric: `i`'s
> partner's partner is `i` again. So I can just walk two pointers inwards from both ends and
> swap, and I'm done after `n//2` swaps. Nothing needs to be stored."

---

# 3. Clarifying Questions

Genuinely open here, and there are only a few:

- Do you want the library call or the explicit two-pointer loop? (Ask once, then move.)
- Should the function return the list as well, or strictly `None`? (LeetCode wants `None`, but
  some interviewers prefer returning `s` for chaining.)
- Is slicing allowed? (`s[:] = s[::-1]` mutates correctly but allocates an `n`-element
  temporary, so it fails the stated memory requirement.)
- Do you want the recursive version instead? (It exists, it is the reason `Recursion` is one of
  this problem's tags, and it costs `O(n)` stack — see section 20.)

**Which constraints actually decide the algorithm:** `n` up to `10^5` rules out anything
quadratic — a loop of `result.insert(0, ch)` is roughly `5 × 10^9` element moves and will not
finish. The `O(1)` memory requirement is what rules out the otherwise-perfect "build the
reversed copy, then write it back". And "printable ASCII" is a quiet reassurance: the elements
are single-character strings with no multi-byte or surrogate-pair structure, so a plain
positional reversal cannot corrupt a character. In a language where strings are UTF-16 code
units that would not be free (see section 20).

---

# 4. What Should I Notice?

### "Modify the input array in-place" — the deliverable is a side effect

This single phrase is what most wrong answers ignore. In Python, `s = something` rebinds a local
name and leaves the caller's list untouched. The function must *write through* `s`, via indexing
or a slice assignment, for anything to happen at all.

### "`O(1)` extra memory" — that is the whole difficulty

Both the naive and the optimal solutions are `Θ(n)` in time, and neither can be faster, because
every character has to be written. So the usual "brute force → optimal" story runs along the
**space** axis instead of the time axis. Recognising which resource is under pressure is the
transferable skill here.

### Reversal is an involution, and that is why `O(1)` space is possible

Position `i` must end up holding whatever was at `n - 1 - i`. Apply that pairing twice and you
are back where you started, so the permutation decomposes entirely into **cycles of length 2**
(plus a fixed point at the midpoint when `n` is odd).

That is exactly the condition under which a swap is enough. When you swap `s[i]` and
`s[n-1-i]`, the character you displace is going precisely where the incoming character came
from, so nothing needs parking. Contrast with rotating an array by `k`, where the cycles can be
long: there, moving one element displaces another that belongs somewhere else entirely, and you
need either cycle-following with a saved start value or the three-reversal trick. Reversal is
the easy case, and knowing *why* it is easy is what lets you recognise the hard cases later.

### The two pointers never need a bounds check

Because `left` and `right` start at the two ends and step inwards by one each, `left + right`
is always `n - 1`. They cannot drift out of range; the only question is when they meet.

---

# 5. Brute-Force Approach

## Intuition

Build the reversed sequence in a fresh list, then copy it back into `s` element by element so
the caller sees the change.

## Algorithm

1. Allocate `reversed_copy` of length `n`.
2. For each `i`, place `s[i]` at `reversed_copy[n - 1 - i]`.
3. Copy `reversed_copy` back into `s` one index at a time.

## Python Code

```python
from typing import List


class Solution:
    def reverseString(self, s: List[str]) -> None:
        n = len(s)
        reversed_copy = [""] * n

        for i in range(n):
            reversed_copy[n - 1 - i] = s[i]

        # Copy back element by element: assigning to `s` itself would only
        # rebind the local name and leave the caller's list untouched.
        for i in range(n):
            s[i] = reversed_copy[i]
```

## Time Complexity

Two sequential loops over `n` elements, each doing one index computation and one assignment. So
`2n` constant-time operations, i.e. **Θ(n)**. This is already the best possible time — see
section 11.

## Space Complexity

**O(n)** auxiliary: `reversed_copy` holds `n` references. At `n = 10^5` that is an extra list of
100,000 pointers, roughly 800 KB on CPython, allocated for no reason other than bookkeeping.

## Why This Approach Is Too Slow / Not Ideal

It is not too slow — it is exactly as fast as the optimal solution, and it will pass LeetCode's
time limit comfortably. What it fails is the **stated requirement**: "you must do this by
modifying the input array in-place with `O(1)` extra memory". Handing back an `O(n)`-space
solution to a problem whose one written constraint is `O(1)` space is answering a different
question.

The concrete waste is easy to name: `reversed_copy` never holds a value that `s` did not already
hold. Every one of its `n` slots is a duplicate reference to a character that is still sitting
in the input list at that moment. It is a staging area for a rearrangement that does not need
staging.

A worse variant is worth flagging because candidates reach for it: building the result with
`result.insert(0, ch)` inside the loop. Each `insert` at position 0 shifts every existing
element one slot right, so the loop costs `1 + 2 + … + n ≈ n²/2` element moves — about
`5 × 10^9` at `n = 10^5`. That one *does* time out, and it looks innocent.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Nothing — and saying so is the honest answer. This is a rare problem where the brute force
performs no redundant *computation*: each character is read once and written once, which is the
minimum. If you go hunting for repeated work here you will invent something that is not there.

The waste is entirely in **storage**. The algorithm allocates `n` slots to hold characters it
already has, uses each slot exactly once, and then throws the whole buffer away.

## What information do I wish I had?

> "When I overwrite `s[i]` with its final character, I destroy whatever was there. I wish I knew
> that the character I'm destroying is already safe somewhere — so I don't need a buffer to park
> it in."

## What data structure or technique provides that?

No data structure. The observation from section 4: reversal's permutation is an **involution**,
so `i` and `n-1-i` point at each other. The character being displaced from `i` belongs at
`n-1-i`, and that is exactly the slot whose contents are moving to `i`. The two moves are a
single **swap**, and a swap needs one temporary variable — which Python's tuple assignment
`s[left], s[right] = s[right], s[left]` supplies internally without you naming it.

Once every write is a swap, the buffer has nothing to do and disappears. Walking `left` up from
`0` and `right` down from `n - 1` visits every such pair exactly once and stops when they meet.

## What complexity does that remove?

**Space: `O(n)` → `O(1)`.** Time is unchanged at `Θ(n)`, and no rearrangement of this problem
can improve it, since `n - 1` of the `n` positions must change value in the general case.

So this is not a time-for-space trade in either direction — it is a strict improvement, bought
by noticing a structural property of the permutation. Those are the best kind, and they are
worth pointing out when they occur, because most optimisations are not free.

---

# 7. Optimal Approach

## Core Idea

Two pointers, `left = 0` and `right = n - 1`. Swap the characters they point at, step both
inwards, and stop as soon as they meet or cross.

## Why This Works

The `k`-th iteration swaps `s[k]` with `s[n-1-k]`, which is exactly the pair that reversal
requires to exchange. Running `k` from `0` to `n//2 - 1` covers every such pair exactly once, so
after the loop every position holds its reversed-order character. When `n` is odd, the middle
index `(n-1)/2` is its own partner and correctly needs no work.

## Invariant

**Before each iteration: `left + right == n - 1`; the slices `s[0:left]` and `s[right+1:n]`
already hold their final, reversed values; and `s[left:right+1]` is still exactly the
corresponding middle segment of the original input, untouched.**

The first clause is why the pointers can never run out of bounds while the loop condition holds.
The second and third together say the array is being reversed from the outside inwards, with the
unfinished region always a contiguous middle block.

---

# 8. Step-by-Step Optimal Algorithm

1. Set `left = 0` and `right = len(s) - 1`.
2. While `left < right` — strictly less than, which is the one condition that matters:
3. &nbsp;&nbsp;Swap `s[left]` and `s[right]` with a single tuple assignment.
4. &nbsp;&nbsp;Increment `left` and decrement `right`.
5. Return nothing. Do not `return s`.

Step 2's condition is doing two jobs: it stops the loop, and it prevents the pointers from
crossing. Section 16 covers what happens if you weaken it.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def reverseString(self, s: List[str]) -> None:
        left, right = 0, len(s) - 1

        while left < right:
            s[left], s[right] = s[right], s[left]
            left += 1
            right -= 1
```

---

# 10. Optimal Complexity

## Time Complexity

**Θ(n).** `left` starts at `0` and `right` at `n - 1`, and each iteration moves them one step
closer, so the gap `right - left` shrinks by 2 each time. The loop therefore runs exactly
`floor(n / 2)` times — 2 iterations for `n = 5`, 50,000 for `n = 100,000`. Each iteration is one
tuple swap and two increments, all constant time. So the total is `Θ(n)` with a constant factor
of about one half, and it is the same for every input: there is no early exit and no best case.

Measured at the constraint ceiling: `n = 10^5` runs in roughly 3 milliseconds.

## Space Complexity

**O(1)** auxiliary. Two integer indices. The tuple built by `s[left], s[right] = s[right], s[left]`
holds two references and is discarded immediately, so it does not grow with `n`. No recursion,
so no stack cost either — which is exactly what separates this from the recursive variant in
section 20.

---

# 11. Why Is This Optimal?

Yes, on both resources, and the argument is short.

**Time.** For an input that is not already a palindrome, at least `n - (n mod 2)` of the `n`
positions must end up holding a different character than they started with. Every one of those
is a write, and no algorithm can perform fewer than one write per changed position. So `Ω(n)`
operations are necessary, and we do `Θ(n)`. There is nothing to shave beyond the constant
factor, and `floor(n/2)` swaps is already the minimum number of swaps that realises the
permutation, since each swap fixes at most two positions.

**Space.** `O(1)` auxiliary is the floor — you cannot use less than a constant. The input list
itself is not auxiliary space; it is the input.

Both resources sit at their lower bounds simultaneously, so there is no tradeoff to name. That
is worth saying explicitly, because it is rare: in most problems declaring something "optimal"
requires you to also say what it gives up.

---

# 12. Correctness Reasoning

**The invariant holds initially.** `left = 0` and `right = n - 1`, so `left + right = n - 1`.
The finished prefix `s[0:0]` and suffix `s[n:n]` are both empty (vacuously correct), and the
whole array is the untouched middle segment.

**Each iteration preserves it.** Suppose `left + right = n - 1` and the loop condition
`left < right` holds. The swap puts the original `s[right]` at index `left` and the original
`s[left]` at index `right`. Since `right = n - 1 - left`, those are precisely the two values
reversal requires at those two indices, so both positions are now final and can be added to the
finished prefix and suffix. Afterwards `left` grows by 1 and `right` shrinks by 1, so
`left + right` is unchanged at `n - 1`, and the unfinished middle is still contiguous.

**The loop terminates and covers every pair.** `right - left` starts at `n - 1` and decreases by
exactly 2 per iteration, so it strictly decreases and the loop cannot run forever. It exits the
first time `left >= right`. Because the two pointers move in lockstep, the pairs visited are
`(0, n-1), (1, n-2), …`, and the loop stops after `floor(n/2)` of them — which is precisely the
set of pairs `{ (k, n-1-k) : 0 <= k < n-1-k }`, i.e. every unordered pair of distinct positions
that reversal must exchange, each exactly once.

**The midpoint is handled.** For odd `n`, the final state is `left == right == (n-1)/2`. That
index's reversed destination is itself, so leaving it alone is correct, and the strict `<` in
the condition is what makes the loop skip it. For even `n`, the pointers cross to
`left == right + 1` and no index is left over.

**The mutation reaches the caller.** Every write is `s[index] = …` through the list object that
was passed in. The name `s` is never rebound, so the caller observes every change.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum input, `n = 1` | `["a"]` | A loop written as `do…while`, or a condition that forces at least one swap | `left = right = 0`, so `left < right` is false and the loop body never runs |
| `n = 2` | `["a", "b"]` | Using `while left != right`: the pointers step over each other and never meet | One swap, then `left = 1 > right = 0`, loop exits cleanly |
| Odd length | `["1","2","3","4","5"]` | Swapping the middle element with itself, or skipping a needed pair | `floor(5/2) = 2` swaps; index 2 is its own partner and is correctly untouched |
| Even length | `["1","2","3","4"]` | Stopping one pair early because the pointers never become equal | `floor(4/2) = 2` swaps; the pointers cross rather than meet |
| Palindrome or all-identical | `["r","a","c","e","c","a","r"]`, `["z"]*7` | **The test itself is the bug** — output equals input, so a function that does nothing still passes | Handled correctly, but never rely on such a case as evidence; use a non-palindrome |
| Non-alphabetic printable ASCII | `list("a 1!~ Z")` | Case-folding, `isalpha()` filtering, or treating spaces as delimiters | Characters are opaque values; only positions are touched |
| Maximum input, `n = 10^5` | 100,000 characters | A recursive implementation hitting Python's ~1000-frame recursion limit; or `insert(0, …)` making it quadratic | Iterative loop, 50,000 swaps, about 3 ms, constant stack |

---

# 14. Dry Run the Optimal Solution

`s = ["h", "e", "l", "l", "o"]`, `n = 5`:

| iteration | left | right | s before the swap | swap | s after |
| --------- | ---: | ----: | ----------------- | ---- | ------- |
| 1 | 0 | 4 | `h e l l o` | `h` ↔ `o` | `o e l l h` |
| 2 | 1 | 3 | `o e l l h` | `e` ↔ `l` | `o l l e h` |
| — | 2 | 2 | `o l l e h` | condition `2 < 2` is false → exit | `o l l e h` |

Two swaps for five characters, and the middle `l` at index 2 is never written. Note that
`left + right` is `4 = n - 1` on every row, which is the invariant made visible.

---

# 15. How I Would Explain This While Coding

> "Reversal sends index `i` to index `n-1-i`, and that mapping is its own inverse — `i`'s
> partner's partner is `i`. So the permutation is just a pile of independent two-element swaps,
> which is why I can do it in place without a buffer: when I overwrite one of the pair, the
> character I'm destroying is going into the slot I'm reading from.
>
> So: `left` at 0, `right` at the last index, swap, step both inwards, stop when they meet. The
> condition is `left < right`, strictly — with `<=` I'd do one pointless self-swap on odd
> lengths, and with `!=` the pointers would step past each other on even lengths and never
> compare equal, which crashes.
>
> That's `n//2` swaps, so linear time, constant space, and I return nothing — the caller reads
> the list they handed me."

---

# 16. How I Should Code It in an Interview

1. Initialise both pointers on one line: `left, right = 0, len(s) - 1`.
2. Write `while left < right:` and say "strictly less than" as you type it.
3. Swap with a tuple assignment — in Python it needs no temporary and reads as one atomic step.
4. Move **both** pointers, inside the loop body.
5. Write no `return` statement at all.

Order-of-operations traps that actually bite here:

> **`left < right`, never `left != right`.** On an even-length list the pointers step *over* each
> other without ever being equal, so the loop keeps going: `right` goes negative, and Python
> silently reinterprets that as an index from the far end, so the loop starts undoing its own
> earlier swaps before finally raising `IndexError` when `left` walks off the end. I ran this:
> `["a","b"]` and `["a","b","c","d"]` both raise `IndexError`, while `["a","b","c"]` terminates
> correctly. A bug that only appears on even lengths is exactly the kind that survives a casual
> test.

> **`left <= right` is wasteful, not wrong.** On odd lengths it performs one extra swap of the
> middle element with itself — `abcde` takes 3 swaps instead of 2 — and still produces the
> correct output. If you write it, notice it and tighten it; do not panic about it.

> **Move both pointers.** Forgetting `right -= 1` gives an infinite loop that repeatedly swaps
> the same two positions, flipping them back and forth forever.

> **Do not rebind `s`, and do not `return s`.** The signature returns `None` and the judge reads
> the argument. `s = s[::-1]` inside the method builds a new list, points the local name at it,
> and leaves the caller with the original order — a silent no-op that passes any palindrome test
> you happen to try.

One more thing to say out loud rather than write: `s.reverse()` solves this in one call, in
place, in `O(1)` space. Naming it shows you know the standard library; writing the loop anyway
shows you know what it does. Say the sentence, then write the loop.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
s = ["h","e","l","l","o"]
Expected: ["o","l","l","e","h"]
Odd length, non-palindrome. Catches an off-by-one in the initial `right`, and confirms the
middle character stays put.
```

```text
s = ["a","b","c","d"]
Expected: ["d","c","b","a"]
Even length. This is the case that exposes `while left != right`, which crashes here with an
IndexError while working fine on odd lengths.
```

```text
s = ["a"]
Expected: ["a"]
Minimum input. Catches any loop structure that forces at least one iteration, and any code
that indexes s[1] or assumes a pair exists.
```

```text
s = ["a","b","c"]  passed to a function that does `s = s[::-1]`
Expected: ["c","b","a"], actual: ["a","b","c"]
The rebinding no-op. Worth running deliberately: note that ["r","a","c","e","c","a","r"] and
["z","z","z"] both "pass" against this bug, which is why a palindrome must never be your only
test case.
```

```text
s = list of 100000 random printable characters
Expected: exactly s reversed, in well under a second
Maximum constraint. Catches a quadratic insert(0, ...) build and catches a recursive
implementation blowing Python's default recursion limit.
```

---

# 18. Common Interview Mistakes

- **`s = s[::-1]`** — rebinds the local name and mutates nothing. The single most common wrong
  answer, and it is invisible if you only test palindromes.
- **`s[:] = s[::-1]`** — this one *does* mutate the caller's list and is correct output-wise, but
  `s[::-1]` allocates an `n`-element temporary first, so it is `O(n)` space and fails the stated
  requirement. It also sidesteps the entire exercise. Mention it, do not submit it.
- **`return s`** — the signature is `-> None`. Returning the list is harmless on LeetCode but
  signals you did not read the contract; in a real code review it changes the API.
- **`while left != right`** — crashes on even-length inputs, works on odd ones. See section 16.
- **Building the result with `result.insert(0, ch)`** — `O(n²)` because every insert at index 0
  shifts the whole list. At `n = 10^5` it does not finish.
- **Reaching for `reversed(s)` or `s[::-1]` and calling it `O(1)` space.** Both produce or imply
  a second sequence. `reversed(s)` returns a lazy iterator, which *is* `O(1)`, but you still have
  to materialise it somewhere to write back — and if you write it back into `s` while iterating,
  you corrupt your own source.
- **Writing it recursively without mentioning the stack.** `O(n)` frames, and Python's default
  recursion limit of about 1000 means it raises `RecursionError` long before `n = 10^5`. It is a
  fine answer to "can you do it recursively?", but it does not satisfy `O(1)` memory.
- **Testing only with palindromes.** `"racecar"`, `"aa"`, `"aba"` all pass against a function
  that does nothing at all.

---

# 19. Pattern Recognition

## Main Pattern

**Converging two pointers with in-place swaps:** start at both ends, process the pair, step
inwards, stop when they meet.

## What clues should make me think of it?

- The words **"in place"** and **"`O(1)` extra memory"** appearing together in the statement.
- The transformation pairs position `i` with position `n-1-i`, or more generally, the work is
  defined on pairs drawn from opposite ends of a sequence.
- The permutation is an **involution** — applying it twice is the identity — so every cycle has
  length at most 2 and a swap suffices. This is the property to check before assuming `O(1)`
  space is reachable.

## When should I NOT use this pattern?

- When the container is **immutable**. Reversing a Python `str` cannot be done in place at all;
  `s[::-1]` and `O(n)` space is the only option, and that is not a failure of technique.
- When the permutation has **long cycles** — rotating an array by `k`, for instance. Swapping
  ends does not help; you need cycle-following with a saved start value, or the three-reversal
  trick (`reverse(all); reverse(first k); reverse(rest)`), which is this pattern used three
  times as a subroutine.
- When you must **preserve the original order** for a later step. In-place is destructive.
- When the two ends interact through more than a swap — a merge, say — and you need a
  destination buffer anyway.

## Related pattern

The same two-pointer walk with the swap replaced by something else covers a whole family:
**compare** the ends instead of swapping and you have *Valid Palindrome* (LC 125); **skip**
positions that fail a predicate before swapping and you have *Reverse Vowels of a String*
(LC 345); apply the whole reversal three times on different ranges and you have *Rotate Array*
(LC 189). Reverse String is the base case worth having in muscle memory precisely because those
build on it.

---

# 20. Interview Follow-Ups

**"Do it recursively."**
Swap `s[left]` and `s[right]`, then recurse on `left + 1, right - 1`, with the base case
`left >= right`. It is correct and it is why `Recursion` is one of this problem's tags — but be
straight about the cost: `n/2` stack frames, so `O(n)` memory, which violates the stated
requirement, and Python's default recursion limit (~1000) raises `RecursionError` well before
`n = 10^5`. In a language with tail-call elimination this would compile to the same loop; CPython
does not do that.

**"What if the input were a `str` instead of a list?"**
Then in-place is impossible — Python strings are immutable — and `return s[::-1]` is the correct
answer at `O(n)` time and `O(n)` space. The `O(n)` space is forced by the type, not by the
algorithm, and saying that clearly is the point of the question.

**"Reverse only the vowels, leaving everything else in place."**
LC 345. Same converging walk; advance `left` while it is not a vowel, retreat `right` while it is
not a vowel, then swap. Still `O(n)` time and `O(1)` space, because each pointer only ever moves
inwards, so their total travel is bounded by `n`.

**"Reverse the words in a sentence, not the characters."**
LC 151. Reverse the entire character array, then reverse each word-range back. Two passes,
`O(1)` extra space if the input is mutable. This is the same trick as `Rotate Array` and is the
standard way to turn a "reverse at one granularity" problem into two applications of this
solution.

**"What if the characters were multi-byte — UTF-8 bytes, or UTF-16 code units?"**
Then a naive positional reversal corrupts every multi-unit character, since it reverses the units
*within* each character too. The fix is the same word-reversal trick one level down: reverse the
whole buffer, then re-reverse each multi-unit sequence. LeetCode sidesteps this by handing you a
list of whole characters and promising printable ASCII — worth pointing out, because it shows you
know why the promise is there.

---

# 21. Alternative Optimal Approach

**`s.reverse()`.**

The list method reverses in place with `O(1)` extra space and `O(n)` time — the same complexity
as the loop, with the swap loop running in C rather than in the interpreter, so it is several
times faster in wall-clock terms.

```python
from typing import List


class Solution:
    def reverseString(self, s: List[str]) -> None:
        s.reverse()
```

This is the right answer in production and the wrong answer in an interview for this specific
problem, because the exercise *is* the loop. Say the line, then write the loop.

For completeness, the third option, `s[:] = s[::-1]`, also mutates the caller's list correctly —
but `s[::-1]` builds a full copy before the slice assignment, so it is `O(n)` space and fails the
stated constraint. All three produce identical output; only two of them meet the requirement, and
only one of them answers the question being asked.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Converging two pointers, in-place swap
**Brute Force:** Build a reversed copy, then write it back into `s`
**Brute Time:** Θ(n) — already time-optimal; the problem is the `O(n)` buffer
**Bottleneck:** Space, not time. The copy holds only characters `s` already contains.
**Key Insight:** Reversal is an involution — `i` pairs with `n-1-i` and nothing else — so every
cycle has length 2 and a swap needs no parking space
**Optimal Algorithm:** `left = 0`, `right = n-1`; while `left < right`: swap, `left += 1`,
`right -= 1`
**Optimal Time:** Θ(n) — exactly `floor(n/2)` swaps, no early exit
**Optimal Space:** O(1)
**Invariant:** `left + right == n - 1` always; `s[0:left]` and `s[right+1:]` are final,
`s[left:right+1]` is untouched original
**Main Edge Case:** Even length — `while left != right` steps the pointers past each other and
raises `IndexError`, while working fine on odd lengths
**Main Coding Trap:** `s = s[::-1]` rebinds a local name and mutates nothing; the method must
write through `s[i]` and return `None`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py` files, no
notebooks. Searching by title, by the LeetCode slug `reverse-string`, and by the normalised
filename `109_reverse_string` found nothing to compare against.

If an implementation appears here later, three checks settle it: (a) does it mutate through
`s[i]` rather than rebinding `s`, which is the difference between working and silently doing
nothing; (b) is the loop condition `left < right` rather than `left != right`, since the latter
raises `IndexError` on even-length inputs; and (c) does it avoid allocating an `n`-element
temporary such as `s[::-1]`, which would make it `O(n)` space and miss the one requirement the
problem actually states. Run any candidate against a non-palindrome — a palindrome test passes
even for a function that does nothing.
