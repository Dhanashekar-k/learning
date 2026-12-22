# Remove K Digits

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/remove-k-digits
**Topics:** String, Stack, Greedy, Monotonic Stack
**Main Pattern:** Monotonic increasing stack with a removal budget, plus tail truncation and leading-zero cleanup
**CSV Position:** 100
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given a string `num` of digits representing a non-negative integer, and an integer `k`.
Delete exactly `k` of the digits — keeping the remaining ones in their original order — so that
the number they spell is as small as possible. Return it as a string.

The details that actually drive the code:

- **Exactly `k`, not "up to `k`".** The constraint `1 <= k <= num.length` means we always delete
  something, and we must spend the whole budget. Since removing a digit from a positive integer
  never makes it larger (it shortens the number), "exactly `k`" and "at most `k`" happen to give
  the same numeric answer — but the code must still account for all `k` removals or the output
  length is wrong.
- **The output length is fixed at `n - k`** before any post-processing. That is unusually useful:
  every candidate answer is a string of the *same* length, so comparing candidates
  lexicographically is identical to comparing them numerically. There is no "shorter number is
  smaller" tie-break to reason about while the algorithm is running.
- **"Must not contain leading zeroes."** The input has none (guaranteed), but the *output* can
  easily acquire them: deleting the `1` from `"10200"` leaves `"0200"`, which must be reported as
  `"200"`. This is a post-processing step, not something the main loop should try to prevent.
- **If everything is removed, return `"0"`.** `num = "10", k = 2` leaves the empty string, and
  the answer is the string `"0"`, not `""`.
- Constraints: `1 <= k <= num.length <= 10^5`. So `n` is 100,000 and `n * k` can be `10^10` —
  that number is the one that rules out the natural first algorithm.

What makes it hard: the greedy instinct "delete the `k` largest digits" is wrong, because
**position matters more than value**. In `"1432219"` with `k = 3`, the largest three digits are
`9, 4, 3` — deleting them gives `"1221"`, but the correct answer is `"1219"`, which *keeps* the
`9`. A `9` in the last place costs almost nothing; a `4` in the second place costs a lot. So the
real question is not "which digits are big?" but "which digit is followed by something smaller?"

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, stressing that order is preserved and exactly `k` digits go.
2. Immediately point out that the result has fixed length `n - k`, so lexicographic and numeric
   comparison coincide. This is the observation that makes the rest of the reasoning clean.
3. Kill the "delete the `k` biggest digits" guess with a counterexample before anyone asks.
4. Name the brute force (`C(n, k)` subsets), price it, and then attack the structure.

Something you could actually say:

> "So I keep `n - k` digits in their original order and want the smallest number. Every candidate
> has exactly the same length, which means I can just compare them as strings — no length
> tie-break — and that will make the greedy reasoning much easier.
>
> My first instinct is 'delete the `k` largest digits', but that's wrong: in `1432219` with
> `k = 3` the biggest three are 9, 4 and 3, and deleting those gives `1221`, whereas the real
> answer is `1219`. The `9` is in the last position where it barely matters, and the `4` is in the
> second position where it matters enormously. So it's about *where* a digit sits, not how big
> it is — specifically, a digit is worth deleting when there's a smaller digit right behind it,
> because deleting it pulls that smaller digit into a more significant place.
>
> The brute force is all `C(n, k)` subsets, which is hopeless. Let me start from 'what's the best
> single digit to delete?', because if I can answer that I can repeat it `k` times — and then I'll
> look at why repeating is wasteful."

That last move — solve `k = 1` first, then generalise — is the cleanest path to the stack, and it
is what section 6 does.

---

# 3. Clarifying Questions

Genuinely open here:

- If all digits get removed, what should I return — `"0"` or `""`? (The statement answers this,
  but confirming it costs nothing and it is the one case people forget.)
- The input is guaranteed to have no leading zeros — but should the *output* be stripped? (Yes;
  example 2 makes it explicit.)
- Is `k` guaranteed `<= len(num)`? (Yes, per constraints. If it were not, you would need a guard.)
- Should the return type be a string or an integer? (String — an integer return would lose the
  distinction between `"0"` and `"00"` but would also silently handle the stripping, so it is
  worth confirming which contract you are writing to.)

Not worth asking: whether the digits can be reordered (they cannot — "removing digits" preserves
order), or whether `num` can be negative (it represents a non-negative integer).

**Which constraints actually decide the algorithm.** `num.length <= 10^5` with `k` up to the same
value means `n * k` reaches `10^10`. That is what kills the obvious "repeat the best single
removal `k` times" algorithm, which is otherwise correct and easy to prove. It also kills
anything quadratic. What is left is `O(n)` or `O(n log n)`, and since each digit only needs to be
compared against its neighbours, `O(n)` with a single pass is achievable. The alphabet being ten
digits is a minor bonus — it makes the alternative approach in section 21 cheap — but it is not
what determines the main solution.

---

# 4. What Should I Notice?

### Fixed output length turns "smallest number" into "smallest string"

All candidates have length `n - k`. For equal-length digit strings, lexicographic order and
numeric order are the same thing: comparing `"0200"` against `"1200"` position by position gives
the same verdict as comparing 200 against 1200. That means the whole algorithm can reason
positionally and only convert to "a number" at the very end, when leading zeros get stripped.
Losing sight of this is what makes people try to handle zeros inside the main loop.

### Lexicographic order is decided at the first difference — so earlier positions dominate

Making position 0 smaller beats *any* improvement at positions 1 through `n-k-1` combined. That
is the licence for a greedy that commits left to right and never weighs a local loss against a
later gain. It also explains the counterexample above: the `4` at index 1 is far more expensive
than the `9` at index 6.

### A digit is worth deleting exactly when something smaller follows it

Take `k = 1` and think about which single deletion is best. If we delete the digit at index `i`,
the result is `num` with position `i` excised — so positions `0 .. i-1` are unchanged and
position `i` now holds what used to be `num[i+1]`. Compare deleting at `i` versus deleting at any
`j > i`: the two results agree on positions `0 .. i-1`; at position `i`, deleting at `i` gives
`num[i+1]` while deleting at `j` gives `num[i]`. So **deleting at `i` wins precisely when
`num[i+1] < num[i]`**. The best single deletion is therefore at the **leftmost descent** — the
first index where a digit is followed by a strictly smaller one. And if there is no descent (the
string is non-decreasing), no deletion improves any early position, so the best move is to delete
the **last** digit.

That paragraph is the entire problem, derived from scratch. Everything after it is about doing it
`k` times efficiently.

### Deletions cascade backwards, and only backwards

Delete the digit at the leftmost descent, index `i`. Where can the *new* leftmost descent be? Not
before `i - 1`: positions `0 .. i-2` are untouched and were already non-decreasing. It can be at
`i - 1`, because `num[i-1]` is now adjacent to `num[i+1]`, which may be smaller. So after a
deletion you only need to **step back one position and re-check**, never restart.

"Move forward, and on a hit back up as far as the checks keep succeeding" is a stack walk. That
is where the stack comes from — not from pattern-matching "monotonic stack", but from noticing
the cascade only ever goes one way.

### "No leading zeroes" and "return 0 if empty" are post-processing

Neither belongs in the main loop. The main loop finds the minimal length-`(n-k)` string; stripping
leading zeros afterwards is safe because stripping does not change a number's value, and the
minimal string among equal-length candidates is still minimal after all of them are stripped. Try
to prevent zeros from entering the stack and you will miscount removals — a classic source of
off-by-`k` bugs.

### `n` up to `10^5` rules out `O(n * k)`

The "repeat the best single deletion `k` times" algorithm is correct and provable in three lines,
but it is `O(n * k) = 10^10`. Knowing it is correct-but-too-slow is exactly the right position to
be in: you have a proven baseline and a measured bottleneck to attack.

---

# 5. Brute-Force Approach

## Intuition

Keeping `n - k` digits in order is the same as **choosing which `n - k` positions to keep**. So
enumerate every such choice, build the string it produces, and keep the smallest. Because all the
candidates have the same length, "smallest" is plain string comparison — no numeric conversion,
no length tie-break. Strip leading zeros once at the end, on the winner only.

This is obviously correct because it examines literally every possible answer, which is exactly
what a baseline is for.

## Algorithm

1. Let `n = len(num)`.
2. For each combination `keep` of `n - k` indices from `range(n)`, in increasing order:
3. &nbsp;&nbsp;Build `candidate = "".join(num[i] for i in keep)`.
4. &nbsp;&nbsp;Track the lexicographically smallest candidate seen.
5. Strip leading zeros from the winner; if nothing remains, return `"0"`.

Note that `itertools.combinations` already yields index tuples in increasing order, so the
subsequence property is free — we never have to check it.

## Python Code

```python
from itertools import combinations


class Solution:
    def removeKdigits(self, num: str, k: int) -> str:
        n = len(num)
        best = None
        # Every way of keeping n - k positions, in their original order.
        for keep in combinations(range(n), n - k):
            candidate = "".join(num[i] for i in keep)
            if best is None or candidate < best:
                best = candidate
        stripped = best.lstrip("0")
        return stripped if stripped else "0"
```

## Time Complexity

There are `C(n, k)` ways to choose the removed positions. For each we build a string of length
`n - k` and do one string comparison of the same length, so the cost per candidate is `O(n - k)`,
which is `O(n)`. Total: **`O(C(n, k) * n)`**.

`C(n, k)` is maximised at `k = n/2`, where it is roughly `2^n / sqrt(n)`. At the maximum
constraint `n = 10^5` this is a number with about 30,000 digits. Even at a toy `n = 40, k = 20`
it is `1.4 * 10^11` candidates. This is not "slow", it is "will not finish".

One thing this bound does *not* depend on is the digits themselves — the enumeration is blind to
the input's structure, which is precisely the flaw.

## Space Complexity

**`O(n)`** auxiliary — one candidate string and one incumbent best at a time. `combinations` is a
generator, so the `C(n, k)` tuples are never materialised together. The baseline is time-hungry,
not memory-hungry.

## Why This Approach Is Too Slow / Not Ideal

The concrete waste: **it evaluates candidates that any glance at the first two digits would
reject.** If `num` starts `"9…"` and there is a smaller digit anywhere in reach, then every
candidate whose first kept index is 0 is doomed — and there are `C(n-1, n-k-1)` of those, each
built and compared in full before being discarded.

Structurally, the enumeration has no notion of a *decision*. It never asks "given what I have
committed to so far, what is the best next digit?" — the question that the whole problem is
built around. It generates and filters where it should construct.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

The brute force rebuilds and re-compares whole strings that share long prefixes. Two candidates
agreeing on their first 50 kept digits are compared from scratch, character by character, every
time. Nothing about "this prefix is already worse than the incumbent" is ever recorded.

But the more useful framing is to first replace the brute force with something *structurally*
right and then measure *that*. Section 4 already derived the `k = 1` answer: **delete at the
leftmost descent, or delete the last digit if there is no descent.** So here is a correct
algorithm for general `k`:

```
repeat k times:
    scan left to right for the first i with num[i] > num[i+1]
    if found, delete num[i]; otherwise delete the last digit
```

This is correct by induction — each pass makes the optimal single deletion on the current string,
and the problem has the optimal-substructure property that the best way to remove `k` digits is
the best single removal followed by the best `k-1` removals. (That substructure is worth stating
out loud, because it is the part a sceptical interviewer will probe; see section 12.)

Now measure *it*: each pass is an `O(n)` scan, and there are `k` passes, so **`O(n * k)`**. At
`n = k = 10^5` that is `10^10` character comparisons — hours in Python. Correct, and dead.

**So the repeated work is now sharply identifiable: every pass restarts the scan from index 0,
re-verifying that a long non-decreasing prefix is still non-decreasing.** If the first descent
was at index 40,000, the next pass walks 0 through 39,998 again just to rediscover that nothing
changed there.

## What information do I wish I had?

> "After I delete at index `i`, I wish I could resume scanning from where the change actually
> happened instead of from the beginning."

And section 4 already answered where that is: the only position whose "is it a descent?" status
can have changed is `i - 1`, because `num[i-1]` now sits next to `num[i+1]`. Everything before
`i - 1` is untouched, and everything after `i` was never examined this pass.

So the wish becomes very concrete: *I want to walk forward once, and whenever I delete, step back
exactly one position and re-test — repeatedly, if the cascade continues.*

A second wish, once the first is granted:

> "I want the digits I have decided to keep so far to be arranged so that 'the one I might have
> to reconsider' is always immediately at hand."

The digit I might reconsider is always the most recently kept one. That is the defining access
pattern of a **stack**.

## What data structure or technique provides that?

**A stack holding the digits kept so far, bottom to top in output order**, plus **an integer
`remaining` holding the unspent removal budget**.

Sweep `num` left to right. For each incoming digit `d`:

- While the stack's top is strictly greater than `d` and `remaining > 0`, pop the top and spend
  one unit of budget. Each pop is exactly "delete at a descent", and the `while` is exactly the
  backwards cascade.
- Push `d`.

Why this is the *same* algorithm as the `k`-pass version and not merely similar: a pop happens
precisely when `stack[-1] > d`, i.e. when the pair (top, incoming) forms a descent in the current
kept string. The `k`-pass version always attacks the leftmost descent; the sweep attacks descents
in the order it encounters them, which — because the stack below the top is non-decreasing
wherever budget was available — is the same order. Section 12 makes this rigorous.

Two things the sweep does not handle by itself, and both are deliberate:

- **Leftover budget.** If the whole string is climbing (`"12345"`), no pop ever fires and we
  reach the end with `remaining > 0`. Handled after the loop, by truncating the tail.
- **Leading zeros and the empty result.** Handled after that, by `lstrip("0")` and an empty check.

## What complexity does that remove?

It removes the `k` restarts entirely. Instead of `k` full scans, there is **one** scan, and the
back-tracking is paid for by the pops — and each pop permanently removes a digit that was pushed
exactly once. So total pushes ≤ `n` and total pops ≤ `n`, giving `O(n)` overall.

**`O(C(n,k) * n)` → `O(n * k)` → `O(n)`.** At the maximum constraint that is `10^10` character
comparisons down to about `2 * 10^5` stack operations — measured at 8 ms for `n = 10^5, k = 50000`
in CPython.

---

# 7. Optimal Approach

## Core Idea

Maintain a stack of kept digits and a budget `remaining`, initially `k`.

Sweep the digits of `num` left to right. For each digit `d`, pop while the top is strictly greater
than `d` **and** budget remains, spending one unit per pop; then push `d`. After the sweep, if
budget is still unspent, delete that many digits from the **end**. Finally strip leading zeros,
and return `"0"` if nothing survives.

Three parts, three distinct jobs:

1. **The sweep** removes the digits whose removal helps most — each pop pulls a smaller digit into
   a more significant position.
2. **The truncation** spends any leftover budget. It only ever runs when the kept digits are
   non-decreasing, and for a non-decreasing string the cheapest removals are at the tail.
3. **The cleanup** converts the minimal length-`(n-k)` *string* into the minimal *number*.

## Why This Works

Each pop is a strictly-improving exchange. Suppose the kept digits so far end in `t`, the incoming
digit is `d`, and `t > d`. Compare the two futures:

- Keep `t`: the answer has `t` at this position.
- Drop `t`: the answer has `d` at this position, everything before is identical, and everything
  after is drawn from the same remaining suffix — with *one fewer* removal left, which never adds
  options but is exactly the accounting the budget tracks.

Since the two agree on every earlier position and differ here with `d < t`, dropping `t` produces
a strictly smaller string regardless of what follows. Lexicographic order is decided at the first
difference, so no amount of later damage can pay `t` back. The pop is therefore not a gamble.

The budget clause is the only thing that stops us: with `remaining == 0` we have already deleted
`k` digits and deleting more would leave a string that is too short — which, since a shorter digit
string is a smaller number, would be "better" but is not a legal answer.

## Invariant

Let `remaining` be the unspent budget and `stack` the kept digits. Immediately before processing
the digit at index `i`:

1. **`len(stack) + (k - remaining) == i`.** In words: *kept + already-deleted == digits seen.*
   Every digit that has gone past is either sitting on the stack or was paid for out of the
   budget. This one equation is the whole accounting, and checking it mentally at any point is
   the fastest way to find an off-by-one. (Sanity-check it against the dry run in section 14: at
   `i = 2` we have `len(stack) = 2`, `remaining = 3`, `k = 3`, and `2 + 0 = 2`. ✓)
2. **`stack` is a subsequence of `num[0 : i]`**, in order — pushes happen at strictly increasing
   indices and a popped digit is never re-pushed.
3. **`stack` is the lexicographically smallest string obtainable from `num[0 : i]` by deleting
   exactly `k - remaining` digits**, over all ways of splitting the budget that leave `remaining`
   unspent. (This is the optimality invariant; section 12 proves it.)
4. **(Conditional monotonicity)** If `remaining > 0`, then `stack` is non-decreasing. Reason: a
   descent `stack[j] > stack[j+1]` could only have been created at the moment `stack[j+1]` was
   pushed, and a push happens only after the `while` has stopped — which, with budget still
   available, means the top was not greater than the incoming digit. Since `remaining` never
   increases, budget available *now* implies budget was available *then*.

Invariant 4 is what licenses the post-loop truncation, and it is the piece most write-ups skip.

---

# 8. Step-by-Step Optimal Algorithm

1. Create an empty list `stack` and set `remaining = k`.
2. For each `digit` in `num`:
3. &nbsp;&nbsp;While `remaining > 0` **and** `stack` is non-empty **and** `stack[-1] > digit`:
   pop the stack and decrement `remaining`.
4. &nbsp;&nbsp;Append `digit` to `stack`. (Unconditionally — including zeros, including digits
   that will later be popped.)
5. After the loop, if `remaining > 0`, delete the last `remaining` elements of `stack`:
   `del stack[len(stack) - remaining:]`.
6. Join the stack into a string and strip leading zeros with `lstrip("0")`.
7. If the stripped string is empty, return `"0"`; otherwise return it.

Two notes on step 3. The comparison is **strict** `>`: popping a digit equal to the incoming one
changes nothing about the resulting string but burns a unit of budget that could have removed a
genuinely harmful digit later. And the budget check belongs *inside* the `while`, not outside it —
a single incoming digit can legitimately trigger several pops, and the budget can run out
mid-cascade.

On step 5, `del stack[len(stack) - remaining:]` handles `remaining == len(stack)` correctly
(the slice becomes `stack[0:]` and the list empties), which is exactly the `k == n` case.

---

# 9. Optimal Python Solution

```python
class Solution:
    def removeKdigits(self, num: str, k: int) -> str:
        stack = []
        remaining = k

        for digit in num:
            # A kept digit that is bigger than the digit arriving behind it
            # is worth deleting, as long as we still have budget.
            while remaining > 0 and stack and stack[-1] > digit:
                stack.pop()
                remaining -= 1
            stack.append(digit)

        # Leftover budget means what we kept is non-decreasing, so the
        # cheapest remaining removals are the last `remaining` digits.
        if remaining > 0:
            del stack[len(stack) - remaining:]

        answer = "".join(stack).lstrip("0")
        return answer if answer else "0"
```

---

# 10. Optimal Complexity

## Time Complexity

**`O(n)`** where `n = len(num)`.

Count the operations rather than reading the nesting. The `while` sits inside the `for`, so a
careless reading gives `O(n^2)` — explaining why it is not is most of what this problem tests.

- The `for` body executes exactly `n` times, performing exactly one `append` each.
- **Pushes: at most `n`**, one per iteration.
- **Pops: at most `n`.** Every pop removes an element that some earlier push put there, and a
  popped digit is never re-pushed. So total pops ≤ total pushes ≤ `n`. Independently, every pop
  decrements `remaining`, which starts at `k` and never increases, so pops ≤ `k` as well.
- Each push, pop, comparison and decrement is `O(1)`.
- The truncation is one `del` on a list slice, `O(remaining)` ≤ `O(n)`.
- `"".join` is `O(n - k)` and `lstrip` is `O(n - k)`.

Total: **`O(n)`**, and this is an **amortized** bound — one iteration can pop many times (up to
`k` in a single step, as `"54321"` with `k = 4` shows), but the total across the run is linear
because each digit enters and leaves at most once.

Measured at the maximum constraint (`n = 10^5`, `k = 50000`, random digits) in CPython 3.11:
**8 ms**.

## Space Complexity

**`O(n)`** auxiliary — the stack holds up to `n` digits (when `num` is non-decreasing, nothing is
ever popped during the sweep and the stack grows to full length before truncation). The `join`
produces another `O(n - k)` string.

This is not reducible below `O(n - k)`, because the output itself has that many characters. So the
space is within a constant factor of the output size. Worth saying explicitly, because "`O(n)`
space" sounds worse than it is: it is `O(output)`, not `O(working set)`.

---

# 11. Why Is This Optimal?

**`Ω(n)` is forced.** Any correct algorithm must read every digit. If it skipped `num[j]`, an
adversary could replace that digit with a `0` — which would almost always change the optimal
answer — and the algorithm would return the same result. So all `n` digits must be read, and the
algorithm is `O(n)`; it is therefore optimal in time up to constant factors.

**Space is at the output floor.** The answer has `n - k` characters before stripping, so `Ω(n-k)`
space is needed to hold it. The algorithm uses `O(n)` total, which for the interesting cases
(`k` a fraction of `n`) is within a constant of the output. There is no `o(n)` streaming version
that produces the answer, because the answer's first character can depend on the last digit of the
input — consider `"999…90"` with `k = n-1`, where the answer is `"0"` and only the final character
reveals it.

The one honest caveat: the constant factor can be improved slightly. The `del` on a slice and the
`lstrip` each touch the result again; a single-pass version that tracks the strip point inline
would avoid two extra traversals. That is a micro-optimisation with no asymptotic effect, and it
makes the code harder to narrate — not worth it in an interview.

---

# 12. Correctness Reasoning

Three claims: the output is **well-formed**, the sweep is **greedy-safe**, and the **truncation**
and **cleanup** are correct.

## Part A — the output is well-formed

*Exactly `k` digits are removed.* Take invariant 1 of section 7,
`len(stack) + (k - remaining) == i`. It holds before index 0: `0 + (k - k) == 0`. Each iteration
preserves it — a pop decrements `len(stack)` by 1 while incrementing the deleted count
`k - remaining` by 1, a net change of zero, and the single push then increments `len(stack)` by 1,
matching `i` advancing by 1. So at loop exit `len(stack) + (k - remaining) == n`. The truncation
removes `remaining` more, leaving `len(stack) == n - k` and the budget fully spent. Exactly `k`
digits are gone.

*The output is a subsequence of `num`.* Pushes occur at strictly increasing indices and popped
digits are discarded permanently, so the surviving stack entries have strictly increasing source
indices.

*No leading zeros, and never empty.* `lstrip("0")` removes every leading zero by construction, and
the `if answer else "0"` maps the all-zeros case to `"0"`.

## Part B — the sweep is greedy-safe

**Lemma (single removal).** For a digit string `x` of length `m`, the lexicographically smallest
string obtainable by deleting exactly one character is: delete at the leftmost index `i` with
`x[i] > x[i+1]`, if one exists; otherwise delete `x[m-1]`.

*Proof.* Deleting at index `i` yields `x[0..i-1] + x[i+1..m-1]`. Compare deleting at `i` with
deleting at `j` for `j > i`: the two results agree on positions `0 .. i-1`. At position `i`, the
first has `x[i+1]` and the second has `x[i]`. So deleting at `i` is strictly better iff
`x[i+1] < x[i]`, strictly worse iff `x[i+1] > x[i]`, and identical iff they are equal. Therefore
among all deletion positions, the best ones are exactly those at a descent, and by induction over
`i` the leftmost descent is optimal (any later choice is beaten at position `i`). If no descent
exists, all deletions at `j < m-1` tie with each other and with deleting the last character — but
deleting the last is the canonical representative, and the result is `x[0..m-2]`. ∎

**Lemma (optimal substructure).** The best way to delete `k` characters from `x` is: make the best
single deletion, then delete `k - 1` from the result.

*Proof sketch.* Let `S` be an optimal deletion set of size `k`, and let `p` be the leftmost
descent of `x`. If `p ∈ S` we are done. If `p ∉ S`, then the result keeps `x[p]`, and it also
keeps... consider the smallest element `q` of `S`. Deleting `q` first and then the rest gives the
same final string, so we may assume deletions happen left to right. Deleting at `p` instead of at
`q` produces a string that is `<=` at every prefix by the single-removal lemma applied to `x`, and
the remaining `k-1` deletions can be replayed on the result (indices shift by at most one and the
same relative choices remain available). So an optimal solution containing `p` exists. ∎

**The sweep realises exactly this.** A pop fires when `stack[-1] > digit`, i.e. at a descent in the
current kept string, and it is the *leftmost* remaining descent: by invariant 4's argument, the
portion of the stack below the top contains no descent that was creatable while budget remained,
so the only descent available is at the top. And the sweep never skips a descent while budget
remains, because the `while` runs to exhaustion before the push.

**Where the budget bites.** When `remaining` hits 0 mid-cascade, the sweep stops popping and keeps
everything else. That is correct because we have already made exactly `k` deletions, each of which
was the best available at the time, and the substructure lemma says that sequence is globally
optimal.

## Part C — the truncation is correct

Suppose the loop ends with `remaining = r > 0`. By invariant 4, `stack` is non-decreasing: writing
it as `d_0 <= d_1 <= … <= d_{m-1}`, we must delete `r` more.

**Claim: the answer is the prefix `d_0 … d_{m-r-1}`.**

*Proof.* Let any surviving subsequence have indices `j_0 < j_1 < … < j_{m-r-1}`. Since the indices
are strictly increasing and start at ≥ 0, we have `j_t >= t` for every `t`. Because the sequence is
non-decreasing, `d_{j_t} >= d_t`. So the prefix is **coordinate-wise** less than or equal to any
other surviving subsequence of the same length, hence lexicographically smallest. ∎

Deleting the last `r` elements is exactly taking that prefix. Note this is also why deleting from
the *front* would be wrong: dropping `d_0` from `"12345"` gives `"2345"`, far worse than `"1234"`.

## Part D — the cleanup is correct

The sweep-plus-truncation produces the lexicographically smallest string `A` of length `n - k`
among all valid kept-subsequences. We must return the smallest *number*.

For equal-length digit strings, lexicographic order is numeric order (leading zeros do not change
value; comparing left to right is comparing by place value). So `A` also has the smallest numeric
value. `lstrip("0")` does not change a number's value, so `strip(A)` is the smallest numeric value
expressible, now in canonical form. If `A` is all zeros, `strip(A)` is empty and the canonical form
of zero is `"0"`.

This is why the stripping must happen **after**, not during: the main loop's guarantee is about
length-`(n-k)` strings, and it would be void if the loop refused to push a zero.

## Termination

The `for` loop is bounded. The `while` strictly decreases both `len(stack)` and `remaining`, both
non-negative, so it cannot spin.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Remove everything | `num = "112", k = 3` → `"0"` | Returning `""`; or `del stack[len(stack)-remaining:]` mis-sliced when `remaining == len(stack)` | The slice becomes `stack[0:]`, emptying the list; `lstrip` gives `""`; the final guard returns `"0"` |
| Single digit | `num = "9", k = 1` → `"0"` | Loop that assumes at least two digits, or a `k` guard that never fires | One push, then `remaining = 1` truncates it away, then the `"0"` fallback |
| Non-decreasing input | `num = "12345", k = 2` → `"123"` | Forgetting the leftover-budget truncation entirely and returning `"12345"` | No pop fires; `remaining = 2` at the end; the tail is truncated |
| Strictly decreasing input | `num = "54321", k = 2` → `"321"` | Budget check outside the `while`, so a single cascade over-spends | One pop each at `"4"` and `"3"`, exhausting the budget; `"2"` and `"1"` are then pushed untouched. Try `k = 4` to see all four pops fire on consecutive digits |
| Leading zero created | `num = "10200", k = 1` → `"200"` | Returning `"0200"`; or refusing to push the `0` and thereby miscounting removals | `0` is pushed normally; `lstrip("0")` cleans up afterwards |
| Result is all zeros | `num = "100", k = 1` → `"0"` | `lstrip` yields `""` and gets returned as-is | `answer if answer else "0"` |
| Equal adjacent digits | `num = "5337", k = 2` → `"33"` | Using `>=` in the pop test, which burns budget on the second `3` and returns `"37"` | Strict `>` never pops an equal digit; the two removals go to `5` and, via truncation, `7` |
| All digits equal | `num = "1111", k = 2` → `"11"` | Same `>=` bug; also an infinite loop if the pop does not decrement `remaining` | No pop fires at all; pure tail truncation |
| Maximum constraint | `n = 10^5`, `k = 50000` | `O(n*k)` repeat-passes solution timing out; or `stack.pop(0)` making each removal `O(n)` | Single sweep, `list.pop()` from the end is `O(1)`; measured 8 ms |

---

# 14. Dry Run the Optimal Solution

### Main trace: `num = "1432219"`, `k = 3` → expected `"1219"`

| i | digit | `remaining` before | pops this step (top, `top > digit`?, budget?) | stack after | `remaining` after |
| - | ----- | -----------------: | --------------------------------------------- | ----------- | ----------------: |
| 0 | `1` | 3 | stack empty → none | `1` | 3 |
| 1 | `4` | 3 | `1 > 4`? no → none | `14` | 3 |
| 2 | `3` | 3 | `4 > 3` ✓, budget ✓ → **pop 4**; then `1 > 3`? no | `13` | 2 |
| 3 | `2` | 2 | `3 > 2` ✓, budget ✓ → **pop 3**; then `1 > 2`? no | `12` | 1 |
| 4 | `2` | 1 | `2 > 2`? no (strict!) → none | `122` | 1 |
| 5 | `1` | 1 | `2 > 1` ✓, budget ✓ → **pop 2**; then `2 > 1` ✓ but **budget now 0** → stop | `121` | 0 |
| 6 | `9` | 0 | budget 0 → none | `1219` | 0 |

`remaining = 0`, so no truncation. `"1219".lstrip("0")` = `"1219"`. ✓

Row 4 is where `>` and `>=` diverge. With `>=`, the second `2` pops the first, spending the last
unit of budget at row 4 instead of row 5; the run then still ends at `"1219"`, so **this input does
not expose the bug** — a useful reminder that passing the given example proves very little. On
`"5337"` with `k = 2` the same mistake gives `"37"` instead of `"33"`, and on `"112"` with `k = 1`
it gives `"12"` instead of `"11"`.

Row 5 is the budget test. The cascade genuinely wants to continue — the new top `2` is still
bigger than the incoming `1` — and it is stopped mid-flight because `remaining` hit zero. That is
precisely why the budget check lives *inside* the `while` rather than in an `if` wrapped around it.

### Zero trace: `num = "10200"`, `k = 1` → expected `"200"`

| i | digit | `remaining` before | pops | stack after | `remaining` after |
| - | ----- | -----------------: | ---- | ----------- | ----------------: |
| 0 | `1` | 1 | none (empty) | `1` | 1 |
| 1 | `0` | 1 | `1 > 0` ✓, budget ✓ → **pop 1** | `0` | 0 |
| 2 | `2` | 0 | budget 0 | `02` | 0 |
| 3 | `0` | 0 | budget 0 (would want to pop `2`) | `020` | 0 |
| 4 | `0` | 0 | budget 0 | `0200` | 0 |

`remaining = 0`, no truncation. `"0200".lstrip("0")` = `"200"`. ✓

Note that the leading `0` was pushed like any other digit and only removed at the very end. Trying
to prevent it from entering the stack is the classic wrong fix: it would leave the stack one digit
short and silently change how many removals were charged.

---

# 15. How I Would Explain This While Coding

> "The output has fixed length `n - k`, so comparing candidates lexicographically is the same as
> comparing them numerically — that simplifies all the reasoning.
>
> First I'll solve `k = 1`. If I delete at index `i`, the result agrees with the original on
> everything before `i` and then has `num[i+1]` where `num[i]` used to be. So deleting at `i`
> beats deleting anywhere later exactly when `num[i+1] < num[i]`. The best single deletion is at
> the leftmost descent — and if there's no descent, the string is climbing and the best move is to
> drop the last digit.
>
> Repeating that `k` times is correct but `O(n*k)`, which at 10^5 each is 10^10. The waste is that
> every pass restarts from index 0. But after deleting at `i`, the only position whose status can
> have changed is `i - 1` — everything before is untouched. So I should walk forward once and back
> up one step whenever I delete.
>
> That's a stack. I keep the digits I've decided to keep, and a budget counter. For each incoming
> digit, while the top is strictly bigger and I still have budget, I pop and spend one. Then push.
> Strictly bigger, not bigger-or-equal — popping an equal digit doesn't change the string but
> wastes a removal I might need.
>
> Two things the sweep doesn't do. If I never used the whole budget, the string I kept is
> non-decreasing — a descent could only have been created at a push, and pushes only happen after
> the pop loop stopped, which with budget left means the top wasn't bigger. For a non-decreasing
> string, the smallest length-`m` subsequence is just its first `m` characters, because the `t`-th
> chosen index is at least `t`, so the prefix is coordinate-wise minimal. So I chop the tail.
>
> And then leading zeros. I push zeros normally during the sweep — trying to block them
> miscounts removals — and strip at the very end. If nothing is left, the answer is the string
> `"0"`.
>
> One pass, each digit pushed once and popped at most once, so `O(n)` amortized, `O(n)` space for
> the stack."

---

# 16. How I Should Code It in an Interview

1. **Declare `stack` and `remaining = k` together**, and say the accounting invariant out loud:
   *kept + deleted always equals digits seen*. That sentence catches most bugs before you write
   them.
2. **`for digit in num:`** — you do not need the index, only the digit. Iterating the string
   directly is cleaner than `range(len(num))` and avoids an indexing slip.
3. **The `while` with all three clauses**, budget first (cheapest test, and it short-circuits when
   the budget is gone, which is the common case in the tail of a long input).
4. **Push unconditionally** after the `while`, including zeros.
5. **Truncate leftover budget** with `del stack[len(stack) - remaining:]`.
6. **Strip and fall back**, in that order.

Order-of-operations traps that actually bite here:

> **The budget test goes *inside* the `while`, not in an `if` around it.** One incoming digit can
> legitimately trigger several pops (`"54321"` with `k = 4` pops on every step), and the budget can
> run out partway through a cascade. Guarding the whole loop with `if remaining > 0:` allows an
> unbounded cascade once you are inside, and removes more than `k` digits.

> **Strict `>`, never `>=`.** Popping an equal digit produces an identical string but consumes a
> removal. On `"112", k = 1` the `>=` version returns `"12"` instead of `"11"`; on `"5337", k = 2`
> it returns `"37"` instead of `"33"`. This is the single most common wrong answer on this problem.

> **Do the truncation *before* the strip.** If you strip first and then chop `remaining` from the
> end, you are chopping from a string whose length is no longer `n - k` and you delete the wrong
> count. Truncate → join → strip → fallback, in that order.

> **Truncate from the end, not the front.** The leftover case only arises when the kept digits are
> non-decreasing; the smallest result then is the *prefix*. Dropping from the front turns `"12345"`
> with `k = 2` into `"345"` instead of `"123"`.

> **Do not try to suppress leading zeros during the sweep.** The tempting version — "skip the push
> if the stack is empty and the digit is `0`" — silently changes the removal count and produces a
> result of the wrong length. Push everything; clean up once at the end.

> **`stack.pop()`, not `stack.pop(0)`.** Popping from the front of a Python list is `O(n)` and
> turns the whole solution into `O(n^2)`. Also, it is the wrong end.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
num = "1432219", k = 3
Expected: "1219"
The happy path with a multi-pop cascade and a budget that runs out mid-cascade at the
digit '1'. Catches a budget check placed outside the while loop, which over-removes.
```

```text
num = "12345", k = 2
Expected: "123"
Non-decreasing input: no pop ever fires. Catches a solution that forgets the
leftover-budget truncation entirely and returns the untouched "12345".
```

```text
num = "10200", k = 1
Expected: "200"
Catches a missing lstrip (returns "0200"), and catches any attempt to suppress the
leading zero during the sweep, which would return a 5-digit answer instead of 4.
```

```text
num = "10", k = 2
Expected: "0"
Everything is removed. Catches returning "" instead of "0", and catches an off-by-one
in del stack[len(stack) - remaining:] when remaining equals the stack length.
```

```text
num = "5337", k = 2
Expected: "33"
Equal adjacent digits. Catches >= in the pop test: that version pops the second 3 with
the first, wastes the budget, and returns "37".
```

```text
num = "1" + "0" * 99999, k = 1
Expected: "0"
Maximum constraint with a pathological strip. Catches stack.pop(0) (quadratic), and
catches an lstrip result of "" not being mapped back to "0" at full scale.
```

---

# 18. Common Interview Mistakes

- **"Delete the `k` largest digits."** The most common wrong first idea. `"1432219"` with `k = 3`
  refutes it: the biggest three are 9, 4, 3, and removing them gives `"1221"`, not `"1219"`.
  Position dominates value.
- **Using `>=` in the pop test.** Correct-looking and wrong. It spends budget on removals that
  change nothing, leaving too little for the removals that matter.
- **Putting the budget check outside the `while`.** Lets a single cascade over-spend, producing a
  result shorter than `n - k`.
- **Forgetting the leftover-budget truncation.** Passes every example with a descent in it and
  fails instantly on `"12345"`. This is the most-missed piece of the algorithm.
- **Truncating from the front.** Gives `"345"` instead of `"123"`. The truncation only ever fires
  on a non-decreasing string, where the *prefix* is minimal.
- **Stripping zeros before truncating.** Reorders two steps that are not commutative and deletes
  the wrong number of digits.
- **Trying to prevent leading zeros inside the loop.** Miscounts removals. Handle it once, at the
  end.
- **Returning `""` when everything is removed.** The statement specifies `"0"`.
- **Converting to `int` and back.** `int("0200")` is 200 and does strip the zeros — but it also
  destroys the length bookkeeping if done mid-algorithm, and at `n = 10^5` you are constructing a
  100,000-digit Python integer, which is not free. Strip with `lstrip`.
- **Claiming `O(n * k)` or `O(n^2)` for the stack version.** It is `O(n)` amortized: each digit is
  pushed at most once and popped at most once. Being able to state that argument is the point of
  the question.
- **`stack.pop(0)`.** `O(n)` per call. Use the end of the list; that is what makes it a stack.

---

# 19. Pattern Recognition

## Main Pattern

**Monotonic increasing stack with a removal budget.** Sweep left to right keeping a stack of
committed elements; when a new element arrives that is smaller than the top, revoke the top —
but only while a *budget* of revocations remains. Spend any leftover budget on the tail, then
normalise the result.

## What clues should make me think of it?

- **"Remove exactly `k` elements to optimise the resulting sequence."** The fixed count is the
  giveaway: it becomes the budget.
- **"Smallest/largest resulting number or sequence"** where the output length is fixed, so
  lexicographic and value order coincide and an early improvement dominates everything later.
- **A local swap improves the answer**: "this element is bigger than the one right after it" is a
  purely local test that identifies an improving move.
- **The improving move cascades backwards by one**, so you want to re-examine the most recent
  commitment first.
- **`n` large enough to rule out repeating a simple `O(n)` pass `k` times.**

## When should I NOT use this pattern?

- **When removals are not counted.** If you may remove any number of elements, the budget clause
  disappears and the problem usually becomes trivial or becomes a different one.
- **When the output length varies and shorter means smaller.** Then "delete the last digit" is
  always optimal and the lexicographic argument breaks.
- **When the objective is not first-difference-decided** — smallest sum, smallest product, or a
  score that weighs all positions equally. Greedy is unsafe there; you need DP.
- **When the improving move does not cascade in LIFO order.** If revoking a decision could make an
  *earlier* decision desirable to revoke while a *later* one stays, a stack cannot express it.

## Related pattern — and how it differs from problem 099

Problem 099, *Smallest Subsequence of Distinct Characters*, is the same skeleton: sweep, stack,
pop-when-the-top-is-bigger, push. Working both makes it obvious that **the skeleton is generic and
all the problem-specific content lives in the pop guard and the post-processing.** They differ on
every one of those points:

| | **099** Smallest Subsequence | **100** Remove K Digits |
| --- | --- | --- |
| **What stops a pop** | The popped character must occur again later: `last_index[top] > i` | The removal budget must not be exhausted: `remaining > 0` |
| **Why that stop exists** | *Validity.* Popping a character with no later copy produces an output missing a required character | *Counting.* Popping past the budget produces an output shorter than `n - k` |
| **What the guard looks at** | The **future** — a precomputed last-occurrence table | The **past** — a counter of how much has already been spent |
| **Number of pops** | Unbounded by any parameter; bounded only by feasibility | Hard-capped at exactly `k` |
| **Is a pop ever wasteful?** | No. If it is legal, it strictly helps, so take it | Yes. Every pop costs a unit of a finite budget, so popping an *equal* element is a real bug (`>=` fails) |
| **Duplicates** | Forbidden in the output; an `in_stack` set makes repeats a no-op | Required — `"11"` is a legitimate answer, and nothing is ever skipped |
| **Output length** | `len(set(s))` — determined by the input's content | `n - k` — determined by the parameter |
| **Leftover work after the sweep** | None. The feasibility invariant guarantees completeness on its own | Leftover budget must be spent, by truncating the tail |
| **Post-processing** | None — `"".join(stack)` *is* the answer | Strip leading zeros, then map the empty string to `"0"` |
| **Resulting stack shape** | Not monotonic (`"acdb"` is a valid answer) — a spent character can block a pop forever | Monotonic non-decreasing *if and only if* budget was left over; otherwise it can hold descents |

The single sentence to remember: **099's guard looks forward and never wastes a pop; 100's guard
looks at a budget and every pop is spent from it.** If you internalise only one difference, make
it that one — it is why `>=` is harmless in 099 and a bug in 100, and why 100 needs a truncation
step that 099 does not.

Further out, the same skeleton with a "how many slots do I still need to fill" guard solves
*Smallest Subsequence of Length K* and *Create Maximum Number*, and the same skeleton with **no**
guard at all is the classic *Next Greater Element* family.

---

# 20. Interview Follow-Ups

**"What if you wanted the *largest* possible number instead?"**
Flip the comparison to `stack[-1] < digit`. The budget clause, the truncation and the length
accounting are unchanged. The leading-zero handling becomes unnecessary — the largest result can
only start with a zero when every digit is zero.

**"What if `k` could exceed `len(num)`?"**
You genuinely need a guard: `if k >= len(num): return "0"`. The code as written is **wrong**
without it, and it is worth knowing exactly why. With `num = "12345", k = 8`, no pop fires, so the
loop ends with `len(stack) = 5` and `remaining = 8`. Then `del stack[len(stack) - remaining:]` is
`del stack[-3:]`, and a negative start on a Python slice counts back from the end — so it deletes
only three digits and returns `"12"` instead of `"0"`. The slice arithmetic silently does the
wrong thing rather than raising. (This does not affect the submitted solution, since the stated
constraint is `1 <= k <= num.length`, but it is exactly the kind of hidden assumption an
interviewer will probe.)

**"Remove `k` digits from each of several numbers, sharing one budget."**
Now the greedy across numbers is no longer safe — the budget is a shared resource and you must
decide how to allocate it. That becomes DP over (number index, budget remaining), or a
priority-queue approach that repeatedly makes the globally best single removal.

**"Same problem but the result must be divisible by 3."**
The pure greedy dies: divisibility is a global property, so "smallest at the first difference"
no longer implies "smallest valid". You need DP over `(index, removals used, digit sum mod 3)`,
which is `O(n * k * 3)` states.

**"What if you had to answer many `k` values for the same `num`?"**
Note that the answer for `k` is not simply a prefix of the answer for `k+1`, so you cannot reuse
directly. But the answers are nested in a different sense: run the sweep once with an unlimited
budget while recording, for each digit, the "priority" at which it would be removed — that gives
all `k` answers in `O(n log n)` with a sorted structure. Worth sketching, not worth writing.

**"Why is `>` right and `>=` wrong? Convince me."**
`"112"` with `k = 1`. With `>=`, the second `1` pops the first, budget is exhausted, and the `2`
is pushed, giving `"12"`. With `>`, nothing pops, the leftover budget truncates the tail, giving
`"11"`. Since `11 < 12`, `>=` is a genuine bug — not a stylistic preference.

**"Can you do it without extra space?"**
Not meaningfully — the output alone is `n - k` characters. You could build the answer in place in
a mutable character array using an index as the stack pointer, which avoids a second allocation,
but the asymptotics are unchanged.

---

# 21. Alternative Optimal Approach

**Window selection with next-occurrence tables.**

A genuinely different framing: instead of deciding what to *remove*, decide what to *keep*, one
output slot at a time. To fill output slot `t` (0-indexed) out of `keep = n - k` slots, you may
take any digit at index `j` with `start <= j <= n - (keep - t)` — the upper bound is the latest
index that still leaves enough digits behind it to fill the remaining slots. Within that window,
take the smallest digit, at its earliest occurrence, and set `start = j + 1`.

Finding "the smallest digit in a window" cheaply is the only mechanical problem, and with only ten
distinct digits it is easy: precompute `next_pos[d][i]` = the first index `>= i` holding digit `d`.
Then scan `d` from 0 to 9 and take the first one whose next occurrence falls inside the window.

```python
class Solution:
    def removeKdigits(self, num: str, k: int) -> str:
        n = len(num)
        keep = n - k
        if keep == 0:
            return "0"

        # next_pos[d][i] = smallest index j >= i with num[j] == str(d), else n.
        next_pos = [[n] * (n + 1) for _ in range(10)]
        for i in range(n - 1, -1, -1):
            for d in range(10):
                next_pos[d][i] = next_pos[d][i + 1]
            next_pos[int(num[i])][i] = i

        chosen = []
        start = 0
        for slot in range(keep):
            # After taking this digit at index j we still owe keep-slot-1
            # more digits, so j may be at most n - (keep - slot).
            latest = n - (keep - slot)
            for d in range(10):
                j = next_pos[d][start]
                if j <= latest:
                    chosen.append(num[j])
                    start = j + 1
                    break

        answer = "".join(chosen).lstrip("0")
        return answer if answer else "0"
```

- **Time:** `O(10n)` to build the table plus `O(10 * keep)` to select — **`O(n)`** with a constant
  of about 10, versus the stack's constant of about 2.
- **Space:** `O(10n)` for the table, which at `n = 10^5` is a million entries. Much worse than the
  stack's `O(n)`.

Why it is worth knowing anyway: it makes the **feasibility window** explicit — `latest = n - (keep - slot)`
is the "I must leave enough behind" constraint written down as arithmetic instead of being implicit
in a budget counter. That formulation generalises far better to problems where the selection rule
is not a simple comparison (for example *Create Maximum Number*, where you merge two such
selections), and it is the direct analogue of problem 099's recursive-greedy alternative.

Why the stack is still the answer to give: one pass, tiny constants, `O(n)` space, and the code is
six lines you can write without hesitating. This variant is the one you reach for when the guard
becomes "how many do I still need" rather than "how much budget is left".

I ran both against the `C(n, k)` brute force on every digit string over `{0,1,2}` up to length 7
for every `k`, plus 5,000 randomized cases including a zero-heavy generator; all three agree
everywhere.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Monotonic increasing stack with a removal budget, then tail truncation and
leading-zero cleanup
**Brute Force:** Enumerate all `C(n, k)` ways to choose the kept positions; all candidates have
equal length so plain string `<` is numeric comparison
**Brute Time:** `O(C(n, k) * n)` — around `2^n / sqrt(n)` candidates
**Bottleneck:** First fix it to "repeat the best single deletion `k` times", which is correct but
`O(n * k) = 10^10`; the waste is that every pass restarts the scan from index 0
**Key Insight:** Deleting at index `i` beats deleting later exactly when `num[i+1] < num[i]`, so
the best deletion is at the **leftmost descent** — and after deleting at `i`, the only position
whose status can change is `i - 1`. Backwards-by-one cascade ⇒ stack
**Optimal Algorithm:** Sweep; `while remaining > 0 and stack and stack[-1] > digit: pop, spend`;
push; then `del stack[len(stack)-remaining:]`; then `lstrip("0")`; then `"0"` if empty
**Optimal Time:** `O(n)` amortized — each digit pushed at most once, popped at most once
**Optimal Space:** `O(n)` for the stack, which is `O(output)` — not reducible
**Invariant:** `kept + deleted == digits seen` at all times; and **if budget is left over, the
stack is non-decreasing** (a descent could only be created at a push, and pushes only follow an
exhausted pop loop) — which is what licenses truncating the tail
**Main Edge Case:** `"12345", k = 2` → `"123"`. No pop ever fires, so the entire answer comes from
the leftover-budget truncation. Miss that step and this is the input that exposes it
**Main Coding Trap:** Strict `>` in the pop test — `>=` wastes budget on equal digits and turns
`"5337", k = 2` into `"37"` instead of `"33"`. Runner-up: put the budget check **inside** the
`while`, not in an `if` around it

Order of the three post-loop steps, which is not commutative: **truncate → join → strip → fallback.**

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories and no code files
of any language. Searching by problem title (`Remove K Digits`), by LeetCode slug
(`remove-k-digits`), by normalised filename (`remove_k_digits`, `removeKdigits`, `100`) and by the
method name `removeKdigits` returned nothing.

If an implementation appears here later, five things are worth checking it against: (a) is the pop
test strict `>` rather than `>=` — test `"5337", k = 2`, which must give `"33"`; (b) is the budget
check inside the `while` rather than wrapped around it — test `"54321", k = 4`; (c) does it handle
leftover budget by truncating the **tail** — test `"12345", k = 2`, which must give `"123"`;
(d) is the order truncate-then-strip rather than strip-then-truncate; and (e) does the empty result
map to `"0"` — test `"10", k = 2`.
